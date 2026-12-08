# Revision cell for IDEA HCI 2027 (December 2026), as run in notebooks/Paper3_Data_v3_6.ipynb.
# Paste it below the "Lanjut sesi baru" cell of section 10 and run it after: 1. Setup, 2. API (for HF_TOKEN), mount,
# Fungsi-fungsi, 7b, 8, 9 (first cell), 10 (first cell) and the "Lanjut sesi baru" cell.
# It needs the 2019 and 2026 renders (wayback_info.json, web2026.json), which are not redistributed.
# Output: results/H_rev_kontrol_waktu.csv (Table IV), results/H_rev_2026.csv (2026 check, Section IV-C),
# results/H_rev_panjang_halaman.csv (pages shorter than three and six screens, Section IV-A).
# The printed results of the run used in the paper are in results/revision/H_rev_*.csv of this repository.
# Comments below are in Indonesian, as in the notebook.

# REVISI IDEA HCI (7 Des 2026): Tabel IV dengan selang 95% dan 10.000 permutasi, keragaman 2026 pada situs yang sama,
# dan porsi halaman yang lebih pendek dari 3 dan 6 layar. Jalankan setelah sel lanjut (butuh P, pos, M, wb, wb_info, acc).
# Hanya menulis file baru di results/ (H_rev_*.csv); tidak mengubah hasil lama.
N_PERM_R, N_BOOT_R = 10000, 2000
EXCLUDE_WB = ["michaeldeluca.net", "carolitablythe.com", "kevergenever.com", "artistsup.org", "iccmb.org", "hollygramazio.net", "english.ncsc.nl", "goalteller.com", "weirddreamsociety.com", "elephantsfootprint.com", "cloud68.co", "writingexercise.com", "quintech.io", "jake101.com", "lovellplace.com"]
EXCLUDE_26 = ["idg.org.br", "buzzymag.com", "ribbonfarm.teachable.com", "wisconsinhistory.org", "nosferatuconspiracy.com", "nicolewolverton.com", "lissajousjs.com", "blenderbox.com"]
def _wmp(D, w):
    W_ = np.outer(w, w).astype(float); np.fill_diagonal(W_, 0); return float((D * W_).sum() / W_.sum())
def boot_ci_w(D, n, seed=0):
    """Bootstrap situs dengan pengembalian; pasangan salinan situs yang sama tidak dihitung."""
    rng = np.random.default_rng(seed); v = []
    for _ in range(N_BOOT_R):
        w = np.bincount(rng.integers(0, n, n), minlength=n); v.append(_wmp(D, w))
    return np.percentile(v, [2.5, 97.5])
def boot_diff_w(Da, Db, n, seed=0):
    """Selang 95% untuk selisih keragaman dua kondisi pada situs yang sama (situs yang sama dipakai di kedua kondisi)."""
    rng = np.random.default_rng(seed); v = []
    for _ in range(N_BOOT_R):
        w = np.bincount(rng.integers(0, n, n), minlength=n); v.append(_wmp(Da, w) - _wmp(Db, w))
    return np.percentile(v, [2.5, 97.5])
def swap_p(Dall, ia, ib, seed=0):
    rng = np.random.default_rng(seed); mp_ = lambda ix: mean_pairwise(Dall, ix); obs = mp_(ia) - mp_(ib); c = 0
    for _ in range(N_PERM_R):
        sw = rng.random(len(ia)) < 0.5
        c += abs(mp_(np.where(sw, ib, ia)) - mp_(np.where(sw, ia, ib))) >= abs(obs)
    return obs, (c + 1) / (N_PERM_R + 1)
fmt = lambda m, ci: f"{m:.3f} [{ci[0]:.3f}, {ci[1]:.3f}]"
# ---------- 1. Tabel IV ----------
S_ = [s for s in acc if wb[s]["domain"] not in set(EXCLUDE_WB)]
D_ = load_dino(HF_TOKEN, prefer=M["dino_model"]); print("Model DINO:", D_["id"], "| sama dengan bagian 10:", D_["id"] == M["dino_model"])
W19 = {}
for s in S_:
    r = wb_info[s]; im, _ = mask_page(r["fold"], r["texts"], r["media"], VH)
    W19[s] = dict(emb=dino_embed(D_, [im])[0], layout=layout_signature(r["texts"], r["media"]), lab=colour_sample(im, n=128))
Sg_ = [s for s in S_ if ("gemini", "P0", 0, s) in pos]
E1 = M["dino"]["layar1"]
def feats(src, s):
    if src == "2019": return W19[s]["emb"], W19[s]["layout"], W19[s]["lab"]
    i = pos[(src, "P0", 0, s)]; return E1[i], M["layout"][i], M["lab"][i]
DIMS = (("appearance", 0, lambda a, b: float(1 - a @ b)), ("layout", 1, lambda a, b: float(np.abs(np.asarray(a) - np.asarray(b)).mean())), ("color", 2, emd_lab))
rows = []
for sites, label in ((S_, "all time-control sites"), (Sg_, "Gemini subset")):
    n = len(sites); conds = ["2019", "human", "claude"] + (["gemini"] if label == "Gemini subset" else [])
    for dim, k, dist in DIMS:
        items = [feats(c, s)[k] for c in conds for s in sites]
        Dall = pairwise(items, dist); blk = {c: np.arange(j * n, (j + 1) * n) for j, c in enumerate(conds)}
        sub = {c: Dall[np.ix_(blk[c], blk[c])] for c in conds}
        r = {"sites": label, "n": n, "dimension": dim}
        for c in conds:
            m = mean_pairwise(Dall, blk[c]); r[c] = fmt(m, boot_ci_w(sub[c], n))
        for a, b, nm in (("human", "2019", "change 2019->2022"), ("human", "claude", "gap 2022-Claude"), ("human", "gemini", "gap 2022-Gemini")):
            if b not in conds: continue
            o, p = swap_p(Dall, blk[a], blk[b]); r[nm] = fmt(o, boot_diff_w(sub[a], sub[b], n)); r["p " + nm] = p
        rows.append(r)
H_rev = pd.DataFrame(rows); H_rev.to_csv(f"{WORK}/results/H_rev_kontrol_waktu.csv", index=False)
print(f"Tabel IV revisi ({N_PERM_R} permutasi berpasangan, {N_BOOT_R} bootstrap situs). 'human' = halaman 2022."); display(H_rev.T)
# ---------- 2. Keragaman 2026 pada situs yang sama ----------
W26_PATH = f"{WORK}/web2026.json"
if os.path.exists(W26_PATH):
    web26 = json.load(open(W26_PATH)); acc26 = [s for s, r in web26.items() if r.get("accepted")]
    T_ = [s for s in S_ if s in acc26 and wb[s]["domain"] not in set(EXCLUDE_26)]
    e19 = np.stack([W19[s]["emb"] for s in T_]); e22 = np.stack([E1[pos[("human", "P0", 0, s)]] for s in T_])
    e26 = np.stack([dino_embed(D_, [mask_page(web26[s]["fold"], web26[s]["texts"], web26[s]["media"], VH)[0]])[0] for s in T_])
    Dy = {y: 1 - e @ e.T for y, e in (("2019", e19), ("2022", e22), ("2026", e26))}; n = len(T_)
    r26 = {"n": n}
    for y in Dy: r26[y] = fmt(mean_pairwise(Dy[y], np.arange(n)), boot_ci_w(Dy[y], n))
    r26["2026 - 2022"] = fmt(mean_pairwise(Dy["2026"], np.arange(n)) - mean_pairwise(Dy["2022"], np.arange(n)), boot_diff_w(Dy["2026"], Dy["2022"], n))
    pd.DataFrame([r26]).to_csv(f"{WORK}/results/H_rev_2026.csv", index=False)
    print("Keragaman tampilan situs yang sama di 2019, 2022, 2026 (deskriptif):"); display(pd.DataFrame([r26]).T)
else:
    print("web2026.json tidak ditemukan; bagian 2026 dilewati.")
# ---------- 3. Porsi halaman yang lebih pendek dari 3 dan 6 layar ----------
ph = pd.DataFrame([dict(group=p["group"], h=p["page_height"]) for p in P if p["cond"] == "P0" and p["rep"] == 0])
short = ph.groupby("group")["h"].agg(n="size", median="median", lt3=lambda h: (h < 3 * VH).mean(), lt6=lambda h: (h < 6 * VH).mean()).round(3)
short.to_csv(f"{WORK}/results/H_rev_panjang_halaman.csv"); print("Porsi halaman lebih pendek dari 3 dan 6 layar:"); display(short)