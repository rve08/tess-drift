"""48-ds2-0: detailed ASAS-3 eclipse detection/fit for TIC 453535118 (2000-2009).

Own code.  1) Fine matched-filter profiles at the best search period.
2) Simultaneous primary+secondary template fit with linear seasonal baselines,
   period and primary phase refined by profile chi2.
3) Per-season (and per-year) primary/secondary depths.
Writes asas3_453535118_summary.json, asas3_453535118_seasons.csv, asas3_453535118_oc_profile.csv.
"""
from __future__ import annotations
import json, pathlib, sys
import numpy as np, pandas as pd
from scipy.optimize import minimize
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kt_lib import load_asas3, ROOT
from kt_tess_model import profile

OUT = ROOT / "asas3"
TIC = "453535118"; ASAS_ID = "134152-5547.3"
H = 0.0608; PW = 2.55
GAP = 60.0


def wrap(x, P):
    return ((x + 0.5 * P) % P) - 0.5 * P


def seasons(t, gap=GAP):
    ts = np.sort(t); br = np.where(np.diff(ts) > gap)[0]
    starts = np.r_[ts[0], ts[br + 1]]
    sid = np.searchsorted(starts, t, side="right") - 1
    return sid, len(starts)


d = load_asas3(TIC, ASAS_ID)
t = d.btjd.to_numpy(float); m = d.MAG_0.to_numpy(float); mer = d.MER_0.to_numpy(float)
sid, nseas = seasons(t)
# robust clip extreme outliers (>0.25 mag from seasonal median)
med_s = np.array([np.median(m[sid == s]) for s in range(nseas)])
r0 = m - med_s[sid]
keep = np.abs(r0) < 0.25
print("ASAS-3", TIC, ASAS_ID, "n", len(d), "kept", int(keep.sum()), "seasons", nseas, "MAD sigma", 1.4826 * np.median(np.abs(r0[keep] - np.median(r0[keep]))))
t, m, sid = t[keep], m[keep], sid[keep]
nseas = int(sid.max() + 1)
rbase = m - np.array([np.median(m[sid == s]) for s in range(nseas)])[sid]
sig = 1.4826 * np.median(np.abs(rbase - np.median(rbase)))

# season time groups for reporting
srows = []
results = {}
# --- 1. matched filter profiles at best search period
search = pd.read_csv(OUT / "search_453535118.csv").sort_values("snr", ascending=False).reset_index(drop=True)
best = search.iloc[0]
P_best_s, tau_best_s = float(best.P), float(best.tau)
T0ref = 1601.603065
print("search best P=%.8f tau=%.5f snr=%.2f A=%.4f" % (P_best_s, tau_best_s, best.snr, best.A_mag))


def mf_profile(P, taus):
    x = wrap(t - T0ref, P)
    out = []
    for tau in taus:
        G = profile(wrap(x - tau, P), H, PW)
        S2 = np.sum(G * G)
        A = np.sum(G * rbase) / S2
        out.append((tau, A, A * np.sqrt(S2) / sig, S2))
    return pd.DataFrame(out, columns=["tau", "A_mag", "snr", "sumG2"])


# fine profile around tau at best P, around primary & +P/2
prof = mf_profile(P_best_s, np.arange(-0.5 * P_best_s, 0.5 * P_best_s, 0.001))
prof.to_csv(OUT / "asas3_453535118_oc_profile.csv", index=False)
# find local maxima separated by >0.02 d
order = prof.sort_values("snr", ascending=False)
peaks = []
for _, row in order.iterrows():
    if all(min(abs(row.tau - p[0]), P_best_s - abs(row.tau - p[0])) > 0.03 for p in peaks):
        peaks.append((row.tau, row.A_mag, row.snr))
    if len(peaks) >= 6:
        break
print("fine matched-filter peaks at P_best (tau, A_mag, SNR):", [(round(a, 4), round(b, 4), round(c, 2)) for a, b, c in peaks])
print("primary-peak minus secondary-peak(s) in days mod P:")
for a, b, c in peaks[1:]:
    dsep = (peaks[0][0] - a) % P_best_s
    print("   sep %.5f d = %.5f P" % (dsep, dsep / P_best_s))
results["fine_peaks"] = peaks

# --- 2. simultaneous fit: parameters P, taup, taus (free), linear A_p, A_s per season? First global A_p,A_s + per-season baselines
def design_and_solve(P, taup, taus, per_season_amp=False, both=True):
    x = wrap(t - T0ref, P)
    Gp = profile(wrap(x - taup, P), H, PW)
    Gs = profile(wrap(x - taus, P), H, PW) if both else np.zeros_like(t)
    cols = []
    for s in range(nseas):
        cols.append((sid == s).astype(float))
    if per_season_amp:
        for s in range(nseas):
            ms = (sid == s).astype(float)
            cols.append(ms * Gp); cols.append(ms * Gs)
    else:
        cols.append(Gp); cols.append(Gs)
    X = np.column_stack(cols)
    coef, *_ = np.linalg.lstsq(X, m, rcond=None)
    r = m - X @ coef
    return coef, r, X, Gp, Gs

taup0 = tau_best_s
taus0 = tau_best_s - 0.5 * P_best_s  # secondary is before primary by half period in TESS (Ts=Tp-P/2)
def obj(th):
    P, taup, taus = th
    coef, r, X, _, _ = design_and_solve(P, taup, taus, per_season_amp=False, both=True)
    return float(np.sum(r * r))

# find best secondary phase around taup-P/2: scan
x = wrap(t - T0ref, P_best_s)
sc = []
for taus in np.arange(taus0 - 0.15, taus0 + 0.15, 0.002):
    coef, r, X, _, _ = design_and_solve(P_best_s, taup0, taus, per_season_amp=False, both=True)
    sc.append((float(np.sum(r * r)), taus))
sc.sort()
taus_best = sc[0][1]
print("secondary phase scan best taus=%.5f chi2=%.5f (start %.5f)" % (taus_best, sc[0][0], taus0))
res = minimize(obj, [P_best_s, taup0, taus_best], method="Nelder-Mead", options=dict(xatol=1e-8, fatol=1e-10, maxiter=3000, maxfev=5000))
P_fit, taup_fit, taus_fit = res.x
coef, r, X, Gp, Gs = design_and_solve(P_fit, taup_fit, taus_fit, per_season_amp=False, both=True)
n, k = len(t), X.shape[1]
var = np.sum(r * r) / (n - k)
cov = np.linalg.pinv(X.T @ X) * var
err = np.sqrt(np.maximum(np.diag(cov), 0))
b_amp = coef[nseas:]; e_amp = err[nseas:]
print("JOINT FIT 453 ASAS-3: P=%.8f tau_p=%.5f tau_s=%.5f  sep=%.5f d (%.5f P, expected %.5f)" % (P_fit, taup_fit, taus_fit, (taup_fit - taus_fit) % P_fit, ((taup_fit - taus_fit) % P_fit) / P_fit, 0.5))
print("   A_p=%.4f +- %.4f mag (frac %.4f)  A_s=%.4f +- %.4f mag (frac %.4f)  resid MAD=%.4f  chi2red=%.3f" % (
    b_amp[0], e_amp[0], 1 - 10 ** (-0.4 * b_amp[0]), b_amp[1], e_amp[1], 1 - 10 ** (-0.4 * b_amp[1]), 1.4826 * np.median(np.abs(r - np.median(r))), var / np.var(m)))
# parameter uncertainties by scanning chi2 (profile)
Pscan = []
for Pt in np.arange(P_fit - 2e-4, P_fit + 2e-4 + 1e-6, 2e-5):
    # re-opt taup,taus at fixed P
    rr = minimize(lambda th: obj([Pt, th[0], th[1]]), [taup_fit, taus_fit], method="Nelder-Mead", options=dict(xatol=1e-8, fatol=1e-10, maxiter=1200))
    coef2, r2, X2, _, _ = design_and_solve(Pt, rr.x[0], rr.x[1], per_season_amp=False, both=True)
    Pscan.append((float(Pt), float(np.sum(r2 * r2)), float(rr.x[0]), float(rr.x[1])))
Pscan = pd.DataFrame(Pscan, columns=["P", "chi2", "taup", "taus"])
print("P scan (relative chi2):")
print(Pscan.assign(dchi2=Pscan.chi2 - Pscan.chi2.min()).to_string(index=False, float_format=lambda v: "%.5f" % v))
results.update(dict(tic=TIC, asas_id=ASAS_ID, n=int(n), nseasons=int(nseas), sigma=float(sig), P_fit=float(P_fit), taup_fit=float(taup_fit), taus_fit=float(taus_fit),
                    T0ref=T0ref, H=H, PW=PW, A_p_mag=float(b_amp[0]), e_A_p_mag=float(e_amp[0]), A_s_mag=float(b_amp[1]), e_A_s_mag=float(e_amp[1]),
                    depth_p_frac=float(1 - 10 ** (-0.4 * b_amp[0])), e_depth_p_frac=float(10 ** (-0.4 * b_amp[0]) * np.log(10) * 0.4 * e_amp[0]),
                    sep_d=float((taup_fit - taus_fit) % P_fit), sep_phase=float(((taup_fit - taus_fit) % P_fit) / P_fit), resid_mad=float(1.4826 * np.median(np.abs(r - np.median(r))))))

# --- 3. per-season amplitudes (fixed global P, phases)
coefs, rs, Xs, Gpm, Gsm = design_and_solve(P_fit, taup_fit, taus_fit, per_season_amp=True, both=True)
npar = Xs.shape[1]
vars_ = np.sum(rs * rs) / (n - npar)
covs = np.linalg.pinv(Xs.T @ Xs) * vars_
errs = np.sqrt(np.maximum(np.diag(covs), 0))
# sigma from residuals of local eclipse window to scale amp errors? use global residual sigma of full fit
sig_res = 1.4826 * np.median(np.abs(rs - np.median(rs)))
season_rows = []
for s in range(nseas):
    sub = sid == s
    Ap = coefs[nseas + 2 * s]; As = coefs[nseas + 2 * s + 1]
    eAp = errs[nseas + 2 * s]; eAs = errs[nseas + 2 * s + 1]
    season_rows.append(dict(season=s, n=int(sub.sum()), t_start=float(t[sub].min()), t_end=float(t[sub].max()), t_mean=float(t[sub].mean()),
                            n_p_eff=float(np.sum(Gpm[sub]) ** 2 / np.sum(Gpm[sub] ** 2)), n_s_eff=float(np.sum(Gsm[sub]) ** 2 / np.sum(Gsm[sub] ** 2)),
                            n_p_in=int((Gpm[sub] > 0.2).sum()), n_s_in=int((Gsm[sub] > 0.2).sum()),
                            A_p_mag=float(Ap), e_A_p_mag=float(eAp), A_s_mag=float(As), e_A_s_mag=float(eAs),
                            baseline=float(coefs[s]), resid_sig=float(np.std(rs[sub]))))
seasons_df = pd.DataFrame(season_rows)
seasons_df.to_csv(OUT / "asas3_453535118_seasons.csv", index=False)
print("\nPER-SEASON ASAS-3 453535118 (fixed P,tau):")
print(seasons_df[["season", "n", "t_start", "t_end", "n_p_in", "n_p_eff", "A_p_mag", "e_A_p_mag", "n_s_in", "n_s_eff", "A_s_mag", "e_A_s_mag"]].to_string(index=False, float_format=lambda v: "%.4f" % v))
(OUT / "asas3_453535118_summary.json").write_text(json.dumps(results, indent=1, default=float))
print("saved summary")
