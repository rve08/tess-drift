"""57-ds3-a: C2/C3 tests (P/2 fold, residuals, periodogram, odd/even cycles)."""
from __future__ import annotations

import pathlib
import sys

import numpy as np
import pandas as pd
from astropy.timeseries import LombScargle

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from oe_lib import D, P_FID, load_dataset, fit_sector  # noqa: E402

DATASETS = ["cut_r1.5", "cut_r2.5", "QLP", "TARS"]
SECTORS = {"cut_r1.5": (7, 34, 88, 111), "cut_r2.5": (7, 34, 88, 111),
           "QLP": (7, 34, 88), "TARS": (7, 34, 88)}
P_HALF = P_FID / 2.0

rows = []
phase_half_rows = []
odd_rows = []


def wrap(x, P):
    return (x + 0.5 * P) % P - 0.5 * P


for dataset in DATASETS:
    big_t = []
    big_f = []
    big_in = []
    big_par = []
    for sec in SECTORS[dataset]:
        rec = load_dataset(dataset, sec)
        t = rec["t"]
        y = rec["flux"] / np.median(rec["flux"])
        out, res = fit_sector(t, y, rec["texp"])
        th = res.x
        from oe_lib import model
        resid = y - model(th, t, rec["texp"], out["tmid"])
        sig = 1.4826 * np.median(np.abs(resid - np.median(resid)))
        keep = np.abs(resid - np.median(resid)) < 5 * max(sig, 1e-6)
        t, y, resid = t[keep], y[keep], resid[keep]
        rms = float(np.std(resid))
        # C3: phase-binned residual (100 bins at P)
        phi = ((t - out["T_p"]) / P_FID) % 1.0
        nb = 100
        bi = np.minimum((phi * nb).astype(int), nb - 1)
        cnt = np.bincount(bi, minlength=nb)
        m = np.bincount(bi, weights=resid, minlength=nb) / np.maximum(cnt, 1)
        sd = np.sqrt(np.bincount(bi, weights=resid ** 2, minlength=nb) / np.maximum(cnt, 1)
                     - m ** 2)
        valid = cnt >= 5
        zbin = np.where(valid, m / (sd / np.sqrt(np.maximum(cnt, 1))), 0.0)
        kmin = int(np.argmin(np.where(valid, m, 9.0)))
        kmaxz = int(np.argmin(np.where(valid, zbin, 9.0)))
        # LS on residuals: 0.2-10 d
        ls = LombScargle(t, resid, fit_mean=False, center_data=True)
        freq, power = ls.autopower(minimum_frequency=1 / 10.0, maximum_frequency=5.0,
                                   samples_per_peak=5, method="fast")
        ip = int(np.argmax(power))
        fap = float(ls.false_alarm_probability(power[ip], minimum_frequency=1 / 10.0,
                                               maximum_frequency=5.0, method="baluev"))
        # C2: P/2 fold of the raw normalized light curve
        ph2 = ((t - out["T_p"]) / P_HALF) % 1.0
        # phase2 = 0.5 corresponds to old phases 0.25 and 0.75 (between eclipses)
        selh = np.abs(ph2 - 0.5) < 0.04
        selo = (np.abs(wrap(t - out["T_p"], P_HALF)) > 0.15) & (np.abs(wrap(t - out["T_p"] - 0.5 * P_HALF, P_HALF)) > 0.05)
        # simple OOT region: old phase between eclipses away from both
        oldphi = ((t - out["T_p"]) / P_FID) % 1.0
        oot = (np.minimum(oldphi, 1 - oldphi) > 0.08) & (np.abs(oldphi - 0.5) > 0.08)
        oot_med = float(np.median(y[oot]))
        depth_half = 1 - float(np.mean(y[selh]) / oot_med) if selh.sum() else np.nan
        e_depth_half = float(np.std(y[selh]) / oot_med / np.sqrt(max(selh.sum(), 1))) if selh.sum() else np.nan
        phase_half_rows.append(dict(dataset=dataset, sector=sec, n=len(t), n_half=int(selh.sum()),
                                    half_depth=depth_half, e_half_depth=e_depth_half,
                                    half_z=depth_half / e_depth_half if e_depth_half else np.nan))
        rows.append(dict(dataset=dataset, sector=sec, n=len(t), rms_resid=rms,
                         bin_min_resid=float(m[kmin]), bin_min_phase=float((kmin + 0.5) / nb),
                         bin_min_z=float(zbin[kmin]), bin_min_cnt=int(cnt[kmin]),
                         bin_max_z=float(zbin[kmaxz]),
                         ls_best_period_d=float(1 / freq[ip]), ls_max_power=float(power[ip]),
                         ls_fap=float(fap)))
        # odd/even primary depths: central window |phase|<0.005 around fitted primary
        ncyc = np.round((t - out["T_p"]) / P_FID).astype(int)
        ph = wrap(t - out["T_p"], P_FID) / P_FID
        central = np.abs(ph) < 0.005
        # baseline = same sector mean of points in 0.08<|phase|<0.3
        base = (np.abs(ph) > 0.08) & (np.abs(ph) < 0.3)
        bmean = float(np.mean(y[base]))
        for par, name in [(0, "even"), (1, "odd")]:
            s = central & (ncyc % 2 == par)
            odd_rows.append(dict(dataset=dataset, sector=sec, parity=name, n=int(s.sum()),
                                 depth=1 - float(np.mean(y[s]) / bmean) if s.sum() else np.nan,
                                 err=float(np.std(y[s]) / bmean / np.sqrt(max(s.sum(), 1))) if s.sum() else np.nan))

res_df = pd.DataFrame(rows)
res_df.to_csv(D / "oe_residuals.csv", index=False)
pd.set_option("display.width", 300)
print(res_df.to_string(index=False, float_format=lambda x: f"{x:.4g}"))
ph_df = pd.DataFrame(phase_half_rows)
ph_df.to_csv(D / "oe_halfphase_test.csv", index=False)
print("\n=== P/2 phase 0.5 (old 0.25/0.75) dip test:")
print(ph_df.to_string(index=False, float_format=lambda x: f"{x:.4g}"))
print("max |half_z|:", ph_df.half_z.abs().max(), "sectors with >3sig:",
      int((ph_df.half_z.abs() > 3).sum()), "max depth:", ph_df.half_depth.max())
odd_df = pd.DataFrame(odd_rows)
odd_df.to_csv(D / "oe_oddeven.csv", index=False)
print("\n=== odd/even primary central depth per sector:")
print(odd_df.to_string(index=False, float_format=lambda x: f"{x:.4g}"))
for ds in DATASETS:
    d = odd_df[odd_df.dataset == ds]
    ev = d[d.parity == "even"].dropna()
    od = d[d.parity == "odd"].dropna()
    if len(ev) and len(od):
        we = 1 / ev.err ** 2
        wo = 1 / od.err ** 2
        me = np.sum(we * ev.depth) / we.sum()
        mo = np.sum(wo * od.depth) / wo.sum()
        print(ds, "pooled even", round(me, 4), "+-", round(1 / np.sqrt(we.sum()), 4),
              "odd", round(mo, 4), "+-", round(1 / np.sqrt(wo.sum()), 4),
              "diff", round(me - mo, 4), "+-", round(np.sqrt(1 / we.sum() + 1 / wo.sum()), 4))
