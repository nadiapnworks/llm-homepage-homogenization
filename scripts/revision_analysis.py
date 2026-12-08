"""Statistics added in the revision for IDEA HCI 2027 (December 2026).

Recomputes, from the stored per-page measures in results/derived/:
  1. Table II: within-group diversity with corrected bootstrap intervals and 10,000-permutation tests (Holm).
  2. Matched comparison on the sites that have a human, a Claude and a Gemini page (paired permutation tests).
  3. Color diversity within light and within dark pages, and the share of pairs that cross themes.
  4. Same-brief and different-brief distances between models (appearance).
  5. The 2022 and generated sides of Table IV (all time-control sites and the Gemini subset).
The 2019 side of Table IV, the 2026 check and the page-length shares need the archived renders, which are not
redistributed; they come from notebooks/revision_cell_IDEAHCI2027.py and are stored in results/revision/H_rev_*.csv.

Bootstrap: pages are resampled with replacement and a page drawn k times gets weight k; only the pairs of a page
with its own copy are excluded. (The first submission kept only the distinct pages of each resample, which made
the intervals too narrow.)

Usage (from the repository root):
    python scripts/revision_analysis.py            # full run: 10,000 permutations, 2,000 resamples (a few minutes)
    python scripts/revision_analysis.py --quick    # 200 permutations and 100 resamples, to check that everything runs
Writes CSV files to results/revision/.
"""
import argparse, gzip, os, pickle, time
import numpy as np, pandas as pd
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("--quick", action="store_true")
ap.add_argument("--out", default=os.path.join(ROOT, "results", "revision"))
args = ap.parse_args()
NPERM, NBOOT = (200, 100) if args.quick else (10000, 2000)
os.makedirs(args.out, exist_ok=True)
GROUPS = ("human", "claude", "gemini")
t0 = time.time()
log = lambda *a: print(f"[{time.time() - t0:6.0f}s]", *a, flush=True)

# ---------------------------------------------------------------- distance matrices for the 496 main pages
M = pickle.load(gzip.open(os.path.join(ROOT, "results", "derived", "measures_P0.pkl.gz"), "rb"))
I = pd.read_csv(os.path.join(ROOT, "results", "derived", "page_index_P0.csv"))
main = I[I.rep == 0].reset_index(drop=True)
r = main.row.values
G = main.group.values
SITE = main.site_id.astype(str).values
DARK = np.array([bool(M["rows"][x]["dark"]) for x in r])

E = np.asarray(M["dino"]["layar1"], float)[r]
E /= np.linalg.norm(E, axis=1, keepdims=True)
D_app = np.clip(1 - E @ E.T, 0, None); np.fill_diagonal(D_app, 0)
L = np.asarray([np.asarray(v, float).ravel() for v in M["layout"]])[r]
D_lay = np.abs(L[:, None, :] - L[None, :, :]).mean(-1)


def emd(a, b):
    """Earth mover's distance between two equal-size point sets (optimal one-to-one matching, mean cost)."""
    c = cdist(a, b); i, k = linear_sum_assignment(c); return float(c[i, k].mean())


def emd_matrix(samples):
    n = len(samples); D = np.full((n, n), np.nan); np.fill_diagonal(D, 0)
    for i in range(n):
        if samples[i] is None:
            continue
        for j in range(i + 1, n):
            if samples[j] is not None:
                D[i, j] = D[j, i] = emd(samples[i], samples[j])
    return D

log("color distances (masked samples) ...")
D_col = emd_matrix([np.asarray(M["lab"][x], float) for x in r])
DIMS = {"appearance": D_app, "layout": D_lay, "color": D_col}
U_path = os.path.join(ROOT, "results", "derived", "lab_unmasked_P0.pkl.gz")
if os.path.exists(U_path):
    U = pickle.load(gzip.open(U_path, "rb"))
    log("color distances (samples outside masked areas) ...")
    DIMS["color_unmasked"] = emd_matrix([None if U.get(int(nb)) is None else np.asarray(U[int(nb)], float)
                                         for nb in main.notebook_index.values])
else:
    log("results/derived/lab_unmasked_P0.pkl.gz not found: the 'Color, unmasked' row is skipped")

# ---------------------------------------------------------------- statistics


def unusable(D, i):
    return np.isnan(D[i]).sum() > len(D) / 2      # page without any unmasked pixel sample


def usable(D, idx):
    return np.array([i for i in idx if not unusable(D, i)])


def mean_pairwise(D, idx):
    s = D[np.ix_(idx, idx)]; return float(np.nanmean(s[np.triu_indices(len(idx), 1)]))


def weighted_mean_pairwise(D, idx, w):
    s = D[np.ix_(idx, idx)]; W = np.outer(w, w).astype(float); np.fill_diagonal(W, 0)
    ok = ~np.isnan(s); return float((np.where(ok, s, 0) * W).sum() / (W * ok).sum())


def boot_ci(D, idx, seed=0):
    rng = np.random.default_rng(seed); v = []
    for _ in range(NBOOT):
        u, c = np.unique(rng.choice(idx, len(idx)), return_counts=True); v.append(weighted_mean_pairwise(D, u, c))
    return np.percentile(v, [2.5, 97.5])


def perm_test(D, ia, ib, seed=0):
    """Two-sided permutation test of the difference in mean pairwise distance between two groups."""
    rng = np.random.default_rng(seed); obs = mean_pairwise(D, ia) - mean_pairwise(D, ib)
    pool = np.concatenate([ia, ib]); na = len(ia); c = 0
    for _ in range(NPERM):
        rng.shuffle(pool); c += abs(mean_pairwise(D, pool[:na]) - mean_pairwise(D, pool[na:])) >= abs(obs)
    return obs, (c + 1) / (NPERM + 1)


def paired_test(D, ia, ib, seed=0):
    """Paired permutation test: the two versions of each site are swapped at random."""
    rng = np.random.default_rng(seed); obs = mean_pairwise(D, ia) - mean_pairwise(D, ib); c = 0
    for _ in range(NPERM):
        sw = rng.random(len(ia)) < 0.5
        c += abs(mean_pairwise(D, np.where(sw, ib, ia)) - mean_pairwise(D, np.where(sw, ia, ib))) >= abs(obs)
    return obs, (c + 1) / (NPERM + 1)


def holm(p):
    p = np.asarray(p, float); order = np.argsort(p); m = len(p); adj = np.empty(m); run = 0
    for k, i in enumerate(order):
        run = max(run, (m - k) * p[i]); adj[i] = min(1, run)
    return adj


idx = {g: np.where(G == g)[0] for g in GROUPS}
pos = {(G[i], SITE[i]): i for i in range(len(G))}

# 1. Table II -------------------------------------------------------------------------------------------
log("Table II ...")
rows, tests = [], []
for dim in DIMS:
    D = DIMS[dim]
    for g in GROUPS:
        ii = usable(D, idx[g]); lo, hi = boot_ci(D, ii)
        rows.append(dict(dimension=dim, group=g, n=len(ii), diversity=mean_pairwise(D, ii), ci_low=lo, ci_high=hi))
    for g in ("claude", "gemini"):
        d, p = perm_test(D, usable(D, idx["human"]), usable(D, idx[g]))
        tests.append(dict(dimension=dim, comparison=f"human - {g}", difference=d, p=p))
T = pd.DataFrame(tests)
main6 = T.dimension.isin(["appearance", "layout", "color"])
T.loc[main6, "p_holm"] = holm(T.loc[main6, "p"])                       # the six pre-specified tests
if (~main6).any():
    T.loc[~main6, "p_holm"] = holm(T.loc[~main6, "p"])                 # sensitivity analysis: its own two tests
pd.DataFrame(rows).to_csv(os.path.join(args.out, "table2_diversity.csv"), index=False, float_format="%.6g")
T.to_csv(os.path.join(args.out, "table2_tests.csv"), index=False, float_format="%.6g")

# 2. Matched comparison ---------------------------------------------------------------------------------
log("matched comparison ...")
common = sorted(set(SITE[idx["gemini"]]) & set(SITE[idx["claude"]]) & set(SITE[idx["human"]]))
mi = {g: np.array([pos[(g, s)] for s in common]) for g in GROUPS}
rows, ph = [], []
for dim in ("appearance", "layout", "color"):
    D = DIMS[dim]; rec = dict(dimension=dim, sites=len(common))
    for g in GROUPS:
        lo, hi = boot_ci(D, mi[g]); rec.update({g: mean_pairwise(D, mi[g]), f"{g}_ci_low": lo, f"{g}_ci_high": hi})
    for a, b in (("human", "claude"), ("human", "gemini"), ("claude", "gemini")):
        d, p = paired_test(D, mi[a], mi[b]); rec[f"{a}-{b}"] = d; rec[f"p {a}-{b}"] = p
        if a == "human":
            ph.append(p)
    rows.append(rec)
adj = holm(ph)
for k, rec in enumerate(rows):
    rec["p_holm human-claude"], rec["p_holm human-gemini"] = adj[2 * k], adj[2 * k + 1]
pd.DataFrame(rows).to_csv(os.path.join(args.out, "matched_sites.csv"), index=False, float_format="%.6g")

# 3. Color within light and dark pages ------------------------------------------------------------------
log("color by theme ...")
D = D_col; rows = []
for theme, flag in (("light", False), ("dark", True)):
    sel = {g: idx[g][DARK[idx[g]] == flag] for g in GROUPS}
    for g in GROUPS:
        lo, hi = boot_ci(D, sel[g])
        rec = dict(theme=theme, group=g, n=len(sel[g]), diversity=mean_pairwise(D, sel[g]), ci_low=lo, ci_high=hi)
        if g != "human":
            rec["difference_vs_human"], rec["p_uncorrected"] = perm_test(D, sel["human"], sel[g])
        rows.append(rec)
for g in GROUPS:
    d = DARK[idx[g]]; n = len(d); p = d.mean()
    rows.append(dict(theme="share of pairs crossing themes", group=g, n=n, diversity=2 * p * (1 - p) * n / (n - 1)))
pd.DataFrame(rows).to_csv(os.path.join(args.out, "color_by_theme.csv"), index=False, float_format="%.6g")

# 4. Distances between models ---------------------------------------------------------------------------
log("cross-model distances ...")
rows = []
for a, b in (("claude", "gemini"), ("human", "claude"), ("human", "gemini")):
    s = D_app[np.ix_(mi[a], mi[b])]
    rows.append(dict(pair=f"{a} vs {b}", sites=len(common), same_brief=float(np.diag(s).mean()),
                     different_briefs=float((s.sum() - np.trace(s)) / (s.size - len(common)))))
pd.DataFrame(rows).to_csv(os.path.join(args.out, "cross_model.csv"), index=False, float_format="%.6g")

# 5. Table IV, 2022 and generated side ------------------------------------------------------------------
log("Table IV (2022 and generated side) ...")
W = pd.read_csv(os.path.join(ROOT, "data", "wayback_2019.csv"))
tc = set(W[W.in_time_control].site_id.astype(str))
t_all = sorted(tc & set(SITE[idx["claude"]])); t_gem = sorted(set(t_all) & set(SITE[idx["gemini"]]))
rows = []
for sites, label, groups in ((t_all, "all time-control sites", ("human", "claude")), (t_gem, "Gemini subset", ("human", "claude", "gemini"))):
    for dim in ("appearance", "layout", "color"):
        for g in groups:
            ii = np.array([pos[(g, s)] for s in sites]); lo, hi = boot_ci(DIMS[dim], ii)
            rows.append(dict(sites=label, n=len(sites), dimension=dim, group="2022" if g == "human" else g,
                             diversity=mean_pairwise(DIMS[dim], ii), ci_low=lo, ci_high=hi))
pd.DataFrame(rows).to_csv(os.path.join(args.out, "table4_generated_side.csv"), index=False, float_format="%.6g")
log(f"done ({NPERM} permutations, {NBOOT} resamples) -> {args.out}")
