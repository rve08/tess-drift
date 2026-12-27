"""48-ds2-0: eclipse matched-filter search in the ASAS-3 light curves (2000-2009).

For each star: subtract per-season median, fold with trial period P around the
TESS/ASAS-SN period; for each phase shift tau compute matched-filter amplitude
A = sum(G*r)/sum(G^2) with the TESS eclipse template (peak 1) and SNR =
A*sqrt(sum G^2)/sigma (sigma robust from residual MAD).  Scans P and tau.
Saves asas3_search.json plus per-star npz of the score surface for plotting.
"""
from __future__ import annotations
import json, pathlib, sys, time
import numpy as np
import pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kt_lib import load_asas3, ROOT
from kt_tess_model import profile

OUT = ROOT / "asas3"
TARGET = {"349202681": "073723-2257.1", "453535118": "134152-5547.3"}


def wrap(x, P):
    return ((x + 0.5 * P) % P) - 0.5 * P


def season_medians(t, m, gap=60.0):
    order = np.argsort(t); ts = t[order]
    br = np.where(np.diff(ts) > gap)[0]
    starts = np.r_[ts[0], ts[br + 1]]
    sid = np.searchsorted(starts, t, side="right") - 1
    med = np.array([np.median(m[sid == s]) for s in range(len(starts))])
    r = m - med[sid]
    return r, sid, len(starts)


def search(tic, P0, span, dP, h, p, T0ref, tau_step=0.008, sigma=None):
    d = load_asas3(tic, TARGET[tic])
    t = d.btjd.to_numpy(float); m = d.MAG_0.to_numpy(float)
    r, sid, nseas = season_medians(t, m)
    sig = 1.4826 * np.median(np.abs(r - np.median(r))) if sigma is None else sigma
    Ps = np.arange(P0 - span, P0 + span + dP / 2, dP)
    results = []
    t0 = time.time()
    for P in Ps:
        x = wrap(t - T0ref, P)
        taus = np.arange(-0.5 * P, 0.5 * P, tau_step)
        best = (-1, None, None)
        for tau in taus:
            G = profile(wrap(x - tau, P), h, p)
            S2 = np.sum(G * G)
            if S2 <= 0:
                continue
            A = np.sum(G * r) / S2
            snr = A * np.sqrt(S2) / sig
            if snr > best[0]:
                best = (snr, tau, A)
        results.append((float(P), float(best[0]), float(best[1]), float(best[2]), float(sig)))
    res = pd.DataFrame(results, columns=["P", "snr", "tau", "A_mag", "sigma_mag"])
    return res, dict(tic=tic, n=len(d), sigma=float(sig), nseasons=int(nseas), elapsed=time.time() - t0, P0=P0, span=span, dP=dP, h=h, p=p, T0ref=T0ref, tau_step=tau_step)


if __name__ == "__main__":
    out = {}
    # 453535118: both are primary-like; h=0.0608d, p=2.55; T0ref=TESS-SPOC primary 1601.603065
    res, meta = search("453535118", 3.47619079, 0.00025, 2e-6, 0.0608, 2.55, 1601.603065, tau_step=0.006)
    res.to_csv(OUT / "search_453535118.csv", index=False)
    np.save(OUT / "search_453535118.npy", res.to_numpy())
    print("453 meta", meta)
    print(res.sort_values("snr", ascending=False).head(12).to_string(index=False))
    out["453535118"] = dict(meta=meta, top=res.sort_values("snr", ascending=False).head(10).to_dict("records"))
    # 349202681: primary template h=.1513d p=4; T0ref=S7 Tp 1494.15269
    res2, meta2 = search("349202681", 9.040815, 0.0010, 0.0001, 0.1513, 4.0, 1494.15269, tau_step=0.02)
    res2.to_csv(OUT / "search_349202681.csv", index=False)
    np.save(OUT / "search_349202681.npy", res2.to_numpy())
    print("349 meta", meta2)
    print(res2.sort_values("snr", ascending=False).head(12).to_string(index=False))
    out["349202681"] = dict(meta=meta2, top=res2.sort_values("snr", ascending=False).head(10).to_dict("records"))
    (OUT / "search_summary.json").write_text(json.dumps(out, indent=1, default=float))
