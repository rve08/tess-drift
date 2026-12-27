"""48-ds2-0: local per-season eclipse depths in ASAS-SN with free centre shift.

For every band/season/eclipse type, the TESS common-shape template is fitted
to the ASAS-SN magnitudes with a free centre shift (searches +-shift_max days
around the TESS-extrapolated phase, so eclipse-timing O-C variations do not
smear or bias the depth).  Baseline = median of the season's out-of-eclipse
points.  Depth A solved linearly for every trial shift; the shift with the
largest chi2 reduction is kept; e_A = residual scatter / sqrt(sum G^2).
Saves asassn_local_fits.csv.
"""
from __future__ import annotations
import pathlib, sys
import numpy as np
import pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kt_lib import load_asassn, ROOT
from kt_tess_model import profile

OUT = ROOT / "asassn_local_fits.csv"
GAP = 60.0
CONF = {
    "349202681": dict(P=9.04078807, T0=1494.166719, T0ref=1494.15269, sep=[4.058566, -0.0007386, 9.8007e-07],
                      hp=0.1513, pp=4.0, hs=0.1870, ps=4.0, shift_p=0.15, shift_s=0.20),
    "453535118": dict(P=3.47619079, T0=1601.603065, hp=0.0608, pp=2.55, hs=0.0600, ps=2.55, shift_p=0.12, shift_s=0.12),
}


def wrap(x, P):
    return ((x + 0.5 * P) % P) - 0.5 * P


def season_split(x, gap=GAP):
    t = np.sort(x.btjd.to_numpy(float))
    br = np.where(np.diff(t) > gap)[0]
    starts = np.r_[t[0], t[br + 1]]
    sid = np.searchsorted(starts, x.btjd.to_numpy(float), side="right") - 1
    return sid, len(starts)


def local_fit(sub, conf, which, shift_max, step=0.002):
    t = sub.btjd.to_numpy(float)
    m = sub.mag.to_numpy(float)
    P = conf["P"]
    x0 = wrap(t - conf["T0"], P)     # offset from nearest predicted primary centre
    if which == "P":
        off = x0
        h, p = conf["hp"], conf["pp"]
    else:
        if "sep" in conf:
            tp_near = t - x0
            ns = (tp_near - conf["T0"]) / P
            c0, c1, c2 = conf["sep"]
            sep = c0 + c1 * ns + c2 * ns * ns
            off = wrap(x0 - sep, P)
        else:
            off = wrap(x0 + 0.5 * P, P)
        h, p = conf["hs"], conf["ps"]
    # baseline: points far from both eclipses in the model prediction
    xp = wrap(t - conf["T0"], P)
    if "sep" in conf:
        tp_near = t - xp
        ns = (tp_near - conf["T0"]) / P
        c0, c1, c2 = conf["sep"]
        sep = c0 + c1 * ns + c2 * ns * ns
        xs = wrap(xp - sep, P)
    else:
        xs = wrap(xp + 0.5 * P, P)
    near = (np.abs(xp) < 0.07 * P) | (np.abs(xs) < 0.07 * P)
    oot = ~near
    if oot.sum() >= max(10, 0.2 * len(t)):
        base = float(np.median(m[oot]))
    else:
        base = float(np.median(m))
    d = m - base       # positive = fainter
    shifts = np.arange(-shift_max, shift_max + step / 2, step)
    best = None
    for sh in shifts:
        G = profile(wrap(off - sh, P), h, p)
        S2 = float(np.sum(G * G))
        if S2 < 1e-12:
            continue
        Sd = float(np.sum(G * d))
        A = Sd / S2
        # objective: A^2 * S2 (chi2 reduction, same for homoscedastic noise)
        score = A * A * S2 if A > 0 else 0.0
        if best is None or score > best[0]:
            best = (score, sh, A, S2)
    score, sh, A, S2 = best
    G = profile(wrap(off - sh, P), h, p)
    r = d - A * G
    # residual scatter from the eclipse window and nearby
    w = G > 0.02
    sig = 1.4826 * np.median(np.abs(r[w] - np.median(r[w]))) if w.sum() >= 5 else np.nan
    if not np.isfinite(sig) or sig <= 0:
        sig = 1.4826 * np.median(np.abs(d - np.median(d)))
    eA = sig / np.sqrt(S2)
    return dict(n=len(t), n_in=int((G > 0.2).sum()), n_eff=float(np.sum(G) ** 2 / S2), baseline=base, shift_d=float(sh),
                shift_h=float(sh * 24), depth_mag=float(A), e_depth_mag=float(eA), snr=float(A / eA), resid_sig=float(sig),
                sep_used=(sep.mean() if "sep" in conf else 0.0))


if __name__ == "__main__":
    rows = []
    if OUT.exists():
        rows = pd.read_csv(OUT).to_dict("records")
    have = set((str(r["tic"]), r["band"]) for r in rows)
    for tic in ["349202681", "453535118"]:
        for band in ["g", "V"]:
            if (tic, band) in have:
                print("already", tic, band); continue
            d = load_asassn(tic, quality0=True)
            x = d[d.band == band].copy().sort_values("btjd").reset_index(drop=True)
            # same robust pre-clip as global fit
            med = np.median(x.mag); mad = 1.4826 * np.median(np.abs(x.mag - med))
            x = x[(x.mag > med - 6 * mad) & (x.mag < med + 0.3)].reset_index(drop=True)
            sid, ns = season_split(x)
            x["sid"] = sid
            counts = x.sid.value_counts()
            print("==", tic, band, "n", len(x), "seasons", ns, flush=True)
            for s in sorted(counts.index):
                sub = x[x.sid == s]
                if len(sub) < 25:
                    continue
                for which, shift in [("P", CONF[tic]["shift_p"]), ("S", CONF[tic]["shift_s"])]:
                    r = local_fit(sub, CONF[tic], which, shift)
                    r.update(tic=tic, band=band, season=int(s), which=which, t_start=float(sub.btjd.min()), t_end=float(sub.btjd.max()),
                             t_mean=float(sub.btjd.mean()))
                    rows.append(r)
                    print("  %s s%2d n=%4d nin=%2d neff=%5.1f base=%.3f shift=%+5.2fh depth=%+.4f+-%.4f mag snr=%+5.1f sig=%.4f" % (
                        which, s, r["n"], r["n_in"], r["n_eff"], r["baseline"], r["shift_h"], r["depth_mag"], r["e_depth_mag"], r["snr"], r["resid_sig"]), flush=True)
            pd.DataFrame(rows).to_csv(OUT, index=False)
    print("saved", OUT)
