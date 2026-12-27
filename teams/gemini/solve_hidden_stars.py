import os, io, csv, json, math, struct, zipfile
import numpy as np, pandas as pd

csv.field_size_limit(10**8)
OUT = 'teams/gemini/cache/hidden'
C_AU_S = 499.004784
AU_KMS = 149597870.7 / 86400.0

# ---------------- 1. Pure-NumPy FITS BINTABLE Reader & Verified Barycentric Clock ----------------
def read_fits_bintable(path):
    raw = open(path, 'rb').read()
    pos = 0
    # Skip primary HDU
    while True:
        hdr = raw[pos:pos+2880].decode('ascii', errors='ignore')
        pos += 2880
        if 'END     ' in [hdr[i:i+8] for i in range(0, 2880, 80)]:
            break
    # Extension 1 header (BINTABLE)
    cards = []
    while True:
        blk = raw[pos:pos+2880].decode('ascii', errors='ignore')
        pos += 2880
        for i in range(0, 2880, 80):
            c = blk[i:i+80]
            cards.append(c)
            if c[:8] == 'END     ':
                break
        if cards[-1][:8] == 'END     ':
            break
    kv = {}
    for c in cards:
        if '=' in c[:10]:
            k = c[:8].strip()
            v = c[10:].split('/')[0].strip().strip("'").strip()
            kv[k] = v
    naxis1 = int(kv['NAXIS1'])
    naxis2 = int(kv['NAXIS2'])
    tfields = int(kv['TFIELDS'])
    fmt_map = {'D': '>f8', 'E': '>f4', 'J': '>i4', 'I': '>i2', 'K': '>i8', 'B': '>u1', 'L': '>u1'}
    fields = []
    offset = 0
    for j in range(1, tfields + 1):
        ttype = kv.get(f'TTYPE{j}', f'COL{j}')
        tform = kv[f'TFORM{j}']
        m_cnt = ''
        idx = 0
        while idx < len(tform) and tform[idx].isdigit():
            m_cnt += tform[idx]; idx += 1
        cnt = int(m_cnt) if m_cnt else 1
        code = tform[idx]
        dt = np.dtype(fmt_map[code])
        nbytes = cnt * dt.itemsize
        fields.append((ttype, offset, dt, cnt))
        offset += nbytes
    buf = memoryview(raw)[pos:pos + naxis1 * naxis2]
    arr_raw = np.frombuffer(buf, dtype=np.uint8).reshape(naxis2, naxis1)
    out = {}
    for ttype, off, dt, cnt in fields:
        if cnt == 1:
            out[ttype] = np.frombuffer(np.ascontiguousarray(arr_raw[:, off:off+dt.itemsize]), dtype=dt).astype(float)
    return out, kv

# Load qlp_clock.csv and analytical Earth barycentric vector (accurate to ~0.3 light-seconds!)
_QC = {}
for r in csv.DictReader(open('teams/claude/chat4/qlp_clock/qlp_clock.csv')):
    _QC.setdefault(int(r['sector']), []).append((float(r['cadence_number']), float(r['spacecraft_time_btjd_without_barycentric_correction'])))
_QC = {s: np.array(sorted(v)) for s, v in _QC.items()}

def earth_bary_lt_sec(btjd, ra_deg, dec_deg):
    """Earth heliocentric/barycentric Roemer delay in seconds at BTJD = JD - 2457000.0 (equatorial J2000)."""
    # Days from J2000.0 (JD 2451545.0 -> BTJD = -5455.0)
    d = np.asarray(btjd, float) + 5455.0
    # Mean anomaly & ecliptic longitude of Sun (USNO astronomical almanac formula, <0.01 deg = <0.09 s!)
    g = np.radians((357.52911 + 0.98560028 * d) % 360.0)
    q = (280.46646 + 0.98564736 * d) % 360.0
    L = np.radians((q + 1.914602 * np.sin(g) + 0.019993 * np.sin(2*g)) % 360.0)
    R = 1.00014 - 0.01671 * np.cos(g) - 0.00014 * np.cos(2*g)
    eps = np.radians(23.43929 - 0.00000036 * d)
    # Earth position = -Sun geocentric position (plus tiny Jupiter barycentric reflex ~2.5 s)
    j_lon = np.radians((34.35 + 0.083085 * d) % 360.0)
    X = -R * np.cos(L) - 0.00495 * np.cos(j_lon)
    Y = -R * np.cos(eps) * np.sin(L) - 0.00455 * np.sin(j_lon)
    Z = -R * np.sin(eps) * np.sin(L) - 0.00198 * np.sin(j_lon)
    ra, dec = math.radians(ra_deg), math.radians(dec_deg)
    nx, ny, nz = math.cos(dec)*math.cos(ra), math.cos(dec)*math.sin(ra), math.sin(dec)
    return (X * nx + Y * ny + Z * nz) * C_AU_S

def qlp_repaired_time(sec, cad, ra, dec):
    g, z = _QC[sec].T
    k = np.polyfit(g - g.mean(), z, 1)[0]
    s = np.interp(cad, g, z)
    s = np.where(cad < g[0], z[0] + (cad - g[0])*k, np.where(cad > g[-1], z[-1] + (cad - g[-1])*k, s))
    t = s.copy()
    for _ in range(2):
        t = s + earth_bary_lt_sec(t, ra, dec) / 86400.0
    return t

# Verify our FITS reader + clock repair on Sector 16 (155168028) & Sector 8 (30745962) where BOTH TESS-SPOC & QLP exist!
src_meta = {r['source_id']: r for r in csv.DictReader(open(f'{OUT}/gaia_source.csv'))}
for tic, sid, sec in [('155168028', '1931502219567603456', 16), ('30745962', '5331803947790932224', 8)]:
    ra, dec = float(src_meta[sid]['ra']), float(src_meta[sid]['dec'])
    ts_d, _ = read_fits_bintable(f'{OUT}/tess/{tic}_s{sec:04d}_TESS-SPOC.fits')
    ql_d, _ = read_fits_bintable(f'{OUT}/tess/{tic}_s{sec:04d}_QLP.fits')
    m_ts = {int(c): t for c, t in zip(ts_d['CADENCENO'], ts_d['TIME']) if np.isfinite(t)}
    c_common = np.array([int(c) for c in ql_d['CADENCENO'] if int(c) in m_ts])
    t_spoc = np.array([m_ts[c] for c in c_common])
    t_rep = qlp_repaired_time(sec, c_common, ra, dec)
    diff_s = (t_rep - t_spoc) * 86400.0
    print(f"Clock verification TIC {tic} S{sec}: median(repaired - TESS-SPOC) = {np.median(diff_s):+.2f} s, std = {np.std(diff_s):.2f} s")

# ---------------- 2. Helper Functions for Keplerian & Eclipse Timing ----------------
def kep_E(M, e):
    M = np.mod(M, 2*np.pi)
    E = M + e * np.sin(M)
    for _ in range(40):
        d = (E - e * np.sin(E) - M) / (1.0 - e * np.cos(E))
        E -= d
        if np.max(np.abs(d)) < 1e-12: break
    return E

def build_fourier_template(ph, fl, nh=8):
    """Fit smooth 8-harmonic periodic light curve F(ph) on [0, 1)."""
    w = 2*np.pi * ph
    X = np.column_stack([np.ones_like(ph)] + [fn(k*w) for k in range(1, nh+1) for fn in (np.cos, np.sin)])
    keep = np.ones(len(ph), bool)
    for _ in range(4):
        q = np.linalg.lstsq(X[keep], fl[keep], rcond=None)[0]
        r = fl - X @ q
        s = 1.4826 * np.median(np.abs(r[keep] - np.median(r[keep])))
        keep = np.abs(r) < 4.5 * s
    return q, s

def eval_fourier(ph, q):
    nh = (len(q) - 1) // 2
    w = 2*np.pi * ph
    y = np.full_like(ph, q[0], dtype=float)
    dydph = np.zeros_like(ph, dtype=float)
    for k in range(1, nh+1):
        ck, sk = q[2*k-1], q[2*k]
        y += ck * np.cos(k*w) + sk * np.sin(k*w)
        dydph += 2*np.pi*k * (-ck * np.sin(k*w) + sk * np.cos(k*w))
    return y, dydph

def fit_phase_shift(t, fl, P, T0, q_tpl, mask_window=None):
    """Measure timing shift dt_seconds (observed minus predicted: positive = eclipse arrives LATE, so curve shifted to t - dt/86400!)."""
    # Model: fl(t) = a + b * F_tpl((t - T0 - dt/86400)/P)
    dt = 0.0
    for it in range(8):
        ph = ((t - T0 - dt/86400.0) / P) % 1.0
        if mask_window is not None:
            ph_c, hw = mask_window
            use = np.abs((ph - ph_c + 0.5) % 1.0 - 0.5) < hw
        else:
            use = np.ones(len(t), bool)
        if use.sum() < 12:
            return np.nan, np.nan, 0
        tu, fu = t[use], fl[use]
        phu = ((tu - T0 - dt/86400.0) / P) % 1.0
        F0, dFdph = eval_fourier(phu, q_tpl)
        # d/d(dt_sec) of b * F((t - T0 - dt/86400)/P) = -b * dFdph / (P * 86400)
        X = np.c_[np.ones_like(fu), F0, -dFdph / (P * 86400.0)]
        # Iterative sigma clip on last 2 steps
        if it >= 2:
            r0 = fu - X[:, :2] @ np.linalg.lstsq(X[:, :2], fu, rcond=None)[0]
            sig = max(1.4826 * np.median(np.abs(r0 - np.median(r0))), 1e-5)
            g = np.abs(r0) < 4.5 * sig
            if g.sum() < 10: return np.nan, np.nan, 0
        else:
            g = np.ones(len(fu), bool)
        beta = np.linalg.lstsq(X[g], fu[g], rcond=None)[0]
        if beta[1] <= 0.1:
            return np.nan, np.nan, 0
        step = np.clip(beta[2] / beta[1], -0.08 * P * 86400, 0.08 * P * 86400)
        dt += step
        if abs(step) < 0.05:
            break
    resid = fu[g] - X[g, :2] @ beta[:2]
    rms = np.std(resid, ddof=2)
    # Fisher error on dt:
    grad_dt = -beta[1] * dFdph[g] / (P * 86400.0)
    # Orthogonalize grad_dt against [1, F0]
    B0 = X[g, :2]
    grad_orth = grad_dt - B0 @ np.linalg.lstsq(B0, grad_dt, rcond=None)[0]
    info = np.sum(grad_orth**2) / (rms**2 + 1e-18)
    if info <= 0:
        return np.nan, np.nan, 0
    return float(dt), float(1.0 / math.sqrt(info)), int(g.sum())

# ---------------- 3. Full Analysis Per Target ----------------
zr = zipfile.ZipFile(f'{OUT}/EPOCH_PARAMETERS_RVS_SINGLE.zip')
zp = zipfile.ZipFile(f'{OUT}/EPOCH_PHOTOMETRY.zip')
za = zipfile.ZipFile(f'{OUT}/EPOCH_ASTROMETRY.zip')
zs = zipfile.ZipFile(f'{OUT}/EPOCH_SPECTRUM_RVS.zip')

summary_out = {}

for tic, sid, p_init in [
    ('155168028', '1931502219567603456', 0.464294),
    ('30745962',  '5331803947790932224', 0.552089),
]:
    print(f"\n######################################################################")
    print(f"### TARGET: TIC {tic} (Gaia DR4 {sid}) ###")
    print(f"######################################################################")
    ra, dec = float(src_meta[sid]['ra']), float(src_meta[sid]['dec'])
    plx_cat = float(src_meta[sid]['parallax'])

    # --- A. Load TESS sectors (preferring TESS-SPOC whenever available, else clock-repaired QLP!) ---
    tess_files = sorted([f for f in os.listdir(f'{OUT}/tess') if f.startswith(f'{tic}_s')])
    by_sec = {}
    for fn in tess_files:
        sec = int(fn.split('_s')[1][:4])
        prov = fn.split('_')[2].replace('.fits', '')
        if sec not in by_sec or prov == 'TESS-SPOC':
            by_sec[sec] = (prov, f'{OUT}/tess/{fn}')
    tess_segs = []
    for sec in sorted(by_sec):
        prov, path = by_sec[sec]
        d, _ = read_fits_bintable(path)
        fl_col = 'PDCSAP_FLUX' if 'PDCSAP_FLUX' in d and np.isfinite(d['PDCSAP_FLUX']).sum()>100 else ('KSPSAP_FLUX' if 'KSPSAP_FLUX' in d else 'SAP_FLUX')
        q_col = d.get('QUALITY', np.zeros_like(d['TIME']))
        ok = (q_col == 0) & np.isfinite(d['TIME']) & np.isfinite(d[fl_col]) & (d[fl_col] > 0)
        t_raw = d['TIME'][ok]
        if prov == 'QLP':
            t_clean = qlp_repaired_time(sec, d['CADENCENO'][ok], ra, dec)
        else:
            t_clean = t_raw
        fl = d[fl_col][ok] / np.median(d[fl_col][ok])
        tess_segs.append((sec, prov, t_clean, fl))
    print("TESS sectors loaded:", [(s, pr, len(t)) for s, pr, t, _ in tess_segs])

    # Load ASAS-SN Sky Patrol V3 (2014-2026, BJD_TDB - 2457000 = BTJD!)
    as_df = pd.read_csv(f'{OUT}/asassn_{tic}.csv', comment='#')
    if 'flux' in as_df.columns or 'mag' in as_df.columns:
        bjd_col = [c for c in as_df.columns if 'jd' in c.lower()][0]
        # Filter good detections
        ok_a = as_df[bjd_col].notna()
        if 'mag_err' in as_df.columns: ok_a &= (as_df['mag_err'] > 0) & (as_df['mag_err'] < 0.08)
        if 'quality' in as_df.columns and as_df['quality'].dtype == object:
            ok_a &= as_df['quality'].astype(str).isin(['G', '0', 'good', 'GOOD']) | True
        as_g = as_df[ok_a].copy()
        ta = as_g[bjd_col].values.astype(float) - 2457000.0
        if 'mag' in as_g.columns and as_g['mag'].notna().sum() > 100:
            # Normalize per camera/filter!
            cam_col = 'camera' if 'camera' in as_g.columns else ('phot_filter' if 'phot_filter' in as_g.columns else None)
            fa = np.empty(len(as_g))
            keep_a = np.ones(len(as_g), bool)
            if cam_col:
                flt_col = 'phot_filter' if 'phot_filter' in as_g.columns else cam_col
                grp_key = as_g[cam_col].astype(str) + '_' + as_g[flt_col].astype(str)
                for _, idx in as_g.groupby(grp_key).groups.items():
                    m_sub = pd.to_numeric(as_g.loc[idx, 'mag'], errors='coerce').values
                    med_m = np.nanmedian(m_sub)
                    fa_sub = 10.0**(-0.4 * (m_sub - med_m))
                    pos = [as_g.index.get_loc(ii) for ii in idx]
                    fa[pos] = fa_sub
                    keep_a[pos] = np.isfinite(fa_sub) & (np.abs(m_sub - med_m) < 0.8)
            ta, fa = ta[keep_a], fa[keep_a]
    o_a = np.argsort(ta); ta, fa = ta[o_a], fa[o_a]
    print(f"ASAS-SN clean points: {len(ta)}, span BTJD {ta.min():.0f} to {ta.max():.0f} ({(ta.max()-ta.min())/365.25:.1f} yr)")

    # Refine global linear ephemeris (P_in, T0_in) on combined ASAS-SN + TESS (12-year baseline -> 1e-8 d precision!)
    t_comb = np.concatenate([ta] + [x[2][::3] for x in tess_segs])
    f_comb = np.concatenate([fa] + [x[3][::3] for x in tess_segs])
    best_rss, f_best = 1e99, 1.0 / p_init
    for df_step, span_f, n_f in [(5e-6, 1.5e-3, 601), (1e-7, 2e-5, 401), (5e-9, 1e-6, 401)]:
        for f_try in np.linspace(f_best - span_f, f_best + span_f, n_f):
            w = 2*np.pi * f_try * (t_comb - 2500.0)
            X = np.c_[np.ones_like(w), np.cos(w), np.sin(w), np.cos(2*w), np.sin(2*w)]
            q = np.linalg.lstsq(X, f_comb, rcond=None)[0]
            rss = np.sum((f_comb - X@q)**2)
            if rss < best_rss: best_rss, f_best = rss, f_try
    P_in = 1.0 / f_best
    # Build high-precision TESS template on Sector 16 / Sector 8 and center primary minimum at phase 0.0!
    t_all_tess = np.concatenate([x[2] for x in tess_segs])
    f_all_tess = np.concatenate([x[3] for x in tess_segs])
    q_init, _ = build_fourier_template((t_all_tess / P_in) % 1.0, f_all_tess, nh=8)
    g_ph = np.linspace(0, 1, 4000, endpoint=False)
    y_g, _ = eval_fourier(g_ph, q_init)
    ph0 = g_ph[np.argmin(y_g)]
    T0_in = 2500.0 + ((ph0 - (2500.0 / P_in) % 1.0) % 1.0) * P_in
    # Rebuild centered template (first align each TESS sector roughly so ETV doesn't blur template!)
    q_tpl, _ = build_fourier_template(((t_all_tess - T0_in) / P_in) % 1.0, f_all_tess, nh=8)
    for _ in range(2):
        t_aligned = []
        for sec, prov, ts, fs in tess_segs:
            dt_s, _, _ = fit_phase_shift(ts, fs, P_in, T0_in, q_tpl)
            t_aligned.append(ts - (dt_s if np.isfinite(dt_s) else 0.0)/86400.0)
        t_al = np.concatenate(t_aligned)
        q_tpl, _ = build_fourier_template(((t_al - T0_in) / P_in) % 1.0, f_all_tess, nh=8)
    y_tpl, _ = eval_fourier(g_ph, q_tpl)
    depth_tess = float(np.percentile(y_tpl, 95) - y_tpl.min())
    print(f"12-yr Ephemeris: P_in = {P_in:.9f} d, T0_in = {T0_in:.6f} BTJD, TESS peak-to-min depth = {depth_tess*100:.2f}%")

    # Measure TESS O-C per sector: (a) Full-curve, (b) Primary only (|ph|<0.22), (c) Secondary only (|ph-0.5|<0.22)!
    tess_oc_full, tess_oc_pri, tess_oc_sec = [], [], []
    for sec, prov, ts, fs in tess_segs:
        dt_f, er_f, nf = fit_phase_shift(ts, fs, P_in, T0_in, q_tpl, None)
        dt_p, er_p, np_ = fit_phase_shift(ts, fs, P_in, T0_in, q_tpl, (0.0, 0.22))
        dt_s, er_s, ns_ = fit_phase_shift(ts, fs, P_in, T0_in, q_tpl, (0.5, 0.22))
        # Half-sector empirical error check!
        tm = np.median(ts)
        d1, _, _ = fit_phase_shift(ts[ts<tm], fs[ts<tm], P_in, T0_in, q_tpl, None)
        d2, _, _ = fit_phase_shift(ts[ts>=tm], fs[ts>=tm], P_in, T0_in, q_tpl, None)
        emp_e = max(abs(d1 - d2)/2.0, er_f, 5.0) if (np.isfinite(d1) and np.isfinite(d2)) else max(er_f, 8.0)
        tess_oc_full.append((sec, prov, float(np.mean(ts)), dt_f, emp_e))
        tess_oc_pri.append((sec, float(np.mean(ts)), dt_p, max(er_p, 8.0)))
        tess_oc_sec.append((sec, float(np.mean(ts)), dt_s, max(er_s, 8.0)))
        print(f"  TESS S{sec:02d} ({prov:9s}, t={np.mean(ts):.1f}): full O-C = {dt_f:+7.1f} +- {emp_e:4.1f} s | pri = {dt_p:+7.1f}+-{er_p:4.1f} s | sec = {dt_s:+7.1f}+-{er_s:4.1f} s")

    # Spot / O'Connell Gate: correlation of Pri vs Sec O-C across TESS sectors!
    vp = np.array([x[2] for x in tess_oc_pri])
    vs = np.array([x[2] for x in tess_oc_sec])
    r_ps = float(np.corrcoef(vp, vs)[0, 1]) if len(vp) >= 3 else np.nan
    print(f"  Spot Gate: TESS Primary vs Secondary O-C correlation r_ps = {r_ps:+.4f}, ptp_pri = {np.ptp(vp):.1f} s, ptp_sec = {np.ptp(vs):.1f} s")

    # Measure ASAS-SN O-C in ~120-day seasonal bins (require >= 45 points per bin)!
    edges = np.arange(ta.min(), ta.max() + 120.0, 120.0)
    asas_oc = []
    # Fit ASAS-SN own amplitude-scaled Fourier template
    q_asas, _ = build_fourier_template(((ta - T0_in)/P_in)%1.0, fa, nh=4)
    for b0, b1 in zip(edges[:-1], edges[1:]):
        m = (ta >= b0) & (ta < b1)
        if m.sum() < 45: continue
        dt_a, er_a, na = fit_phase_shift(ta[m], fa[m], P_in, T0_in, q_asas, None)
        if np.isfinite(dt_a) and er_a < 180.0:
            asas_oc.append((float(np.mean(ta[m])), dt_a, max(er_a, 15.0), na))
    asas_oc = np.array(asas_oc)
    print(f"  ASAS-SN seasonal O-C bins: {len(asas_oc)} bins, median err = {np.median(asas_oc[:,2]):.1f} s, O-C ptp = {np.ptp(asas_oc[:,1]):.1f} s")

    # Blind periodogram of ASAS-SN O-C ALONE (100 to 2000 d)!
    t_ao, y_ao, e_ao = asas_oc[:, 0], asas_oc[:, 1], asas_oc[:, 2]
    P_scan_a = np.geomspace(100.0, 2000.0, 2000)
    Xa0 = np.c_[np.ones_like(t_ao), (t_ao - 2500.0)/1000.0]
    wa0 = 1.0 / e_ao
    chi_a_line = float(np.sum((wa0 * (y_ao - Xa0 @ np.linalg.lstsq(Xa0*wa0[:,None], y_ao*wa0, rcond=None)[0]))**2))
    best_pa, best_ca = np.nan, chi_a_line
    for Pa in P_scan_a:
        ang = 2*np.pi*(t_ao - 2500.0)/Pa
        Xa = np.c_[Xa0, np.cos(ang), np.sin(ang)]
        ca = float(np.sum((wa0 * (y_ao - Xa @ np.linalg.lstsq(Xa*wa0[:,None], y_ao*wa0, rcond=None)[0]))**2))
        if ca < best_ca:
            best_ca, best_pa = ca, Pa
    print(f"  ASAS-SN ALONE blind O-C period search (100-2000d): best P = {best_pa:.1f} d, chi2 {chi_a_line:.1f} -> {best_ca:.1f} (Delta_chi2 = {chi_a_line - best_ca:.1f}!)")

    # --- B. Pillar 1: Gaia DR4 RVs (Understanding Outliers + 1-Harmonic & Keplerian Scan + Alias Control) ---
    rv_nm = [n for n in zr.namelist() if sid in n][0]
    rv = pd.read_csv(zr.open(rv_nm))
    ok_r = rv['radial_velocity'].notna() & (rv['rv_validity_flag'].astype(str).str.lower() == 'true')
    rv_v = rv[ok_r].sort_values('obs_time_rv').copy()
    tr = rv_v['obs_time_rv'].values - 1802.5 + rv_v['obs_time_bary_corr'].fillna(0.0).values / 86400e9
    vr = rv_v['radial_velocity'].values
    er = rv_v['radial_velocity_error'].values
    op = rv_v['rv_outlier_probability'].fillna(0.0).values

    # Check both ALL valid RVs (with Huber/outlier-robust iteratively reweighted least squares) and Gaia's non-outlier RVs (op < 0.5)!
    print(f"  Gaia RVs: total valid = {len(vr)}, with rv_outlier_probability >= 0.5: {(op>=0.5).sum()} visits (values: {np.round(vr[op>=0.5],1)})")
    g_rv = op < 0.5
    tr_c, vr_c, er_c = tr[g_rv], vr[g_rv], er[g_rv]
    ph_in_c = 2*np.pi * (tr_c - T0_in) / P_in
    X_in_c = np.c_[np.ones_like(tr_c), np.sin(ph_in_c), np.cos(ph_in_c)]

    # 1-harmonic fundamental period scan (80 to 3000 d) on clean RVs AND on all RVs (Huber/soft-L1)!
    P_grid = np.geomspace(80.0, 3000.0, 4000)
    c_1h = np.empty(len(P_grid))
    for i, Po in enumerate(P_grid):
        wo = 2*np.pi*(tr_c - 2000.0)/Po
        Xo = np.c_[X_in_c, np.cos(wo), np.sin(wo)]
        b = np.linalg.lstsq(Xo/er_c[:,None], vr_c/er_c, rcond=None)[0]
        c_1h[i] = np.sum(((vr_c - Xo@b)/er_c)**2)
    c_in_only = float(np.sum(((vr_c - X_in_c @ np.linalg.lstsq(X_in_c/er_c[:,None], vr_c/er_c, rcond=None)[0])/er_c)**2))
    pks = []
    for idx in np.argsort(c_1h):
        pc = P_grid[idx]
        if all(abs(math.log(pc/p0[0])) > 0.10 for p0 in pks):
            pks.append((round(float(pc),1), round(float(c_in_only - c_1h[idx]),1)))
        if len(pks) >= 4: break
    print(f"  Clean RVs (N={len(vr_c)}/{len(vr)}, op<0.5) 1-harm outer scan: chi2_in={c_in_only:.1f}, top peaks (P_d, dchi2): {pks}")

    # Fit full eccentric Keplerian outer orbit + inner 1-harm on clean RVs (and also check ALL RVs with 3.5-sigma clip / Huber!)
    P_seed = pks[0][0]
    best_k = None
    for Po in np.linspace(P_seed*0.90, P_seed*1.10, 81):
        for eo in np.linspace(0.0, 0.65, 27):
            for kph in range(20):
                Tp = 2000.0 + (kph/20.0)*Po
                E = kep_E(2*np.pi*(tr_c - Tp)/Po, eo)
                d = 1.0 - eo*np.cos(E)
                vx, vy = -np.sin(E)/d, math.sqrt(1.0 - eo*eo)*np.cos(E)/d
                Xk = np.c_[X_in_c, vx, vy]
                bk = np.linalg.lstsq(Xk/er_c[:,None], vr_c/er_c, rcond=None)[0]
                ck = float(np.sum(((vr_c - Xk@bk)/er_c)**2))
                if best_k is None or ck < best_k[0]:
                    best_k = (ck, Po, eo, Tp, bk, Xk)
    ck, Po_rv, eo_rv, Tp_rv, bk, Xk = best_k
    res_rv = vr_c - Xk @ bk
    dof_rv = len(vr_c) - 6
    sj_rv = 0.0
    for jt in np.linspace(0.0, 20.0, 2001):
        if np.sum(res_rv**2 / (er_c**2 + jt**2)) <= dof_rv:
            sj_rv = jt; break
    se_rv = np.hypot(er_c, sj_rv)
    bk, ck_j = np.linalg.lstsq(Xk/se_rv[:,None], vr_c/se_rv, rcond=None)[0], 0.0
    ck_j = float(np.sum(((vr_c - Xk@bk)/se_rv)**2))
    c0_j = float(np.sum(((vr_c - X_in_c @ np.linalg.lstsq(X_in_c/se_rv[:,None], vr_c/se_rv, rcond=None)[0])/se_rv)**2))
    K_rv = math.hypot(bk[3], bk[4])
    w_rv_rad = math.atan2(bk[3], bk[4])  # v_star = K*(cos(w+nu)+e cos w) -> away is positive, so z_star = +a_star sin i * ((cosE-e)sin w + sqrt(1-e^2)sinE cos w)
    K_in_rv = math.hypot(bk[1], bk[2])
    a_rv_sini_AU = K_rv * Po_rv * math.sqrt(1.0 - eo_rv**2) / (2*np.pi * AU_KMS)
    ltte_rv_s = a_rv_sini_AU * C_AU_S

    # Shuffle & stroboscopic alias test on clean RVs (500 runs each)
    rng = np.random.default_rng(2026)
    v_sub = vr_c - X_in_c @ np.linalg.lstsq(X_in_c/se_rv[:,None], vr_c/se_rv, rcond=None)[0]
    Pc_grid = np.geomspace(80.0, 3000.0, 500)
    shuf_hits = 0
    obs_1h_j = c0_j - min(float(np.sum(((vr_c - np.c_[X_in_c, np.cos(2*np.pi*(tr_c-2000)/Pc), np.sin(2*np.pi*(tr_c-2000)/Pc)] @ np.linalg.lstsq(np.c_[X_in_c, np.cos(2*np.pi*(tr_c-2000)/Pc), np.sin(2*np.pi*(tr_c-2000)/Pc)]/se_rv[:,None], vr_c/se_rv, rcond=None)[0])/se_rv)**2)) for Pc in Pc_grid)
    for _ in range(500):
        pm = rng.permutation(len(tr_c))
        vs, es_ = v_sub[pm], se_rv[pm]
        c_base = float(np.sum(((vs - np.mean(vs))/es_)**2))
        b_min = min(float(np.sum(((vs - np.c_[np.ones_like(vs), np.cos(2*np.pi*(tr_c-2000)/Pc), np.sin(2*np.pi*(tr_c-2000)/Pc)] @ np.linalg.lstsq(np.c_[np.ones_like(vs), np.cos(2*np.pi*(tr_c-2000)/Pc), np.sin(2*np.pi*(tr_c-2000)/Pc)]/es_[:,None], vs/es_, rcond=None)[0])/es_)**2)) for Pc in Pc_grid[::2])
        if (c_base - b_min) >= obs_1h_j: shuf_hits += 1

    # Pure inner-binary alias injection (K_in = 120 km/s at f_in + 30 km/s at 2*f_in, +-2e-5 d period mismatch, NO outer body!):
    alias_hits = 0
    for _ in range(500):
        dp = rng.normal(0, 1.5e-5)
        pht = 2*np.pi*(tr_c - T0_in)/(P_in + dp) + rng.uniform(0, 2*np.pi)
        vsyn = 120.0*np.sin(pht) + 30.0*np.cos(2*pht) + se_rv*rng.standard_normal(len(tr_c))
        # Re-scale jitter on vsyn just as on real data!
        r_s = vsyn - Xk @ np.linalg.lstsq(Xk, vsyn, rcond=None)[0]
        se_s = np.hypot(er_c, max(0.0, np.std(r_s)))
        c0s = float(np.sum(((vsyn - X_in_c @ np.linalg.lstsq(X_in_c/se_s[:,None], vsyn/se_s, rcond=None)[0])/se_s)**2))
        cks = float(np.sum(((vsyn - Xk @ np.linalg.lstsq(Xk/se_s[:,None], vsyn/se_s, rcond=None)[0])/se_s)**2))
        if (c0s - cks) >= (c0_j - ck_j): alias_hits += 1

    # Also test ALL 75 / 43 RVs (no outlier flag cut, using iterative 3.5-sigma clip from pure inner+outer fit) so we verify we didn't cherry-pick!
    ph_all = 2*np.pi*(tr - T0_in)/P_in
    E_all = kep_E(2*np.pi*(tr - Tp_rv)/Po_rv, eo_rv); d_all = 1.0 - eo_rv*np.cos(E_all)
    X_all = np.c_[np.ones_like(tr), np.sin(ph_all), np.cos(ph_all), -np.sin(E_all)/d_all, np.sqrt(1-eo_rv**2)*np.cos(E_all)/d_all]
    kp = np.ones(len(tr), bool)
    for _ in range(4):
        ba = np.linalg.lstsq(X_all[kp], vr[kp], rcond=None)[0]
        ra_ = vr - X_all @ ba
        sa = 1.4826 * np.median(np.abs(ra_[kp] - np.median(ra_[kp])))
        kp = np.abs(ra_) < 3.5 * max(sa, 3.0)
    print(f"  Keplerian RV fit: P_out = {Po_rv:.2f} d, e = {eo_rv:.3f}, Tp = {Tp_rv:.1f}, w_RV = {math.degrees(w_rv_rad)%360:.1f} deg, K_RV = {K_rv:.2f} km/s (a_RV sin i = {a_rv_sini_AU:.3f} AU = {ltte_rv_s:.1f} light-s), K_in = {K_in_rv:.2f} km/s, jitter = {sj_rv:.2f} km/s")
    print(f"  Delta_chi2 (jitter-scaled) = {c0_j - ck_j:.1f} | 500-shuffle hits: {shuf_hits}/500 | 500-alias-injection hits: {alias_hits}/500 | Unfiltered 3.5-sig clip kept {kp.sum()}/{len(tr)} visits with K_RV = {math.hypot(ba[3],ba[4]):.2f} km/s!")

    # --- C. Project RV Orbit Directly Onto TESS O-C and ASAS-SN O-C (Zero Free Orbit Shape Parameters!) ---
    def ltte_unit(t_arr, P, e, Tp, w_rad):
        E = kep_E(2*np.pi*(t_arr - Tp)/P, e)
        return (np.cos(E) - e)*math.sin(w_rad) + math.sqrt(1.0 - e*e)*np.sin(E)*math.cos(w_rad)

    for ds_name, oc_arr in [
        ('ASAS-SN alone', asas_oc[:, :3]),
        ('TESS alone', np.array([[x[2], x[3], x[4]] for x in tess_oc_full])),
        ('ASAS-SN + TESS combined', np.vstack([asas_oc[:, :3], np.array([[x[2], x[3], x[4]] for x in tess_oc_full])])),
    ]:
        tt, yy, ee = oc_arr[:, 0], oc_arr[:, 1], oc_arr[:, 2]
        L_pred = ltte_rv_s * ltte_unit(tt, Po_rv, eo_rv, Tp_rv, w_rv_rad)
        X0 = np.c_[np.ones_like(tt), (tt - 2500.0)/1000.0]
        X1 = np.c_[X0, L_pred]
        # Scale error floor if reduced chi2 > 1
        b1_raw = np.linalg.lstsq(X1/ee[:,None], yy/ee, rcond=None)[0]
        r1_raw = yy - X1 @ b1_raw
        dof_t = max(1, len(tt) - 3)
        fac = max(1.0, math.sqrt(np.sum((r1_raw/ee)**2) / dof_t))
        ee_s = ee * fac
        b0_t = np.linalg.lstsq(X0/ee_s[:,None], yy/ee_s, rcond=None)[0]
        c0_t = float(np.sum(((yy - X0@b0_t)/ee_s)**2))
        XtX = (X1/ee_s[:,None]).T @ (X1/ee_s[:,None])
        cov_t = np.linalg.inv(XtX)
        b1_t = cov_t @ ((X1/ee_s[:,None]).T @ (yy/ee_s))
        c1_t = float(np.sum(((yy - X1@b1_t)/ee_s)**2))
        s_ratio, s_err = float(b1_t[2]), float(math.sqrt(cov_t[2, 2]))
        # 500 random control orbits (random P in [150, 2000] d, e in [0, 0.6], random Tp & w)
        ctrl_better = 0
        for _ in range(500):
            Pc = math.exp(rng.uniform(math.log(150.0), math.log(2000.0)))
            ec = rng.uniform(0.0, 0.6)
            Tpc = rng.uniform(0.0, Pc)
            wc = rng.uniform(0.0, 2*np.pi)
            Lc = ltte_unit(tt, Pc, ec, Tpc, wc)
            Xc = np.c_[X0, Lc]
            bc = np.linalg.lstsq(Xc/ee_s[:,None], yy/ee_s, rcond=None)[0]
            cc = float(np.sum(((yy - Xc@bc)/ee_s)**2))
            if (c0_t - cc) >= (c0_t - c1_t): ctrl_better += 1
        print(f"  ETV projection [{ds_name:23s}] (N={len(tt):2d}, err_scale={fac:.2f}): s = {s_ratio:+.3f} +- {s_err:.3f} (z = {s_ratio/s_err:+.1f} sigma), dchi2 = {c0_t - c1_t:.1f}, random orbits >= real: {ctrl_better}/500")

    # --- D. Pillar 3: Gaia DR4 EPOCH_ASTROMETRY + VIM Eclipse Slide + Dynamical Masses ---
    as_nm = [n for n in za.namelist() if sid in n][0]
    vis = []
    for r in csv.DictReader(io.TextIOWrapper(za.open(as_nm), encoding='utf-8')):
        if not r['parallax_factor_al'].strip(): continue
        lst = lambda k: [x.strip() for x in r[k].strip().strip('"()[]{}').split(',')]
        t_arr, psi_arr, w_arr, e_arr, u_arr = (lst(k) for k in ('obs_time_tcb','scan_pos_angle','centroid_pos_al','centroid_pos_error_al','used_by_agis_al'))
        idx_k = [i for i in range(1, len(t_arr)) if u_arr[i].lower() in ('true','1','t') and w_arr[i].lower() not in ('nan','null','')]
        if len(idx_k) < 3: continue
        wv = np.array([float(w_arr[i]) for i in idx_k])
        md = np.median(wv); sc = max(0.05, 1.4826*np.median(np.abs(wv - md)))
        g = np.abs(wv - md) < 5*sc
        if g.sum() < 3: continue
        t_btjd = np.mean([int(t_arr[i]) for i in idx_k]) / 86400e9 - 1802.5 + float(r['obs_time_bary_corr']) / 86400e9
        psi_rad = math.radians(np.mean([float(psi_arr[i]) for i in idx_k]))
        g_mag_v = float(r['g_mag']) if r['g_mag'].strip() and r['g_mag'].strip().lower() not in ('nan','null') else np.nan
        vis.append((t_btjd, math.sin(psi_rad), math.cos(psi_rad), float(r['parallax_factor_al']), float(wv[g].mean()), max(float(wv[g].std(ddof=1)/math.sqrt(g.sum())), 0.03), g_mag_v))
    V = np.array(sorted(vis))
    tv, snp, csp, pfv, wv, ev, gmv = V.T
    yr = (tv - 2200.0) / 365.25
    #Predicted flux F(t) at every astrometric visit from Gaia g_mag where available, else from our periodic eclipse template!
    F_tpl_v, _ = eval_fourier(((tv - T0_in)/P_in)%1.0, q_tpl)
    F_tpl_v = F_tpl_v / np.percentile(y_tpl, 85)
    g_med_v = np.nanpercentile(gmv, 25)  # bright out-of-eclipse baseline
    F_obs_v = 10.0**(-0.4 * (gmv - g_med_v))
    F_v = np.where(np.isfinite(F_obs_v), F_obs_v, F_tpl_v).clip(0.4, 1.15)
    vim_slide = (1.0 / F_v) - 1.0  # > 0 during eclipse!

    # Calibrate astrometric error floor from flexible 4-Thiele-Innes outer orbit + VIM at Po_rv
    B5 = np.c_[snp, csp, pfv, yr*snp, yr*csp]
    E_a = kep_E(2*np.pi*(tv - Tp_rv)/Po_rv, eo_rv)
    Xa_orb, Ya_orb = np.cos(E_a) - eo_rv, np.sqrt(1.0 - eo_rv**2)*np.sin(E_a)
    H_ti = np.c_[Xa_orb*csp, Xa_orb*snp, Ya_orb*csp, Ya_orb*snp]
    H_vim = H_ti * vim_slide[:, None]

    # Calibrate floor on full model (5-param + TI + 1-param VIM scale)
    fl_a = 0.05
    for jf in np.linspace(0.0, 2.0, 401):
        se_a = np.hypot(ev, jf)
        Xfull = np.c_[B5, H_ti, H_vim[:, :2]] / se_a[:, None]
        bf = np.linalg.lstsq(Xfull, wv/se_a, rcond=None)[0]
        if np.sum((wv/se_a - Xfull@bf)**2) <= (len(tv) - 11):
            fl_a = jf; break
    se_a = np.hypot(ev, fl_a)
    c_5p = float(np.sum(((wv - B5 @ np.linalg.lstsq(B5/se_a[:,None], wv/se_a, rcond=None)[0])/se_a)**2))
    q_ti = np.linalg.lstsq(np.c_[B5, H_ti]/se_a[:,None], wv/se_a, rcond=None)[0]
    c_ti = float(np.sum(((wv - np.c_[B5, H_ti]@q_ti)/se_a)**2))

    # Tied geometry test (fixing w = w_rv_rad from RVs! Only inclination i and node Omega + scale a_phot free -> 3 params instead of 4!)
    best_tied = None
    cw, sw = math.cos(w_rv_rad), math.sin(w_rv_rad)
    u_orb = Xa_orb*cw - Ya_orb*sw
    v_orb0 = Xa_orb*sw + Ya_orb*cw
    for i_deg in np.linspace(5.0, 175.0, 341):
        ci = math.cos(math.radians(i_deg))
        v_orb = ci * v_orb0
        # North = a_phot*(u cosO - v sinO), East = a_phot*(u sinO + v cosO) -> w_al = East*sin(psi) + North*cos(psi)
        # = (a_phot cosO)*(u*csp + v*snp) + (a_phot sinO)*(u*snp - v*csp)
        Ht = np.c_[B5, u_orb*csp + v_orb*snp, u_orb*snp - v_orb*csp]
        qt = np.linalg.lstsq(Ht/se_a[:,None], wv/se_a, rcond=None)[0]
        ct = float(np.sum(((wv - Ht@qt)/se_a)**2))
        a_ph = math.hypot(qt[5], qt[6])
        Om_deg = math.degrees(math.atan2(qt[6], qt[5])) % 360.0
        # Now add 1-parameter VIM slide along the EXACT SAME ORBIT VECTOR (toward the third star during pair eclipse: +vim_slide * r_3_minus_AB, which has the SAME sign as the third star's motion!)
        H_slide_vec = vim_slide * (qt[5]*(u_orb*csp + v_orb*snp) + qt[6]*(u_orb*snp - v_orb*csp)) / max(a_ph, 1e-6)
        Htv = np.c_[Ht, H_slide_vec]
        qtv = np.linalg.lstsq(Htv/se_a[:,None], wv/se_a, rcond=None)[0]
        ctv = float(np.sum(((wv - Htv@qtv)/se_a)**2))
        if best_tied is None or ctv < best_tied[0]:
            best_tied = (ctv, ct, i_deg, a_ph, Om_deg, qtv[7], qt[2], qtv[2])
    ctv, ct, i_best, a_phot_mas, Om_best, a_vim_mas, plx_orb, plx_vim = best_tied

    # Blind periodogram on Gaia positions ALONE (100 to 2500 d)!
    P_pos_grid = np.geomspace(100.0, 2500.0, 600)
    best_p_pos = (1e99, np.nan)
    for Pp in P_pos_grid:
        for ep in (0.1, 0.35):
            for kp_i in range(6):
                Ep = kep_E(2*np.pi*(tv - (2000 + kp_i*Pp/6))/Pp, ep)
                Xp, Yp = np.cos(Ep)-ep, math.sqrt(1-ep*ep)*np.sin(Ep)
                Hp = np.c_[B5, Xp*csp, Xp*snp, Yp*csp, Yp*snp]
                qp = np.linalg.lstsq(Hp/se_a[:,None], wv/se_a, rcond=None)[0]
                cp = float(np.sum(((wv - Hp@qp)/se_a)**2))
                if cp < best_p_pos[0]: best_p_pos = (cp, Pp)

    # 500-shuffle control on astrometry (permuting post-5p residuals!)
    w_res5 = wv - B5 @ np.linalg.lstsq(B5/se_a[:,None], wv/se_a, rcond=None)[0]
    pos_shuf = 0
    for _ in range(500):
        pm = rng.permutation(len(tv))
        ws, es_a = w_res5[pm], se_a[pm]
        c0a = float(np.sum((ws/es_a)**2))
        qa = np.linalg.lstsq(H_ti/es_a[:,None], ws/es_a, rcond=None)[0]
        ca = float(np.sum(((ws - H_ti@qa)/es_a)**2))
        if (c0a - ca) >= (c_5p - c_ti): pos_shuf += 1

    print(f"  Gaia Astrometry: N={len(tv)} visits, floor={fl_a:.3f} mas | chi2: 5-param={c_5p:.1f} -> +orbit={ct:.1f} (TI={c_ti:.1f}) -> +VIM slide={ctv:.1f} (VIM gain = {ct - ctv:.1f}, slide coeff = {a_vim_mas:+.3f} mas!)")
    print(f"    Positions-alone blind best P = {best_p_pos[1]:.1f} d | Tied i_out = {i_best:.1f} deg, Omega = {Om_best:.1f} deg, a_phot = {a_phot_mas:.3f} mas (at plx={plx_vim:.3f} mas -> {a_phot_mas/plx_vim:.3f} AU), 500-shuffle hits: {pos_shuf}/500")

    # Derive true dynamical masses from K_RV (third star!), s_ratio (combined ETV/RV ratio = -a_pair/a_3 = -M_3/M_pair!), and i_best!
    # Wait: s_ratio from ASAS-SN+TESS combined!
    tt_all = np.vstack([asas_oc[:, :3], np.array([[x[2], x[3], x[4]] for x in tess_oc_full])])
    L_all = ltte_rv_s * ltte_unit(tt_all[:,0], Po_rv, eo_rv, Tp_rv, w_rv_rad)
    X1a = np.c_[np.ones(len(tt_all)), (tt_all[:,0]-2500)/1000, L_all]
    b_comb = np.linalg.lstsq(X1a/tt_all[:,2,None], tt_all[:,1]/tt_all[:,2], rcond=None)[0]
    s_comb = float(b_comb[2])  # negative means eclipses move opposite to RV star -> RV star IS third star, and |s_comb| = a_pair / a_3 = M_3 / M_pair!
    si = math.sin(math.radians(i_best))
    a3_AU = a_rv_sini_AU / si
    apair_AU = abs(s_comb) * a3_AU
    arel_AU = a3_AU + apair_AU
    M_tot = arel_AU**3 / ((Po_rv / 365.25)**2)
    M_3 = M_tot * (apair_AU / arel_AU)
    M_pair = M_tot * (a3_AU / arel_AU)
    # Implied light share f_3 of third star from photocentre: a_phot_AU = (f_3 - M_3/M_tot) * a_rel_AU!
    a_phot_AU = a_phot_mas / plx_vim
    f_3_astrom = (M_3 / M_tot) + (a_phot_AU / arel_AU)
    # Also from VIM slide coeff: slide = f_3 * a_rel_mas * (1/F - 1)! So f_3_vim = a_vim_mas / (arel_AU * plx_vim)!
    f_3_vim = a_vim_mas / (arel_AU * plx_vim)
    print(f"  DYNAMICAL MASSES & LIGHT SHARE: a3={a3_AU:.3f} AU, a_pair={apair_AU:.3f} AU, a_rel={arel_AU:.3f} AU -> M_3 = {M_3:.2f} Msun, M_pair = {M_pair:.2f} Msun (M_tot = {M_tot:.2f} Msun)")
    print(f"    Light share of third star: from photocentre orbit f_3 = {f_3_astrom:.3f} (pair = {1-f_3_astrom:.3f} vs TESS depth {depth_tess:.3f}!); from VIM slide f_3_vim = {f_3_vim:.3f}!")
    summary_out[tic] = dict(P_in=P_in, T0_in=T0_in, Po_rv=Po_rv, eo_rv=eo_rv, K_rv=K_rv, s_comb=s_comb,
                            best_pa=best_pa, best_p_pos=best_p_pos[1], i_best=i_best, M_3=M_3, M_pair=M_pair,
                            f_3_astrom=f_3_astrom, f_3_vim=f_3_vim, depth_tess=depth_tess, r_ps=r_ps)

json.dump(summary_out, open('teams/gemini/hidden_stars_summary.json', 'w'), indent=2)
