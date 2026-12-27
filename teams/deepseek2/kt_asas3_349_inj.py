"""48-ds2-0: ASAS-3 2000-2009 non-detection and injection-recovery sensitivity
for TIC 349202681, plus a secondary-template search.

Same matched-filter search as kt_asas3_search (own code): subtract per-season
median, fold over trial period P and phase tau, template = TESS super-Gaussian
eclipse profile (primary h=0.1513 d,p=4; secondary h=0.1870 d,p=4).
Injections: top-hat fades of fractional flux depth d and duration equal to
the TESS FWHM (primary 7.30 h; secondary 9.50 h) at predicted eclipse epochs
for a randomly drawn period and phase in the scanned range; rerun the same
search; recovered if max SNR >= 5.  Outputs asas3_349202681_injection.csv,
asas3_349202681_nondetection.json.
"""
from __future__ import annotations
import json, pathlib, sys, time
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kt_lib import load_asas3, ROOT

OUT = ROOT / "asas3"
TIC = "349202681"; ASAS_ID = "073723-2257.1"
T0REF = 1494.15269
P0 = 9.040815
SPAN = 0.0010; DP = 0.0001; TAUSTEP = 0.02
DEPTHS = [0.005, 0.01, 0.015, 0.02, 0.025, 0.03, 0.04, 0.05, 0.07, 0.10, 0.13, 0.16]
NINJ = 30
SEED = 20261226


def wrap(x, P):
    return ((x + 0.5 * P) % P) - 0.5 * P


def subtract_season_medians(t, m, gap=60.0):
    order = np.argsort(t); ts = t[order]
    br = np.where(np.diff(ts) > gap)[0]
    starts = np.r_[ts[0], ts[br + 1]]
    sid = np.searchsorted(starts, t, side="right") - 1
    med = np.array([np.median(m[sid == s]) for s in range(len(starts))])
    return m - med[sid], sid


d = load_asas3(TIC, ASAS_ID)
t = d.btjd.to_numpy(float); m = d.MAG_0.to_numpy(float)
rbase, sid = subtract_season_medians(t, m)
sig = 1.4826 * np.median(np.abs(rbase - np.median(rbase)))
Ps = np.arange(P0 - SPAN, P0 + SPAN + DP / 2, DP)


_CACHE = {}


def build_cache(h, p):
    key = (h, p)
    if key in _CACHE:
        return _CACHE[key]
    cache = []
    for P in Ps:
        taus = np.arange(-0.5 * P, 0.5 * P, TAUSTEP)
        x = wrap(t - T0REF, P)
        dx = wrap(x[:, None] - taus[None, :], P)
        G = np.exp(-np.log(2) * np.minimum((np.abs(dx) / h) ** p, 700.0))
        S2 = (G * G).sum(axis=0)
        cache.append((P, taus, G, S2, np.sqrt(S2)))
    _CACHE[key] = cache
    return cache


def search(r, h, p, sig_in=sig):
    best = (-1e9, np.nan, np.nan, np.nan)
    for P, taus, G, S2, sqS2 in build_cache(h, p):
        Sd = G.T @ r
        A = Sd / S2
        snr = A * sqS2 / sig_in
        k = int(np.argmax(snr))
        if snr[k] > best[0]:
            best = (float(snr[k]), float(P), float(taus[k]), float(A[k]))
    return best


t0 = time.time()
res = {}
for tag, h, p, fwhm_h in [("primary", 0.1513, 4.0, 7.30), ("secondary", 0.1870, 4.0, 9.50)]:
    snr0, P0best, tau0, A0 = search(rbase, h, p)
    print("REAL %s template: max SNR=%.3f at P=%.7f tau=%.4f A=%.4fmagerr=%.4f  elapsed %.1fs" % (tag, snr0, P0best, tau0, A0, sig / np.sqrt(np.sum(np.exp(-2 * np.log(2) * np.minimum((np.abs(wrap(wrap(t - T0REF, P0best) - tau0, P0best) / h) ** p), 700)))), time.time() - t0), flush=True)
    res[tag] = dict(max_snr=snr0, P=P0best, tau=tau0, A_mag=A0, h=h, p=p, fwhm_h=fwhm_h, sigma_mag=sig)

# injection-recovery for each template
rng = np.random.default_rng(SEED)
rows = []
for tag, h, p, fwhm_h in [("primary", 0.1513, 4.0, 7.30), ("secondary", 0.1870, 4.0, 9.50)]:
    halfdur = 0.5 * fwhm_h / 24.0
    for depth in DEPTHS:
        dmag = -2.5 * np.log10(1.0 - depth)
        rec = 0
        snrs = []
        for j in range(NINJ):
            Pinj = P0 + rng.uniform(-0.9 * SPAN, 0.9 * SPAN)
            tauinj = rng.uniform(0.0, Pinj)
            # nearest predicted centre time (T0REF + tauinj + k Pinj)
            ph = wrap(t - T0REF - tauinj, Pinj)
            in_ecl = np.abs(ph) < halfdur
            m2 = m.copy()
            m2[in_ecl] += dmag
            r2, _ = subtract_season_medians(t, m2)
            snr, Pbest, taub, A = search(r2, h, p)
            snrs.append(snr)
            if snr >= 5.0:
                rec += 1
        rows.append(dict(template=tag, depth_frac=float(depth), delta_mag=float(dmag), n_inj=NINJ, n_recovered=rec, frac_recovered=rec / NINJ,
                         median_snr=float(np.median(snrs)), p10_snr=float(np.percentile(snrs, 10)), p90_snr=float(np.percentile(snrs, 90)),
                         min_snr=float(np.min(snrs)), max_snr=float(np.max(snrs))))
        print("INJ %s depth=%.3f (%.4f mag) recovered %2d/%d  SNR median %.1f p10 %.1f  elapsed %.0fs" % (tag, depth, dmag, rec, NINJ, np.median(snrs), np.percentile(snrs, 10), time.time() - t0), flush=True)
        pd.DataFrame(rows).to_csv(OUT / "asas3_349202681_injection.csv", index=False)

inj = pd.DataFrame(rows)
out = dict(tic=TIC, asas_id=ASAS_ID, n=len(t), nseasons=int(sid.max() + 1), sigma_mag=float(sig), thresholds=dict(SNR=5.0), NINJ=NINJ, seed=SEED,
           P0=P0, span=SPAN, dP=DP, tau_step=TAUSTEP, depths=DEPTHS, real=res)
(OUT / "asas3_349202681_nondetection.json").write_text(json.dumps(out, indent=1))
print("saved; elapsed %.0fs" % (time.time() - t0))
