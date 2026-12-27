import pandas as pd
import numpy as np

T = pd.read_csv("teams/deepseek3/odd_tess_stars.csv", dtype={"tic": str})
R = pd.read_csv("teams/deepseek3/odd_tess_events_quality.csv", dtype={"tic_s": str})
S = pd.read_csv("teams/deepseek3/odd_tess_secondary_quality.csv", dtype={"tic_s": str})
D = pd.read_csv("teams/deepseek3/odd_extra_dips.csv", dtype={"tic_s": str})
Pmap = T.set_index("tic")[["lap_d", "tess_T14"]]
res = []
for _, e in D.iterrows():
    tic = e.tic_s
    P = float(Pmap.loc[tic, "lap_d"])
    T14v = float(Pmap.loc[tic, "tess_T14"]) if pd.notna(Pmap.loc[tic, "tess_T14"]) else 0.3
    centers = list(R[(R.tic_s == tic) & R.good].t0_fit.astype(float))
    if len(S):
        centers += list(S[(S.tic_s == tic) & S.good].t0_fit.astype(float))
    if not centers:
        centers = [float(R[R.tic_s == tic].t0_fit.mean())]
    dmin = min(abs(((e.tc - c + P / 2) % P) - P / 2) for c in centers)
    res.append(dict(tic=tic, sector=int(e.sector), tc=e.tc, width=e.width, depth=e.depth, snr=e.snr,
                    T14=T14v, P=P, dmin=dmin, phase=((e.tc - centers[0]) / P) % 1,
                    related=dmin < max(0.5 * T14v, 0.05)))
X = pd.DataFrame(res)
X.to_csv("teams/deepseek3/odd_extra_dips_classified.csv", index=False)
print(X.to_string(index=False, float_format=lambda x: f"{x:.2f}"))
print("\nunexplained:")
print(X[~X.related].to_string(index=False, float_format=lambda x: f"{x:.2f}"))
