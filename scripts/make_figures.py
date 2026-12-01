"""Regenerate Figs. 1-5 of the IDEA HCI 2027 paper from the files in this repository.

Usage (from the repository root):
    python scripts/make_figures.py                      # Figs. 1-4
    python scripts/make_figures.py --screens DIR        # also Fig. 5, from masked first-screen PNGs

Fig. 5 needs masked first screens named tmp_<site_id>_<claude|gemini>.png, which section 9 of the
notebook writes to <WORK>/sheets/. They are not stored here because they are renderings of pages
that are already included in data/generated_pages_P0.zip.
"""
import argparse, os, re
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch, Ellipse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES, FIG = os.path.join(ROOT, "results"), os.path.join(ROOT, "figures")
plt.rcParams.update({"font.family": "serif", "font.serif": ["Liberation Serif", "Times New Roman", "DejaVu Serif"]})
EDGE = {"Human": "#4E79A7", "Claude": "#E07B39", "Gemini": "#4E9F50"}
MID = {"Human": "#9DB8D9", "Claude": "#F2B98F", "Gemini": "#9FCF98"}
TINT = {"Human": "#DCE7F3", "Claude": "#FBE2CF", "Gemini": "#DDEFD9"}
G = ["Human", "Claude", "Gemini"]


def ci(s):
    """'19.1 [16.8, 21.3]' -> (19.1, 16.8, 21.3)"""
    v = [float(x) for x in re.findall(r"-?\d+\.?\d*", str(s))]
    return (v[0], v[1], v[2]) if len(v) >= 3 else (v[0], v[0], v[0])


def style(ax):
    ax.tick_params(labelsize=5.8, width=0.4, length=2)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_linewidth(0.5)


def fig1():
    fig, ax = plt.subplots(figsize=(6.9, 3.9), dpi=200)
    ax.set_xlim(0, 100); ax.set_ylim(4, 58); ax.axis("off")

    def box(x, y, w, h, t, fc, ec, fs=13.5):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.0", fc=fc, ec=ec, lw=1.2))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs, linespacing=1.2)

    def arr(x1, y1, x2, y2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", lw=1.1, color="#444444", shrinkA=0, shrinkB=0, mutation_scale=12))
    box(0.5, 37, 24, 18, "WebUI crawl,\n2022 home-\npages (n = 200)", TINT["Human"], EDGE["Human"])
    box(30.5, 37, 24, 18, "Neutral brief\n(60–100 words,\nno style words)", "#FFFFFF", "#777777")
    box(61, 47, 38.5, 8, "Claude Sonnet 5.5\n(n = 197)", TINT["Claude"], EDGE["Claude"], fs=12)
    box(61, 37, 38.5, 8, "Gemini 3.6 Flash\n(n = 99)", TINT["Gemini"], EDGE["Gemini"], fs=12)
    arr(24.5, 46, 30.5, 46); arr(54.5, 48.5, 61, 51); arr(54.5, 43.5, 61, 41)
    box(0.5, 6, 24, 22, "Wayback\nMachine, 2019\nsnapshots of the\nsame sites\n(n = 141)", TINT["Human"], EDGE["Human"])
    box(30.5, 6, 69, 22, "First screen rendered at 1920 × 1080 px\nImages ≥ 64 px masked in flat grey\n"
        "Appearance (DINOv3), layout (12 × 8 grid),\ncolor (EMD in CIELAB), typography", "#F5F2EA", "#8C7A5B")
    arr(7, 37, 7, 28); ax.text(8.3, 32.5, "same\ndomains", fontsize=11, va="center", ha="left", style="italic", color="#333333")
    arr(20, 37, 38, 28); arr(80, 37, 80, 28); arr(24.5, 17, 30.5, 17)
    fig.savefig(os.path.join(FIG, "fig1_study_design.png"), dpi=200, bbox_inches="tight", pad_inches=0.03); plt.close(fig)


def fig2():
    B = pd.read_csv(os.path.join(RES, "B_kedalaman.csv")).set_index("kedalaman")
    x = np.array([0, 1, 2, 3.25]); lab = ["1 screen", "3 screens", "6 screens", "Wireframe"]; mk = {"Human": "o", "Claude": "s", "Gemini": "^"}
    fig, axs = plt.subplots(1, 2, figsize=(3.45, 1.75), dpi=300)
    for g in G:
        k = g.lower(); d = [B.loc[r, f"{k} jarak"] for r in ("layar1", "layar3", "layar6", "wireframe")]
        V = [ci(B.loc[r, f"{k} Vendi"]) for r in ("layar1", "layar3", "layar6", "wireframe")]
        m = np.array([v[0] for v in V]); lo = np.array([v[1] for v in V]); hi = np.array([v[2] for v in V])
        axs[0].plot(x[:3], d[:3], marker=mk[g], ms=3, lw=1, color=EDGE[g], label=g); axs[0].plot(x[3], d[3], marker=mk[g], ms=3.5, color=EDGE[g], ls="none")
        axs[1].plot(x[:3], m[:3], marker=mk[g], ms=3, lw=1, color=EDGE[g])
        axs[1].errorbar(x, m, yerr=[m - lo, hi - m], fmt="none", ecolor=EDGE[g], elinewidth=0.6, capsize=1.5)
        axs[1].plot(x[3], m[3], marker=mk[g], ms=3.5, color=EDGE[g], ls="none")
    axs[0].set_title("(a) Mean pairwise distance", fontsize=6.3); axs[1].set_title("(b) Vendi score (n = 99)", fontsize=6.3)
    axs[0].set_ylim(0, 0.7); axs[1].set_ylim(0, 23)
    for a in axs:
        a.set_xticks(x); a.set_xticklabels(lab, rotation=25, ha="right"); a.axvline(2.62, color="#BBBBBB", lw=0.5, ls=":"); style(a)
    axs[0].legend(fontsize=5.2, frameon=False, loc="upper right")
    plt.tight_layout(pad=0.3, w_pad=0.8); fig.savefig(os.path.join(FIG, "fig2_depth_wireframe.png"), dpi=300, bbox_inches="tight", pad_inches=0.02); plt.close(fig)


def fig3():
    C = pd.read_csv(os.path.join(RES, "mds_coordinates.csv"))
    name = {"human": "Human (n = 200)", "claude": "Claude (n = 197)", "gemini": "Gemini (n = 99)"}; mk = {"human": "o", "claude": "s", "gemini": "^"}
    fig, ax = plt.subplots(figsize=(3.4, 2.75), dpi=300)
    for g in ("human", "claude", "gemini"):
        Xi = C.loc[C.group == g, ["mds_1", "mds_2"]].values; col = EDGE[g.capitalize()]
        ax.scatter(Xi[:, 0], Xi[:, 1], s=7 if g == "human" else 8, marker=mk[g], c=col, alpha=0.75, linewidths=0.2, edgecolors="white",
                   label=name[g], zorder=2 if g == "human" else 3)
        mu = Xi.mean(0); w, V = np.linalg.eigh(np.cov(Xi.T)); ang = np.degrees(np.arctan2(V[1, 1], V[0, 1])); k = np.sqrt(5.991)
        ax.add_patch(Ellipse(mu, 2 * k * np.sqrt(w[1]), 2 * k * np.sqrt(w[0]), angle=ang, fill=False, ec=col, lw=1.0, ls="--", zorder=4))
    ax.set_xticks([]); ax.set_yticks([]); ax.set_xlabel("MDS dimension 1", fontsize=6.5); ax.set_ylabel("MDS dimension 2", fontsize=6.5)
    for s in ax.spines.values():
        s.set_linewidth(0.5)
    ax.legend(fontsize=5.6, frameon=False, loc="best", markerscale=1.6, handletextpad=0.3)
    plt.tight_layout(pad=0.2); fig.savefig(os.path.join(FIG, "fig3_mds_map.png"), dpi=300, bbox_inches="tight", pad_inches=0.02); plt.close(fig)


def fig4():
    F = pd.read_csv(os.path.join(RES, "font_spelling_check.csv")).set_index("group")
    D = pd.read_csv(os.path.join(RES, "D_tipografi_warna.csv")).set_index("kelompok")
    eff = [ci(F.loc[g.lower(), "effective_heading_typefaces_merged"]) for g in G]
    v = np.array([e[0] for e in eff]); lo = np.array([e[1] for e in eff]); hi = np.array([e[2] for e in eff])
    serif = [float(D.loc[g.lower(), "judul serif"]) for g in G]; dark = [float(D.loc[g.lower(), "tema gelap"]) for g in G]
    fig, axs = plt.subplots(1, 2, figsize=(3.45, 1.7), dpi=300, gridspec_kw={"width_ratios": [1, 1.3]})
    axs[0].bar(G, v, color=[MID[x] for x in G], edgecolor=[EDGE[x] for x in G], lw=0.8, yerr=[v - lo, hi - v], capsize=2, error_kw={"lw": 0.5, "ecolor": "#333333"})
    for i, x in enumerate(v):
        axs[0].text(i, hi[i] + 1.5, f"{x:.1f}", ha="center", fontsize=5.8)
    axs[0].set_title("(a) Effective heading typefaces", fontsize=6.3); axs[0].set_ylim(0, 62)
    xx = np.arange(3); w = 0.38
    axs[1].bar(xx - w / 2, serif, w, color=[TINT[x] for x in G], edgecolor=[EDGE[x] for x in G], lw=0.8)
    axs[1].bar(xx + w / 2, dark, w, color=[MID[x] for x in G], edgecolor=[EDGE[x] for x in G], lw=0.8)
    for i in range(3):
        axs[1].text(xx[i] - w / 2, serif[i] + 0.02, f"{serif[i]:.0%}", ha="center", fontsize=5)
        axs[1].text(xx[i] + w / 2, dark[i] + 0.02, f"{dark[i]:.0%}", ha="center", fontsize=5)
    axs[1].set_xticks(xx); axs[1].set_xticklabels(G); axs[1].set_ylim(0, 1.0)
    axs[1].yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f"{y:.0%}"))
    axs[1].legend(handles=[Patch(fc="#EDEDED", ec="#555555", lw=0.6, label="Serif headings (left bar)"),
                           Patch(fc="#B5B5B5", ec="#555555", lw=0.6, label="Dark background (right bar)")],
                  fontsize=4.8, frameon=False, loc="upper left", handlelength=1.4, borderaxespad=0.1)
    axs[1].set_title("(b) Share of pages", fontsize=6.3)
    for a in axs:
        style(a)
    plt.tight_layout(pad=0.3); fig.savefig(os.path.join(FIG, "fig4_typography_theme.png"), dpi=300, bbox_inches="tight", pad_inches=0.02); plt.close(fig)


def fig5(screens, site_ids):
    from PIL import Image, ImageDraw, ImageFont
    TW, TH, GAP, TT = 480, 270, 10, 44
    try:
        font = ImageFont.truetype("LiberationSerif-Regular.ttf", 34)
    except OSError:
        font = ImageFont.load_default()
    titles = {"claude": "(a) Claude Sonnet 5.5", "gemini": "(b) Gemini 3.6 Flash (same briefs, same order)"}
    W = 3 * TW + 2 * GAP; PH = TT + 2 * TH + GAP
    canvas = Image.new("RGB", (W, 2 * PH + 18), "white"); d = ImageDraw.Draw(canvas)
    for p, m in enumerate(("claude", "gemini")):
        y0 = p * (PH + 18); d.text((0, y0 + 2), titles[m], fill=(30, 30, 30), font=font)
        for k, sid in enumerate(site_ids):
            r, c = divmod(k, 3)
            im = Image.open(os.path.join(screens, f"tmp_{sid}_{m}.png")).convert("RGB").resize((TW, TH), Image.LANCZOS)
            x = c * (TW + GAP); y = y0 + TT + r * (TH + GAP); canvas.paste(im, (x, y))
            d.rectangle([x, y, x + TW - 1, y + TH - 1], outline=(120, 120, 120), width=2)
    canvas.save(os.path.join(FIG, "fig5_examples.png"), optimize=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--screens", help="folder with tmp_<site_id>_<model>.png masked first screens (for Fig. 5)")
    args = ap.parse_args()
    os.makedirs(FIG, exist_ok=True)
    fig1(); fig2(); fig3(); fig4()
    if args.screens:
        import random
        ids = sorted({re.search(r"tmp_(\d+)_", f).group(1) for f in os.listdir(args.screens) if re.match(r"tmp_\d+_(claude|gemini)\.png$", f)})
        fig5(args.screens, random.Random(42).sample(ids, 6))   # six of the twelve sites sampled in notebook section 9
    print("Figures written to", FIG)
