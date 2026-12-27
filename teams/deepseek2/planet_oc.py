"""Build per-sector eclipse times / O-C tables and test the Table-2 LTTE waves."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

import planet_timing as pt
from planet_analyze import prep, weighted_line

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "planet_claim"

LTTE = {158330804: (0.5 * 60.0, 6125.0), 139699256: (2.0 * 60.0, 10056.0)}


def build_times(g, tic):
    P = pt.STARS[tic]["P"]
    g = g.copy()
    k = np.round(g.tmid.to_numpy() / P - g.phase.to_numpy()).astype(int)
    g["cycle"] = k
    g["time_btjd"] = (k + g.phase.to_numpy()) * P
    return g


def common_period_fit(t):
    """Fit t = T0 + cs*[type==s] + P*n; return residuals (seconds), params."""
    n = t.cycle.to_numpy(float)
    y = t.time_btjd.to_numpy(float)
    sig = t.sig.to_numpy(float) * pt.STARS[int(t.tic.iloc[0])]["P"] * 86400.0
    sig = np.maximum(np.abs(sig), 0.5)
    has_p = (t.type == "p").any()
    has_s = (t.type == "s").any()
    if has_p and has_s:
        X = np.c_[np.ones(len(t)), (t.type == "s").astype(float), n]
    else:
        X = np.c_[np.ones(len(t)), n]
    for _ in range(3):
        w = 1 / sig ** 2
        A = X * w[:, None]
        q, *_ = np.linalg.lstsq(X.T @ A, A.T @ y, rcond=None)
        r = y - X @ q
        s = np.sqrt(np.sum((r / sig) ** 2) / max(1, len(y) - X.shape[1]))
        keep = np.abs(r / sig) < 4 * max(s, 1)
        if keep.all():
            break
        X, y, n, sig = X[keep], y[keep], n[keep], sig[keep]
        t = t.loc[keep].copy()
    q2 = q
    r = y - X @ q2
    t["oc_seconds"] = r * 86400.0
    t["err_seconds"] = sig
    return t, q2


def fit_wave(t, Pwave, amp, verbose=True):
    """Compare O-C of one type with (i) the paper's fixed sinusoid and (ii) a line."""
    tt = t.time_btjd.to_numpy(float)
    oc = t.oc_seconds.to_numpy(float)
    sig = np.maximum(t.err_seconds.to_numpy(float), 0.5)
    # refit own linear ephemeris for this type only (call it O-C_lin)
    X0 = np.c_[np.ones(len(tt)), t.cycle.to_numpy(float)]
    q0, *_ = np.linalg.lstsq(X0 / sig[:, None], oc / sig, rcond=None)
    r0 = oc - X0 @ q0
    chi0 = float(np.sum((r0 / sig) ** 2))
    # add sinusoid at fixed Pwave (relative to weighted mean time)
    tref = np.average(tt, weights=1 / sig ** 2)
    ph = 2 * np.pi * (tt - tref) / Pwave
    X1 = np.c_[np.ones(len(tt)), t.cycle.to_numpy(float), np.sin(ph), np.cos(ph)]
    q1, *_ = np.linalg.lstsq(X1 / sig[:, None], oc / sig, rcond=None)
    r1 = oc - X1 @ q1
    chi1 = float(np.sum((r1 / sig) ** 2))
    A = float(np.hypot(q1[2], q1[3]))
    return dict(n=len(tt), chi0=chi0, chi1=chi1, dchi2=chi0 - chi1, amp_s=A,
                amp_min=A / 60.0, paper_amp_min=amp / 60.0, Pwave=Pwave,
                rms_lin=float(np.std(r0)) if len(r0) else np.nan)


def main():
    raw = pd.read_csv(OUT / "planet_shift_raw.csv")
    d = prep(raw)
    # best dataset: clean if valid else qlp_rep  (per type/sector)
    recs = []
    for tic in pt.STARS:
        for typ in ("p", "s"):
            g = d[(d.tic == tic) & (d.type == typ) & d.valid]
            clean = g[g.kind == "clean"].set_index("sector")
            qrep = g[g.kind == "qlp_rep"].set_index("sector")
            for sec in sorted(set(clean.index) | set(qrep.index)):
                if sec in clean.index:
                    dd = clean.loc[sec].to_dict()
                    dd["sector"] = int(sec)
                    recs.append(dd)
                elif sec in qrep.index:
                    dd = qrep.loc[sec].to_dict()
                    dd["sector"] = int(sec)
                    recs.append(dd)
    best = pd.DataFrame(recs)
    best.to_csv(OUT / "planet_shift_best.csv", index=False)

    times_all = []
    for tic in pt.STARS:
        for kind in ["best", "clean", "qlp_raw", "qlp_rep", "only_TESSSPOC", "only_SPOC"]:
            if kind == "best":
                g = best[best.tic == tic].copy()
            else:
                g = d[(d.tic == tic) & (d.kind == kind) & d.valid].copy()
            if len(g) == 0:
                continue
            for typ in ("p", "s"):
                gg = g[g.type == typ].copy()
                if len(gg) < 2:
                    continue
                tt = build_times(gg, tic)
                tt, q = common_period_fit(tt)
                tt["kind"] = kind
                tt["tic"] = tic
                times_all.append(tt)

    times = pd.concat(times_all, ignore_index=True)
    times.to_csv(OUT / "planet_times_all.csv", index=False)
    cols = ["tic", "kind", "type", "sector", "prov", "time_btjd", "cycle", "oc_seconds",
            "err_seconds", "n_eclipses"]
    times[cols].to_csv(TEAM / "planet_times.csv", index=False)
    print("wrote planet_times.csv", times.shape)
    pd.set_option("display.width", 260)
    for tic in pt.STARS:
        print("\n=====", tic)
        for kind in ["best", "qlp_raw", "qlp_rep"]:
            q = times[(times.tic == tic) & (times.kind == kind)]
            if not len(q):
                continue
            print(" ", kind)
            for typ in ("p", "s"):
                qq = q[q.type == typ].sort_values("cycle")
                print("   ", typ, " ".join(f"s{int(r.sector)}:{r.oc_seconds:+.1f}" for r in qq.itertuples()))

    # LTTE wave fits for the two clock-wave stars
    rows = []
    for tic in LTTE:
        amp, pw = LTTE[tic]
        for kind in ["best", "clean", "qlp_raw", "qlp_rep", "only_TESSSPOC", "only_SPOC"]:
            for typ in ("p", "s"):
                q = times[(times.tic == tic) & (times.kind == kind) & (times.type == typ)]
                if len(q) < 4:
                    continue
                w = fit_wave(q, pw, amp)
                w.update(tic=tic, kind=kind, type=typ)
                rows.append(w)
    wv = pd.DataFrame(rows)
    wv.to_csv(OUT / "planet_ltte_wave_test.csv", index=False)
    print("\nFixed-period Table-2 wave test (own linear ephemeris per type):")
    print(wv[["tic", "kind", "type", "n", "dchi2", "amp_min", "paper_amp_min", "Pwave",
              "rms_lin"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
