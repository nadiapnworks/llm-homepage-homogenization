"""Recompute within-group diversity for appearance and layout from results/derived/ and compare with Table II.

Usage (from the repository root): python scripts/verify_measures.py
"""
import gzip, os, pickle
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = pickle.load(gzip.open(os.path.join(ROOT, "results", "derived", "measures_P0.pkl.gz"), "rb"))
idx = pd.read_csv(os.path.join(ROOT, "results", "derived", "page_index_P0.csv"))
main = idx[idx.rep == 0]                     # one page per site and model: the samples of Table II
E = np.asarray(M["dino"]["layar1"], float); E /= np.linalg.norm(E, axis=1, keepdims=True)
Lg = np.asarray([np.asarray(x, float).ravel() for x in M["layout"]])

def mean_pairwise(D):
    n = len(D); return D[np.triu_indices(n, 1)].mean()

rows = []
for g in ("human", "claude", "gemini"):
    r = main[main.group == g].row.values
    app = mean_pairwise(1 - E[r] @ E[r].T)
    lay = mean_pairwise(np.abs(Lg[r][:, None, :] - Lg[r][None, :, :]).mean(-1))
    rows.append(dict(group=g, pages=len(r), appearance=round(app, 3), layout=round(lay, 3)))
out = pd.DataFrame(rows)
print(out.to_string(index=False))
print("Table II reports appearance 0.603 / 0.392 / 0.382 and layout 0.356 / 0.132 / 0.198.")
