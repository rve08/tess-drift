"""43-ds2-b: fold Gaia DR4 EPOCH_PHOTOMETRY on NSS two-body orbits, search for
a dip at the companion-in-front conjunction (or both conjunctions if no speeds).

Implements RULE_more_giants.md + addendum.  Writes results incrementally.
"""
import json, math, pathlib, sys, time
import numpy as np
import pandas as pd
from scipy.ndimage import convolve1d

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "more_giants"
RAW = ROOT / "raw"
OUT = TEAM / "more_giants.csv"
OUT_JSONL = ROOT / "results.jsonl"
REF = 936.875
NGRID = 1000
HG = np.array([5, 8, 12, 18, 25, 35, 50, 70, 90, 110, 130, 160], float) / NGRID
NROT = 1000
RNG = np.random.default_rng(20261226)
HASH = (TEAM / "RULE_more_giants.sha256").read_text().strip().split()[0]
HASH_ADD = ""

# -----------------------------------------------------------------------------
# controls from dark_nss.csv (same columns as needed) for selftest
# -----------------------------------------------------------------------------
CTRL = [5593826360487373696, 5404908173836312448, 427087807010098048]


def conj_time(row, nu_deg):
    P = float(row["period"]); e = float(row["eccentricity"])
    om = np.deg2rad(float(row["arg_periastron"])); tp = float(row["t_periastron"])
    if not (np.isfinite(P) and P > 0 and np.isfinite(e) and 0 <= e < 0.999 and
            np.isfinite(om) and np.isfinite(tp)):
        return np.nan
    nu = np.deg2rad(nu_deg) - om
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
    M = E - e * np.sin(E)
    return REF + tp + M / (2 * np.pi) * P


def has_speeds(row):
    for c in ("semi_amplitude_primary", "semi_amplitude_secondary"):
        if c in row and np.isfinite(row[c]) and row[c] > 0:
            return True
    c = "rv_n_good_obs_primary"
    if c in row and np.isfinite(row[c]) and row[c] > 0:
        return True
    return False


def load_epoch(sid):
    p = RAW / f"{int(sid)}.csv"
    if not p.exists() or p.stat().st_size < 500:
        return None
    try:
        d = pd.read_csv(p, usecols=lambda x: x in ("g_obs_time", "g_flux", "g_flux_error",
                                                   "bp_obs_time", "bp_flux", "rp_obs_time", "rp_flux"))
    except Exception:
        return None
    need = {"g_obs_time", "g_flux", "g_flux_error"}
    if not need.issubset(set(d.columns)):
        return None
    t = pd.to_numeric(d.g_obs_time, errors="coerce").to_numpy(float) - 1802.5
    f = pd.to_numeric(d.g_flux, errors="coerce").to_numpy(float)
    er = pd.to_numeric(d.g_flux_error, errors="coerce").to_numpy(float)
    ok = np.isfinite(t) & np.isfinite(f) & np.isfinite(er) & (f > 0) & (er > 0)
    t, f, er = t[ok], f[ok], er[ok]
    if len(t) < 5:
        return None
    med = np.median(f)
    if not np.isfinite(med) or med <= 0:
        return None
    f = f / med; er = er / med
    good = (f > 0.02) & (f < 10)
    return t[good], f[good], er[good]


def score_star(row, t, f, er, nrot=NROT, rng=None):
    if rng is None:
        rng = RNG
    n = len(t)
    if n < 20:
        return None
    T1 = conj_time(row, 90.0)
    T2 = conj_time(row, 270.0)
    if not np.isfinite(T1):
        return None
    P = float(row["period"])
    speeds = has_speeds(row)
    if not np.isfinite(T2):
        speeds = True  # cannot test second side
    med = np.median(f)
    mad = 1.4826 * np.median(np.abs(f - med))
    s = np.maximum(er, max(0.5 * mad, 0.002))
    w = 1.0 / (s * s)
    psi = ((t - T1) / P) % 1.0
    # grid
    bi = (psi * NGRID).astype(int) % NGRID
    wb = np.bincount(bi, weights=w, minlength=NGRID)
    fb = np.bincount(bi, weights=w * f, minlength=NGRID)
    cb = np.bincount(bi, minlength=NGRID).astype(float)
    St = w.sum(); Ft = (w * f).sum(); Ct = float(n)
    delta = ((T2 - T1) / P) % 1.0 if np.isfinite(T2) else 0.0
    j2 = int(round(delta * NGRID)) % NGRID
    nh = len(HG)
    SN = np.full((nh, NGRID), -np.inf)
    DEP = np.zeros((nh, NGRID))
    for ih, h in enumerate(HG):
        k = int(round(h * NGRID))
        ker = np.ones(2 * k + 1)
        Sw = convolve1d(wb, ker, mode="wrap")
        Sf = convolve1d(fb, ker, mode="wrap")
        Cn = convolve1d(cb, ker, mode="wrap")
        valid = (Sw > 0) & (Sw < St * (1 - 1e-9)) & (Cn >= 3) & ((Ct - Cn) >= 10)
        fbar_in = np.divide(Sf, Sw, out=np.zeros_like(Sf), where=Sw > 0)
        fbar_out = np.divide(Ft - Sf, St - Sw, out=np.zeros_like(Sf), where=(St - Sw) > 0)
        with np.errstate(divide="ignore", invalid="ignore"):
            D = 1.0 - fbar_in / fbar_out
            sig = np.sqrt(1.0 / np.where(Sw > 0, Sw, np.inf) +
                          1.0 / np.where(St - Sw > 0, St - Sw, np.inf)) / fbar_out
            sn = np.where(valid & np.isfinite(sig) & (sig > 0), D / sig, -np.inf)
        SN[ih] = sn
        DEP[ih] = np.where(valid, D, np.nan)
    # observed grid score (same grid statistic)
    if speeds:
        obs_by_w = SN[:, 0]
    else:
        obs_by_w = np.maximum(SN[:, 0], SN[:, j2])
    iw_best = int(np.argmax(obs_by_w))
    sn_grid_obs = float(obs_by_w[iw_best])
    if not np.isfinite(sn_grid_obs) or sn_grid_obs <= 0:
        return dict(n_valid=int(n), sn_grid=sn_grid_obs, raw_hit=False, note="no positive grid SN")
    # observed centre choice and exact metrics
    if speeds:
        centre_phase = 0.0; Tc = T1; which = "front"
    else:
        # compare exact at T1 and T2 at chosen width; use grid best essentially
        centre_phase = 0.0 if SN[iw_best, 0] >= SN[iw_best, j2] else delta
        Tc = T1 if centre_phase == 0.0 else T2
        which = "front" if centre_phase == 0.0 else "back"
    h = HG[iw_best]
    u = ((t - Tc) / P + 0.5) % 1.0 - 0.5
    inw = np.abs(u) <= h
    if inw.sum() < 3 or (n - inw.sum()) < 10:
        return dict(n_valid=int(n), sn_grid=sn_grid_obs, raw_hit=False, note="few in/out exact")
    Swi = w[inw].sum(); Swo = w[~inw].sum()
    fin = (w[inw] * f[inw]).sum() / Swi
    fout = (w[~inw] * f[~inw]).sum() / Swo
    D = 1.0 - fin / fout
    sig = np.sqrt(1.0 / Swi + 1.0 / Swo) / fout
    sn = D / sig if sig > 0 else -np.inf
    # laps
    k = np.round((t - Tc) / P).astype(int)
    cov = 0; dip = 0
    for kk in np.unique(k[inw]):
        m = (k == kk) & inw
        if m.sum() >= 1:
            cov += 1
            if np.median(f[m]) < 1 - 0.4 * D:
                dip += 1
    repeat = (cov >= 2 and dip >= 2 and dip >= 0.5 * cov)
    # null
    mx = SN.max(axis=0)  # time of max over widths for each centre grid point
    if speeds:
        null_all = mx
    else:
        null_all = np.maximum(mx, np.roll(mx, -j2))
    idx = rng.integers(0, NGRID, nrot)
    null = null_all[idx]
    n_ge = int(np.sum(null >= sn_grid_obs))
    p = (1.0 + n_ge) / (1.0 + nrot)
    sn95 = float(np.percentile(null, 95))
    raw_hit = bool(D >= 0.05 and sn >= 6 and repeat)
    lead = bool(raw_hit and p < 0.01)
    best = bool(raw_hit and p < 0.001)
    out = dict(n_valid=int(n), n_in=int(inw.sum()), n_out=int(n - inw.sum()),
               depth=float(D), sn=float(sn), sn_grid=float(sn_grid_obs),
               half_width_phase=float(h), width_days=float(2 * h * P),
               which=which, centre_phase=float(centre_phase),
               tc=float(Tc), n_laps_cov=int(cov), n_laps_dip=int(dip),
               repeat=bool(repeat), p_rot=float(p), sn95_null=sn95,
               mad=float(mad), nrot_int=int(nrot), raw_hit=raw_hit, lead=lead,
               best=best)
    return out


def load_sample():
    parts = sorted((ROOT / "sample_parts").glob("strip_*.csv"))
    ds = []
    for f in parts:
        try:
            ds.append(pd.read_csv(f))
        except Exception:
            pass
    f = TEAM / "more_giants_sample.csv"
    if f.exists():
        try:
            ds.append(pd.read_csv(f))
        except Exception:
            pass
    if not ds:
        return pd.DataFrame()
    d = pd.concat(ds, ignore_index=True)
    d = d.drop_duplicates(subset=["source_id", "solution_type", "period", "t_periastron",
                                 "arg_periastron", "eccentricity"])
    return d


def main():
    d = load_sample()
    print("sample rows", len(d), "unique", d.source_id.nunique(), flush=True)
    if d.empty:
        return
    # check controls in sample
    ctrl = d[d.source_id.astype("int64").isin(CTRL)]
    print("controls in sample:", ctrl.source_id.tolist(), flush=True)
    epoch_cache = {}
    rows = []
    nraw = 0
    t0 = time.time()
    for i, (_, r) in enumerate(d.iterrows()):
        sid = int(r.source_id)
        if sid not in epoch_cache:
            epoch_cache[sid] = load_epoch(sid)
            if len(epoch_cache) > 200:
                # drop old cache entries rarely
                keep = set(d.source_id.iloc[max(0, i - 100):i + 500].astype("int64"))
                epoch_cache = {k: v for k, v in epoch_cache.items() if k in keep}
        ep = epoch_cache[sid]
        if ep is None:
            rows.append(dict(source_id=sid, solution_type=r.get("solution_type"),
                             status="no_epoch", raw_hit=False, lead=False, best=False))
            continue
        t, f, er = ep
        try:
            res = score_star(r, t, f, er)
        except Exception as exc:
            res = dict(status="error " + repr(exc)[:100], raw_hit=False, lead=False, best=False)
        if res is None:
            res = dict(status="too_few_or_bad_orbit", raw_hit=False, lead=False, best=False)
        base = dict(
            source_id=sid, solution_type=r.get("solution_type"),
            period=float(r.period), eccentricity=float(r.eccentricity),
            arg_periastron=float(r.arg_periastron), t_periastron=float(r.t_periastron),
            inclination=float(r.inclination) if np.isfinite(r.inclination) else np.nan,
            absmag_g_gspphot=float(r.absmag_g_gspphot),
            phot_g_mean_mag=float(r.phot_g_mean_mag),
            distance_gspphot=float(r.distance_gspphot),
            ag_gspphot=float(r.ag_gspphot),
            mg_computed=float(r.phot_g_mean_mag - 5 * np.log10(max(r.distance_gspphot, 1) / 10)
                              - r.ag_gspphot) if np.isfinite(r.distance_gspphot) and np.isfinite(r.ag_gspphot) else np.nan,
            semi_amplitude_primary=float(r.semi_amplitude_primary) if np.isfinite(r.semi_amplitude_primary) else np.nan,
            mass_function=str(r.mass_function),
            has_speeds=bool(has_speeds(r)),
            ra=float(r.ra), dec=float(r.dec), teff=float(r.teff) if np.isfinite(r.teff) else np.nan,
            bp_rp=float(r.bp_rp) if np.isfinite(r.bp_rp) else np.nan,
            phot_variable_flag=str(r.get("phot_variable_flag")),
            phot_variable_best_class=str(r.get("phot_variable_best_class")),
        )
        base.update(res)
        if res.get("raw_hit"): nraw += 1
        rows.append(base)
        if (i + 1) % 100 == 0:
            print(i + 1, "raw", nraw, "elapsed", round(time.time() - t0, 1), flush=True)
    out = pd.DataFrame(rows)
    for col in ("raw_hit", "lead", "best"):
        if col in out:
            out[col] = out[col].fillna(False).astype(bool)
    out["rule_hash"] = HASH
    out.to_csv(OUT, index=False)
    print("saved", OUT, len(out), "raw_hit", int(out.raw_hit.sum()) if "raw_hit" in out else None,
          "leads", int(out.lead.sum()) if "lead" in out else None, flush=True)


if __name__ == "__main__":
    main()
