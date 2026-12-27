"""48-ds2-a: test the seven claimed second rhythms in TESS out-of-eclipse light.

For each sector: fold at inner P_in, mask inner primary/secondary eclipses
(phase bins with significant deficits), keep OOT points.  Then fold OOT at
the candidate P2: 20-bin means, matched box depth/SNR, and global + per-sector
sinusoid amplitude/phase at P2.  Saves p2_summary.json / p2_epochs.csv.
"""
from __future__ import annotations
import json, pathlib, sys
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cl_lib import primary_tess, info, ROOT

INFO = info()
SEVEN = ["356318101", "279563154", "242294505", "240968435", "66033395", "80379953", "48207256"]
out = {}; epoch_rows = []

def mad_sig(x):
    x = x[np.isfinite(x)]
    return 1.4826 * np.median(np.abs(x - np.median(x))) if len(x) else np.nan

for tic in SEVEN:
    pin = float(INFO[tic]["P_in"]); p2 = float(INFO[tic]["second_period"])
    prim = primary_tess(tic)
    oot = []
    print("\n########", tic, "P_in %.5f P2 %.6f  freq ratio P_in/P2=%.4f  P2/P_in=%.4f" % (pin, p2, pin / p2, p2 / pin))
    for r in prim:
        t = r["t"]; y = r["y"]; sec = r["sector"]
        nb = 200; ph = ((t - t.min()) / pin) % 1.0; bi = np.minimum((ph * nb).astype(int), nb - 1)
        cnt = np.bincount(bi, minlength=nb)
        med = np.array([np.median(y[bi == k]) if cnt[k] > 0 else np.nan for k in range(nb)])
        valid = cnt >= max(3, 0.3 * np.median(cnt[cnt > 0]))
        maxdef = np.nanmax(1 - med[valid])
        sig = mad_sig(y)
        thr = np.maximum(5 * sig / np.sqrt(np.maximum(cnt, 1)), 0.18 * maxdef)
        bad = valid & ((1 - med) > thr)
        # dilate +-1 bin
        bad = np.convolve(bad.astype(int), np.ones(3, int), mode="same") > 0
        keep = ~bad[bi]
        scat = mad_sig(y[keep]); frac = 1 - keep.mean()
        print("  S%-3d %-9s n=%5d masked %.1f%%  maxEclipseDef %.3f  OOT scatter %.4f  eclipse bins %d" % (sec, r["prov"], len(t), 100 * frac, maxdef, scat, int(bad.sum())))
        oot.append(dict(t=t[keep], y=y[keep], sector=sec, sig=scat, sec_t0=t.min()))
    if not oot: continue
    t = np.concatenate([q["t"] for q in oot]); y = np.concatenate([q["y"] for q in oot]); sid = np.concatenate([np.full(len(q["t"]), q["sector"]) for q in oot])
    sig = mad_sig(y)
    # remove per-sector mean/median
    for q in oot:
        m = sid == q["sector"]
        y[m] -= np.median(y[m])
    # fold at P2, 20 bins
    t0 = t.min(); ph = ((t - t0) / p2) % 1.0; nb = 20; bi = np.minimum((ph * nb).astype(int), nb - 1)
    cnt = np.bincount(bi, minlength=nb); mean = np.bincount(bi, weights=y, minlength=nb) / np.maximum(cnt, 1)
    sd = sig / np.sqrt(np.maximum(cnt, 1)); z = -mean / sd
    k = int(np.argmax(z))
    print("  OOT folded at P2: deficit%% bins: " + " ".join("%+5.2f" % (-m * 100) for m in mean))
    print("                    z:               " + " ".join("%+5.1f" % q for q in z))
    print("  best 0.05-phase bin %d (phase %.3f) depth %.3f%% z=%.1f" % (k, (k + .5) / nb, -mean[k] * 100, z[k]))
    # sinusoid global
    w = 2 * np.pi / p2
    X = np.column_stack([np.cos(w * (t - t0)), np.sin(w * (t - t0))])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    A = float(np.hypot(*coef)); ph0 = float(np.arctan2(coef[1], coef[0]))
    print("  global sinusoid at P2: amplitude %.4f mag/frac (%.2f%%)  phase %.2f rad" % (A, A * 100, ph0))
    # per-sector sinusoid & per-sector same-phase box
    sin_rows = []
    for q in oot:
        tt = q["t"]; yy = q["y"] - np.median(q["y"])
        Xs = np.column_stack([np.ones(len(tt)), np.cos(w * (tt - t0)), np.sin(w * (tt - t0))])
        c, *_ = np.linalg.lstsq(Xs, yy, rcond=None)
        amp = float(np.hypot(c[1], c[2])); phase = float(np.arctan2(c[2], c[1]))
        # residual scatter
        rr = yy - Xs @ c; es = mad_sig(rr); eamp = es * np.sqrt(2 / len(tt))
        sin_rows.append(dict(tic=tic, sector=int(q["sector"]), n=len(tt), amp=amp, eamp=eamp, phase=phase, sig=es))
        # box at global best phase (same phase grid)
        phs = ((tt - t0) / p2) % 1.0
        # bin width 0.1 centred at phase (k+.5)/20 -> mask within 0.05 (half width .05 phase); use 4? GPT width 0.10 phase -> bin 0.1
        # here our 20 bins are 0.05 wide; use half-width 0.05 around centre
        c0 = (k + .5) / 20.0
        dd = ((phs - c0 + .5) % 1 - .5)
        m = np.abs(dd) < 0.05
        # opposite half-strength: phases 0.5 away? GPT uses opposite bins 5:10,0:5 = half-cycle shifted same width; apply +0.5
        mo = np.abs(((phs - c0 + .5) % 1 - .5)) >= 0.5 - 0.05 if False else np.abs(((phs - c0 - 0.5 + .5) % 1) - .5) < 0.05
        depth = -(np.mean(yy[m]) + 0.5 * np.mean(yy[mo])) if m.sum() >= 3 else np.nan
        ebox = es * np.sqrt(1 / max(m.sum(), 1) + 0.25 / max(mo.sum(), 1)) if m.sum() >= 3 else np.nan
        sin_rows[-1].update(nbox=int(m.sum()), depth_box=float(depth), e_box=float(ebox), snr_box=float(depth / ebox) if ebox > 0 else np.nan)
    for zrow in sin_rows:
        print("    S%-3d n=%5d sin_amp=%.4f+-%.4f (%.2f%%) phase=%+5.2f rad   box_depth=%.4f+-%.4f z=%+.1f nbox=%d" % (zrow["sector"], zrow["n"], zrow["amp"], zrow["eamp"], zrow["amp"] * 100, zrow["phase"], zrow.get("depth_box", np.nan), zrow.get("e_box", np.nan), zrow.get("snr_box", np.nan), zrow.get("nbox", 0)))
        epoch_rows.append(zrow)
    out[tic] = dict(P_in=pin, P2=p2, ratio_Pin_P2=pin / p2, P2_Pin=p2 / pin, global_sin_amp=A, global_sin_phase=ph0, best_bin=k, best_phase=(k + .5) / 20, best_depth=float(-mean[k]), best_z=float(z[k]), n_oot=len(t), oot_sigma=float(sig), sectors=sin_rows)
(ROOT / "p2_summary.json").write_text(json.dumps(out, indent=1, default=float))
pd.DataFrame(epoch_rows).to_csv(ROOT / "p2_sector_sinusoids.csv", index=False)
