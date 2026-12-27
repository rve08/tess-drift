"""Scan the downloaded TESS light curves for dip events that are neither the
predicted primary nor (where known) the secondary eclipse.  Job 30-ds3-b.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.ndimage import uniform_filter1d

import odd_tess_fit as ot

TEAM = pathlib.Path(__file__).resolve().parent
TESS = TEAM / "cache" / "odd" / "tess"
OUT = TEAM / "cache" / "odd"
BIN = 0.01
WIDTHS = [0.08, 0.12, 0.18, 0.27, 0.4, 0.6, 0.9, 1.3, 2.0, 3.0, 5.0]


def box_sum(a, k):
    return uniform_filter1d(np.asarray(a, float), size=k, mode="constant") * k


def scan_sector(t, y):
    t0, t1 = t.min(), t.max()
    nb = int(np.ceil((t1 - t0) / BIN))
    edges = t0 + np.arange(nb + 1) * BIN
    idx = np.digitize(t, edges) - 1
    idx = np.clip(idx, 0, nb - 1)
    df = pd.DataFrame({"i": idx, "y": y})
    med = df.groupby("i")["y"].median()
    cnt = df.groupby("i")["y"].size()
    yb = np.full(nb, np.nan)
    yb[med.index.to_numpy(int)] = med.to_numpy()
    used = np.isfinite(yb)
    sig = 1.4826 * np.median(np.abs(yb[used] - np.nanmedian(yb[used])))
    sig = max(sig, 1e-5)
    yf = np.where(used, yb, 0.0).astype(float)
    uf = used.astype(float)
    cand = []
    for w in WIDTHS:
        k = max(2, int(round(w / BIN)))
        inS = box_sum(yf, k)
        inC = box_sum(uf, k)
        wideS = box_sum(yf, 5 * k)
        wideC = box_sum(uf, 5 * k)
        outS = wideS - inS
        outC = wideC - inC
        ok = (inC > 0.65 * k) & (outC > 1.5 * k)
        with np.errstate(divide="ignore", invalid="ignore"):
            inmean = inS / inC
            outmean = outS / outC
            depth = outmean - inmean
            # effective noise of (outmean - inmean) using per-bin sigma
            neff = 1.0 / (1.0 / np.maximum(inC, 1) + 1.0 / np.maximum(outC, 1))
            snr = depth / (sig / np.sqrt(neff))
        snr[~ok] = 0
        depth[~ok] = 0
        # simple local-maximum selection
        from scipy.signal import find_peaks
        pk, _ = find_peaks(snr, height=5.0, distance=max(2, k // 2))
        for i in pk:
            if depth[i] < 0.015:
                continue
            cand.append(dict(tc=float(t0 + (i + 0.5) * BIN), width=w, depth=float(depth[i]),
                             snr=float(snr[i]), nbins=int(k), bin_start=float(t0 + i * BIN)))
    return pd.DataFrame(cand)


def main():
    L = pd.read_csv(TEAM.parent / "claude" / "chat2" / "long_eclipses.csv",
                    dtype={"gaia_dr4": str, "tic": str})
    L["tic_s"] = L["tic"].fillna("").str.replace(".0", "", regex=False)
    sub = L[~L["tic_s"].isin(ot.WEIGHED)].copy()
    R = pd.read_csv(TEAM / "odd_tess_events.csv", dtype={"tic_s": str, "g": str})
    # Predictions of primary/secondary phases come from the claude2 table;
    # the observed event centres are used to shift T0 to our own clock.
    out = []
    for tic, grp in sub[sub.tic_s.isin(set(R.tic_s))].groupby("tic_s"):
        r = grp.iloc[0]
        P = float(r.lap_d)
        T0 = float(r.eclipse_btjd)
        ph2 = float(r.second_phase) if pd.notna(r.second_phase) else np.nan
        ev = R[R.tic_s == tic]
        # shift T0 by the median offset of our fitted event centres
        offs = []
        for _, q in ev.iterrows():
            n = np.round((q.t0_fit - T0) / P)
            offs.append((q.t0_fit - (T0 + n * P)) / P)
        offp = float(np.median(offs)) if offs else 0.0
        T0s = T0 + offp * P
        for f in sorted(TESS.glob(f"{tic}_s*.fits")):
            sec = int(f.stem.split("_s")[1])
            t, y, _ = ot.load_lc(tic, sec)
            if len(t) < 100:
                continue
            cand = scan_sector(t, y)
            if len(cand) == 0:
                continue
            # known eclipse times in this sector (primary + known secondary)
            known_times = []
            n0 = int(np.floor((t.min() - T0s) / P)) - 1
            n1 = int(np.ceil((t.max() - T0s) / P)) + 1
            for n in range(n0, n1 + 1):
                for ph in ([0.0] + ([ph2] if np.isfinite(ph2) else [])):
                    ts = T0s + (n + ph) * P
                    if t.min() - 1 < ts < t.max() + 1:
                        known_times.append(ts)
            # also every observed event centre
            known_times += ev[ev.sector == sec]["t0_fit"].astype(float).tolist()
            # observed primary widths for masking: use the star's median T14
            Tmed = float(ev.T14_d.median()) if len(ev) else 0.3
            kept = []
            for _, c in cand.sort_values("snr", ascending=False).iterrows():
                if not known_times:
                    near = False
                else:
                    near = any(abs(c.tc - kt) < max(0.75 * Tmed, 0.5 * c.width, 0.08) for kt in known_times)
                if near:
                    continue
                if c.tc - c.width / 2 < t.min() + 0.02 or c.tc + c.width / 2 > t.max() - 0.02:
                    continue
                kept.append(dict(tic_s=tic, sector=sec, tc=c.tc, width=c.width, depth=c.depth, snr=c.snr))
            if kept:
                # merge duplicates at nearly the same time, keeping highest SNR
                kept = sorted(kept, key=lambda x: -x["snr"])
                merged = []
                for q in kept:
                    if all(abs(q["tc"] - m["tc"]) > max(0.25, 1.0 * max(q["width"], m["width"])) for m in merged):
                        merged.append(q)
                out += merged[:10]
                print(tic, sec, "extra", len(merged), [(round(q["tc"], 2), round(q["depth"], 3), round(q["snr"], 1)) for q in merged[:5]], flush=True)
    D = pd.DataFrame(out)
    D.to_csv(TEAM / "odd_extra_dips.csv", index=False)
    print("done; extra candidates", len(D), "stars", D.tic_s.nunique() if len(D) else 0, flush=True)


if __name__ == "__main__":
    main()
