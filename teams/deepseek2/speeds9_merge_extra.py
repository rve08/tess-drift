"""Merge the saved per-star extra-shuffle arrays into speeds_nine.csv."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
CSV = TEAM / "speeds_nine.csv"

d = pd.read_csv(CSV)
tic_str = d["tic"].astype(str).str.replace(r"\.0$", "", regex=True)
rows = []
for i, row in d.iterrows():
    tic = tic_str.iloc[i]
    z = np.load(TEAM / f"speeds9_shuf_extra_{tic}.npz")
    chiC, chiL, chiQ, chiO = (float(row[k]) for k in ("chi2_const", "chi2_line", "chi2_par", "chi2_orbit"))
    S_QP = (chiQ - chiO) / chiQ
    S_CO = (chiC - chiO) / chiC
    S_LO = (chiL - chiO) / chiL
    dchi2_obs = chiQ - chiO
    raw_d, raw_SQ, raw_SC, raw_SL, res_d = (z[k] for k in ("raw_d", "raw_SQ", "raw_SC", "raw_SL", "res_d"))
    nS = len(raw_d)
    rows.append(dict(
        tic=tic,
        S_par_obs=float(S_QP), S_const_obs=float(S_CO), S_line_obs=float(S_LO),
        p_shuf_raw_S_par=float((1 + (raw_SQ >= S_QP - 1e-12).sum()) / (1 + nS)),
        p_shuf_raw_S_const=float((1 + (raw_SC >= S_CO - 1e-12).sum()) / (1 + nS)),
        p_shuf_raw_S_line=float((1 + (raw_SL >= S_LO - 1e-12).sum()) / (1 + nS)),
        n_shuf_raw_S_ge=int((raw_SQ >= S_QP - 1e-12).sum()),
        p_shuf_resid_par=float((1 + (res_d >= dchi2_obs - 1e-9).sum()) / (1 + nS)),
        n_shuf_resid_ge=int((res_d >= dchi2_obs - 1e-9).sum()),
        shuf_resid_dchi2_med=float(np.median(res_d)),
        shuf_resid_dchi2_p95=float(np.percentile(res_d, 95)),
        shuf_resid_dchi2_max=float(res_d.max()),
        shuf_raw_S_par_p95=float(np.percentile(raw_SQ, 95)),
        shuf_raw_S_par_max=float(raw_SQ.max()),
        shuf_raw_dchi2_p95=float(np.percentile(raw_d, 95)),
        shuf_raw_dchi2_max=float(raw_d.max()),
        n_shuf_extra=int(nS),
    ))
ex = pd.DataFrame(rows)
ex["tic"] = ex["tic"].astype(str)
d["tic"] = tic_str
# drop any previous extra columns if re-running
drop = [c for c in d.columns if c in ex.columns and c != "tic"]
if drop:
    d = d.drop(columns=drop)
out = d.merge(ex, on="tic", how="left")
out.to_csv(CSV, index=False)
print("wrote", CSV, out.shape)
print(out[["tic", "S_par_obs", "p_shuffle_par", "p_shuf_raw_S_par", "p_shuf_resid_par"]].to_string(index=False))
