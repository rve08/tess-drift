import os, io, csv, json, math
import numpy as np, pandas as pd

OUT = 'teams/gemini/cache/four_laps'
C_AU_S = 499.004784
targets = json.load(open(f'{OUT}/targets.json'))

def read_fits_bintable(path):
    raw = open(path, 'rb').read(); pos = 0
    while True:
        hdr = raw[pos:pos+2880].decode('ascii', errors='ignore'); pos += 2880
        if 'END     ' in [hdr[i:i+8] for i in range(0, 2880, 80)]: break
    cards = []
    while True:
        blk = raw[pos:pos+2880].decode('ascii', errors='ignore'); pos += 2880
        for i in range(0, 2880, 80):
            c = blk[i:i+80]; cards.append(c)
            if c[:8] == 'END     ': break
        if cards[-1][:8] == 'END     ': break
    kv = {c[:8].strip(): c[10:].split('/')[0].strip().strip("'").strip() for c in cards if '=' in c[:10]}
    n1, n2, tf = int(kv['NAXIS1']), int(kv['NAXIS2']), int(kv['TFIELDS'])
    fmap = {'D': '>f8', 'E': '>f4', 'J': '>i4', 'I': '>i2', 'K': '>i8', 'B': '>u1', 'L': '>u1'}
    fields, off = [], 0
    for j in range(1, tf+1):
        tt = kv.get(f'TTYPE{j}', f'C{j}'); tfm = kv[f'TFORM{j}']
        mc = ''; idx = 0
        while idx < len(tfm) and tfm[idx].isdigit(): mc += tfm[idx]; idx += 1
        cnt = int(mc) if mc else 1; dt = np.dtype(fmap[tfm[idx]])
        fields.append((tt, off, dt, cnt)); off += cnt * dt.itemsize
    arr = np.frombuffer(memoryview(raw)[pos:pos+n1*n2], dtype=np.uint8).reshape(n2, n1)
    return {tt: np.frombuffer(np.ascontiguousarray(arr[:, o:o+dt.itemsize]), dtype=dt).astype(float) for tt, o, dt, c in fields if c == 1}

_QC = {}
for r in csv.DictReader(open('teams/claude/chat4/qlp_clock/qlp_clock.csv')):
    _QC.setdefault(int(r['sector']), []).append((float(r['cadence_number']), float(r['spacecraft_time_btjd_without_barycentric_correction'])))
_QC = {s: np.array(sorted(v)) for s, v in _QC.items()}

def earth_bary_lt_sec(btjd, ra_deg, dec_deg):
    d = np.asarray(btjd, float) + 5455.0
    g = np.radians((357.52911 + 0.98560028 * d) % 360.0)
    q = (280.46646 + 0.98564736 * d) % 360.0
    L = np.radians((q + 1.914602 * np.sin(g) + 0.019993 * np.sin(2*g)) % 360.0)
    R = 1.00014 - 0.01671 * np.cos(g) - 0.00014 * np.cos(2*g)
    eps = np.radians(23.43929 - 0.00000036 * d)
    j_lon = np.radians((34.35 + 0.083085 * d) % 360.0)
    X = -R * np.cos(L) - 0.00495 * np.cos(j_lon)
    Y = -R * np.cos(eps) * np.sin(L) - 0.00455 * np.sin(j_lon)
    Z = -R * np.sin(eps) * np.sin(L) - 0.00198 * np.sin(j_lon)
    ra, dec = math.radians(ra_deg), math.radians(dec_deg)
    return (X*math.cos(dec)*math.cos(ra) + Y*math.cos(dec)*math.sin(ra) + Z*math.sin(dec)) * C_AU_S

def qlp_repaired_time(sec, cad, ra, dec):
    g, z = _QC[sec].T
    k = np.polyfit(g - g.mean(), z, 1)[0]
    s = np.interp(cad, g, z)
    s = np.where(cad < g[0], z[0] + (cad - g[0])*k, np.where(cad > g[-1], z[-1] + (cad - g[-1])*k, s))
    t = s.copy()
    for _ in range(2): t = s + earth_bary_lt_sec(t, ra, dec) / 86400.0
    return t

def make_binned_template(ph, y, nbins=240):
    ph = ph % 1.0
    idx = np.minimum((ph * nbins).astype(int), nbins - 1)
    order = np.argsort(idx, kind='stable')
    idx_s, y_s = idx[order], y[order]
    edges = np.searchsorted(idx_s, np.arange(nbins + 1))
    med = np.array([np.median(y_s[a:b]) if b - a >= 2 else np.nan for a, b in zip(edges[:-1], edges[1:])])
    centers = (np.arange(nbins) + 0.5) / nbins
    ok = np.isfinite(med)
    med = np.interp(centers, np.r_[centers[ok]-1, centers[ok], centers[ok]+1], np.r_[med[ok], med[ok], med[ok]])
    ker = np.array([-3, 12, 17, 12, -3]) / 35.0
    sm = np.convolve(np.r_[med[-2:], med, med[:2]], ker, mode='valid')
    sm = sm - np.percentile(sm, 80)  # 0 outside eclipse, negative inside dips
    sm_ext = np.r_[sm[-1], sm, sm[0]]
    deriv = (sm_ext[2:] - sm_ext[:-2]) / (2.0 / nbins)
    # Identify eclipse mask on phase grid (where dip > 12% of deepest dip!)
    depth = -sm.min()
    in_dip = (-sm) > 0.12 * depth
    return centers, sm, deriv, depth, in_dip

def eval_tpl(ph, tpl):
    c, sm, dv, _, _ = tpl
    p = ph % 1.0
    c_ext = np.r_[c[-1]-1.0, c, c[0]+1.0]
    return np.interp(p, c_ext, np.r_[sm[-1], sm, sm[0]]), np.interp(p, c_ext, np.r_[dv[-1], dv, dv[0]])

def is_in_other_eclipse(ph_other, tpl_other):
    """True when ph_other falls inside a deep dip (>15% of max depth) of the other pair!"""
    f_o, _ = eval_tpl(ph_other, tpl_other)
    return (-f_o) > max(0.015, 0.18 * tpl_other[3])

def refine_period(t, y, p0):
    best_p, best_sc = p0, 1e99
    nb = 80
    y0 = y - np.median(y)
    for span, ngrid in [(0.0012 * p0, 601), (0.00006 * p0, 501)]:
        for p_try in np.linspace(best_p - span, best_p + span, ngrid):
            bi = (((t - 2500.0) / p_try) % 1.0 * nb).astype(int)
            cnt = np.bincount(bi, minlength=nb)
            sm = np.bincount(bi, weights=y0, minlength=nb)
            ok = cnt > 2
            sc = -np.sum((sm[ok]**2) / cnt[ok])
            if sc < best_sc: best_sc, best_p = sc, p_try
    return best_p

def fit_sector_shift(t, y, P, T0, tpl, keep_mask=None):
    if keep_mask is not None:
        t, y = t[keep_mask], y[keep_mask]
    if len(t) < 40: return np.nan, np.nan
    max_s = min(5400.0, 0.12 * P * 86400.0)
    best_g = (1e99, 0.0)
    for d_try in np.linspace(-max_s, max_s, 109):
        F0, _ = eval_tpl((t - T0 - d_try/86400.0)/P, tpl)
        # Weight toward points near eclipses so out-of-eclipse trends don't pull shallow dips!
        X0 = np.c_[np.ones_like(y), F0]
        b0 = np.linalg.lstsq(X0, y, rcond=None)[0]
        if b0[1] > 0.25:
            rss = float(np.sum((y - X0@b0)**2))
            if rss < best_g[0]: best_g = (rss, d_try)
    dt = best_g[1]
    for it in range(10):
        F0, dFdph = eval_tpl((t - T0 - dt/86400.0)/P, tpl)
        # Restrict final refinement to active eclipse + immediate shoulder bins (|F0| > 0.03*depth or |dFdph| > 0.1*depth)!
        act = ((-F0) > 0.03 * tpl[3]) | (np.abs(dFdph) > 0.15 * tpl[3])
        if act.sum() < 20: act = np.ones(len(t), bool)
        ta, ya, Fa, dFa = t[act], y[act], F0[act], dFdph[act]
        X = np.c_[np.ones_like(ya), Fa, -dFa / (P * 86400.0)]
        if it >= 2:
            b2 = np.linalg.lstsq(X[:, :2], ya, rcond=None)[0]
            r = ya - X[:, :2]@b2
            sig = max(1.4826 * np.median(np.abs(r - np.median(r))), 1e-5)
            g = np.abs(r) < 4.0 * sig
        else:
            g = np.ones(len(ya), bool)
        if g.sum() < 15: return np.nan, np.nan
        beta = np.linalg.lstsq(X[g], ya[g], rcond=None)[0]
        if beta[1] <= 0.2: return np.nan, np.nan
        step = np.clip(beta[2] / beta[1], -500.0, 500.0)
        dt += step
        if abs(step) < 0.03: break
    res = ya[g] - X[g, :2] @ beta[:2]
    rms = np.std(res, ddof=2)
    grad = -beta[1] * dFa[g] / (P * 86400.0)
    B0 = X[g, :2]
    grad_o = grad - B0 @ np.linalg.lstsq(B0, grad, rcond=None)[0]
    info = np.sum(grad_o**2) / (rms**2 + 1e-18)
    if info <= 0: return np.nan, np.nan
    return float(dt), float(1.0 / math.sqrt(info))

def kep_shapes(t, P, e, Tp, w_rad):
    M = 2*np.pi * ((t - Tp) / P)
    M_mod = np.mod(M, 2*np.pi)
    E = M_mod + e * np.sin(M_mod)
    for _ in range(35): E -= (E - e*np.sin(E) - M_mod) / (1.0 - e*np.cos(E))
    nu = 2.0 * np.arctan2(math.sqrt(1.0 + e)*np.sin(E/2.0), math.sqrt(1.0 - e)*np.cos(E/2.0))
    G = (1.0 - e*e) * np.sin(nu + w_rad) / (1.0 + e*np.cos(nu)) + e*math.sin(w_rad)
    dnu = np.arctan2(np.sin(nu - M_mod), np.cos(nu - M_mod))
    M_dyn = dnu + e * np.sin(nu)
    return G, M_dyn

all_results = {}

for tic in ['470026602', '306768262', '11479549', '195335089']:
    info = targets[tic]
    ra, dec = float(info['ra']), float(info['dec'])
    PA0, PB0 = float(info['pair_A_d']), float(info['pair_B_d'])
    Po_g, Po_e = float(info['P_out_d']), float(info['P_out_err'])
    eo_g, eo_e = float(info['e']), float(info['e_err'])
    Tp_g, Tp_e = float(info['t_peri_btjd_tcb']), float(info['t_peri_err'])
    wo_g = math.radians(float(info['omega_deg']))
    use_dynA = ((PA0**2 / (2*math.pi * Po_g)) * 86400.0) >= 30.0
    use_dynB = ((PB0**2 / (2*math.pi * Po_g)) * 86400.0) >= 30.0

    print(f"\n======================================================================")
    print(f"=== TIC {tic} ({info['name'] or 'unnamed'}) | P_out = {Po_g:.2f}+-{Po_e:.2f} d, e = {eo_g:.3f} ===")

    t_files = sorted([f for f in os.listdir(f'{OUT}/tess') if f.startswith(f'{tic}_s')])
    segs, segs_raw = [], []
    for fn in t_files:
        sec = int(fn.split('_s')[1][:4]); prov = fn.split('_')[2].replace('.fits','')
        d = read_fits_bintable(f'{OUT}/tess/{fn}')
        # Prefer KSPSAP_FLUX in QLP (already Kepler-spline detrended around eclipses!) if finite!
        if 'KSPSAP_FLUX' in d and np.isfinite(d['KSPSAP_FLUX']).sum() > 200:
            fl_arr = d['KSPSAP_FLUX']
        else:
            fl_arr = d.get('PDCSAP_FLUX', d['SAP_FLUX'])
        q = d.get('QUALITY', np.zeros_like(d['TIME']))
        ok = (q == 0) & np.isfinite(d['TIME']) & np.isfinite(fl_arr) & (fl_arr > 0)
        t_raw = d['TIME'][ok]
        t_rep = qlp_repaired_time(sec, d['CADENCENO'][ok], ra, dec) if prov == 'QLP' else t_raw
        fl = fl_arr[ok] / np.median(fl_arr[ok])
        segs.append([sec, prov, t_rep, fl])
        segs_raw.append([sec, prov, t_raw, fl])
        if sec in (14, 15, 80, 83, 85, 100, 101, 102, 103, 104):
            print(f"  [QLP Clock Repair S{sec:02d}]: median(repaired - raw) = {np.median(t_rep - t_raw)*86400:+.1f} s")

    t_cat = np.concatenate([s[2] for s in segs]); f_cat = np.concatenate([s[3] for s in segs])
    PA = refine_period(t_cat, f_cat, PA0)
    tplA = make_binned_template((t_cat - 2500.0)/PA, f_cat, 240)
    PB = refine_period(t_cat, f_cat - eval_tpl((t_cat - 2500.0)/PA, tplA)[0], PB0)
    tplB = make_binned_template((t_cat - 2500.0)/PB, f_cat - eval_tpl((t_cat - 2500.0)/PA, tplA)[0], 240)
    T0A = 2500.0 + tplA[0][np.argmin(tplA[1])] * PA
    T0B = 2500.0 + tplB[0][np.argmin(tplB[1])] * PB
    tplA = make_binned_template((t_cat - T0A)/PA, f_cat - eval_tpl((t_cat - T0B)/PB, tplB)[0], 240)
    tplB = make_binned_template((t_cat - T0B)/PB, f_cat - eval_tpl((t_cat - T0A)/PA, tplA)[0], 240)

    dtA_sec, dtB_sec = np.zeros(len(segs)), np.zeros(len(segs))
    for _ in range(4):
        for k_s, (sec, prov, ts, fs) in enumerate(segs):
            phB_s = (ts - T0B - dtB_sec[k_s]/86400.0)/PB
            mask_noB = ~is_in_other_eclipse(phB_s, tplB) if tplB[3] > 1.5*tplA[3] else np.ones(len(ts), bool)
            da, _ = fit_sector_shift(ts, fs - eval_tpl(phB_s, tplB)[0], PA, T0A, tplA, mask_noB)
            if np.isfinite(da): dtA_sec[k_s] = da
        tA_al = np.concatenate([s[2] - dtA_sec[i]/86400.0 for i, s in enumerate(segs)])
        yA_al = np.concatenate([s[3] - eval_tpl((s[2] - T0B - dtB_sec[i]/86400.0)/PB, tplB)[0] for i, s in enumerate(segs)])
        tplA = make_binned_template((tA_al - T0A)/PA, yA_al, 240)

        for k_s, (sec, prov, ts, fs) in enumerate(segs):
            phA_s = (ts - T0A - dtA_sec[k_s]/86400.0)/PA
            mask_noA = ~is_in_other_eclipse(phA_s, tplA) if tplA[3] > 1.5*tplB[3] else np.ones(len(ts), bool)
            db, _ = fit_sector_shift(ts, fs - eval_tpl(phA_s, tplA)[0], PB, T0B, tplB, mask_noA)
            if np.isfinite(db): dtB_sec[k_s] = db
        tB_al = np.concatenate([s[2] - dtB_sec[i]/86400.0 for i, s in enumerate(segs)])
        yB_al = np.concatenate([s[3] - eval_tpl((s[2] - T0A - dtA_sec[i]/86400.0)/PA, tplA)[0] for i, s in enumerate(segs)])
        tplB = make_binned_template((tB_al - T0B)/PB, yB_al, 240)

    print(f"Refined periods: P_A = {PA:.7f} d (depth {tplA[3]*100:.2f}%, dyn={use_dynA}), P_B = {PB:.7f} d (depth {tplB[3]*100:.2f}%, dyn={use_dynB})")

    ocA, ocB = [], []
    for k_s, (sec, prov, ts, fs) in enumerate(segs):
        phB_s = (ts - T0B - dtB_sec[k_s]/86400.0)/PB
        phA_s = (ts - T0A - dtA_sec[k_s]/86400.0)/PA
        m_noB = ~is_in_other_eclipse(phB_s, tplB) if tplB[3] > 1.5*tplA[3] else np.ones(len(ts), bool)
        m_noA = ~is_in_other_eclipse(phA_s, tplA) if tplA[3] > 1.5*tplB[3] else np.ones(len(ts), bool)
        yA = fs - eval_tpl(phB_s, tplB)[0]
        yB = fs - eval_tpl(phA_s, tplA)[0]
        da, ea = fit_sector_shift(ts, yA, PA, T0A, tplA, m_noB)
        db, eb = fit_sector_shift(ts, yB, PB, T0B, tplB, m_noA)
        tm = np.median(ts)
        da1, _ = fit_sector_shift(ts[ts<tm], yA[ts<tm], PA, T0A, tplA, m_noB[ts<tm])
        da2, _ = fit_sector_shift(ts[ts>=tm], yA[ts>=tm], PA, T0A, tplA, m_noB[ts>=tm])
        db1, _ = fit_sector_shift(ts[ts<tm], yB[ts<tm], PB, T0B, tplB, m_noA[ts<tm])
        db2, _ = fit_sector_shift(ts[ts>=tm], yB[ts>=tm], PB, T0B, tplB, m_noA[ts>=tm])
        ea_e = max(ea, abs(da1-da2)/2.0 if np.isfinite(da1) and np.isfinite(da2) else ea, 5.0)
        eb_e = max(eb, abs(db1-db2)/2.0 if np.isfinite(db1) and np.isfinite(db2) else eb, 5.0)
        ocA.append((sec, float(np.mean(ts)), da, ea_e))
        ocB.append((sec, float(np.mean(ts)), db, eb_e))
        print(f"  S{sec:02d} (t={np.mean(ts):6.1f}): O-C_A = {da:+7.1f} +- {ea_e:5.1f} s | O-C_B = {db:+7.1f} +- {eb_e:5.1f} s")

    # For TIC 306768262 (only 4 TESS sectors = 3 seasons, and Pair A is 25% deep!), ALSO measure Pair A in ASAS-SN (5,926 pts, 12-mmag precision)!
    asas_A = []
    if tic == '306768262':
        adf = pd.read_csv(f'{OUT}/asassn_{tic}.csv', comment='#')
        bcol = [c for c in adf.columns if 'jd' in c.lower()][0]
        oka = adf[bcol].notna() & (pd.to_numeric(adf.get('mag_err', 0.02), errors='coerce') < 0.04)
        ag = adf[oka]
        ta_ = ag[bcol].values.astype(float) - 2457000.0
        ma_ = pd.to_numeric(ag['mag'], errors='coerce').values
        okm = np.isfinite(ta_) & np.isfinite(ma_); ta_, ma_ = ta_[okm], ma_[okm]
        fa_ = 10.0**(-0.4*(ma_ - np.median(ma_)))
        # Group into yearly seasons (365d bins)
        for y0 in np.arange(math.floor(ta_.min()), ta_.max(), 365.25):
            mm = (ta_ >= y0) & (ta_ < y0 + 365.25)
            if mm.sum() >= 120:
                da_a, ea_a = fit_sector_shift(ta_[mm], fa_[mm] - 1.0, PA, T0A, tplA)
                if np.isfinite(da_a) and ea_a < 150.0:
                    asas_A.append((float(np.mean(ta_[mm])), da_a, max(ea_a, 25.0), int(mm.sum())))
        print(f"  [ASAS-SN Pair A seasonal O-C for 306768262]: {len(asas_A)} seasons ->", [(round(x[0]), round(x[1]), round(x[2])) for x in asas_A])

    ocA = np.array(ocA); ocB = np.array(ocB)
    tA, yA, eA = ocA[:, 1], ocA[:, 2], ocA[:, 3]
    tB, yB, eB = ocB[:, 1], ocB[:, 2], ocB[:, 3]

    ZA = np.c_[np.ones_like(tA), (tA - 2500.0)/1000.0]
    rA_lin = yA - ZA @ np.linalg.lstsq(ZA/eA[:,None], yA/eA, rcond=None)[0]
    rB_lin = yB - ZA @ np.linalg.lstsq(ZA/eB[:,None], yB/eB, rcond=None)[0]
    r_AB = float(np.corrcoef(rA_lin, rB_lin)[0, 1])

    def fit_one_pair(tt, yy, ee, G_sh, M_sh, use_dyn):
        X0 = np.c_[np.ones_like(tt), (tt - 2500.0)/1000.0]
        c0 = float(np.sum(((yy - X0@np.linalg.lstsq(X0/ee[:,None], yy/ee, rcond=None)[0])/ee)**2))
        X_lt = np.c_[X0, G_sh]
        Cov_lt = np.linalg.inv((X_lt/ee[:,None]).T @ (X_lt/ee[:,None]))
        b_lt = Cov_lt @ ((X_lt/ee[:,None]).T @ (yy/ee))
        c_lt = float(np.sum(((yy - X_lt@b_lt)/ee)**2))
        s_val, se_s, d_val, c_best = float(b_lt[2]), float(math.sqrt(Cov_lt[2,2])), 0.0, c_lt
        if use_dyn and len(tt) >= 5:
            X_dm = np.c_[X0, G_sh, M_sh]
            try:
                Cov_dm = np.linalg.inv((X_dm/ee[:,None]).T @ (X_dm/ee[:,None]))
                b_dm = Cov_dm @ ((X_dm/ee[:,None]).T @ (yy/ee))
                if b_dm[3] > 0:  # d >= 0 physical positivity constraint!
                    c_dm = float(np.sum(((yy - X_dm@b_dm)/ee)**2))
                    if c_dm < c_best:
                        s_val, se_s, d_val, c_best = float(b_dm[2]), float(math.sqrt(Cov_dm[2,2])), float(b_dm[3]), c_dm
            except np.linalg.LinAlgError:
                pass
        return c0, c_best, s_val, se_s, d_val

    def fit_joint(P_try, e_try, Tp_try, w_try, eAu, eBu, dyn_flag=True):
        GA, MA = kep_shapes(tA, P_try, e_try, Tp_try, w_try)
        GB, MB = kep_shapes(tB, P_try, e_try, Tp_try, w_try)
        cA0, cA, sA, seA, dA = fit_one_pair(tA, yA, eAu, GA, MA, use_dynA and dyn_flag)
        cB0, cB, sB, seB, dB = fit_one_pair(tB, yB, eBu, GB, MB, use_dynB and dyn_flag)
        if sA * sB > 0:
            # Violates opposite-direction barycentric motion -> best valid boundary sets weaker gain to 0
            if (cA0 - cA) >= (cB0 - cB):
                c_opp = cA + cB0; sB = 0.0; dB = 0.0
            else:
                c_opp = cA0 + cB; sA = 0.0; dA = 0.0
        else:
            c_opp = cA + cB
        return (cA0 + cB0) - c_opp, c_opp, sA, seA, dA, sB, seB, dB, cA0 + cB0

    # Empirical error scaling if post-fit chi2 / dof > 1
    _, c_raw, *_ = fit_joint(Po_g, eo_g, Tp_g, wo_g, eA, eB, True)
    dof = max(1, 2*len(tA) - 6 - int(use_dynA and len(tA)>=5) - int(use_dynB and len(tB)>=5))
    sc_fac = max(1.0, math.sqrt(c_raw / dof)) if len(tA) >= 5 else 1.0
    eAs, eBs = eA * sc_fac, eB * sc_fac

    dc_ex, c_ex, sA_ex, seA_ex, dA_ex, sB_ex, seB_ex, dB_ex, c_line_tot = fit_joint(Po_g, eo_g, Tp_g, wo_g, eAs, eBs, True)
    dc_nod, _, sA_nd, seA_nd, _, sB_nd, seB_nd, _, _ = fit_joint(Po_g, eo_g, Tp_g, wo_g, eAs, eBs, False)

    # Check BOTH: (i) realistic orbital phase precision (~15 d for circular 11479549 where significance=37 -> phase err ~ P/(2pi*37) ~ 7d, let's use min(Tp_e, 0.03*Po_g)!) AND (ii) literal +-2*Tp_e marginal wiggle!
    tp_tight = min(Tp_e, 0.03 * Po_g)
    best_tight = (dc_ex, Po_g, Tp_g, sA_ex, seA_ex, sB_ex, seB_ex)
    best_loose = (dc_ex, Po_g, Tp_g, sA_ex, seA_ex, sB_ex, seB_ex)
    for dPs in np.linspace(-2.0, 2.0, 9):
        for dTs in np.linspace(-2.0, 2.0, 13):
            dc_t, _, sAt, seAt, _, sBt, seBt, _, _ = fit_joint(Po_g + dPs*Po_e, eo_g, Tp_g + dTs*tp_tight, wo_g, eAs, eBs, True)
            if (dc_t - dPs**2 - dTs**2) > best_tight[0]:
                best_tight = (dc_t - dPs**2 - dTs**2, Po_g + dPs*Po_e, Tp_g + dTs*tp_tight, sAt, seAt, sBt, seBt)
            dc_l, _, sAl, seAl, _, sBl, seBl, _, _ = fit_joint(Po_g + dPs*Po_e, eo_g, Tp_g + dTs*Tp_e, wo_g, eAs, eBs, True)
            if dc_l > best_loose[0]:  # unpenalized box as in RULE_quad_laps.md!
                best_loose = (dc_l, Po_g + dPs*Po_e, Tp_g + dTs*Tp_e, sAl, seAl, sBl, seBl)

    # 500 FAIR INVENTED ORBITS (testing both exact zero-wiggle AND same box wiggle!)
    rng = np.random.default_rng(int(tic))
    inv_ex, inv_tight, inv_loose = 0, 0, 0
    fP = Po_e / Po_g; fT_t = tp_tight / Po_g; fT_l = min(Tp_e / Po_g, 0.5)
    for _ in range(500):
        Pf = math.exp(rng.uniform(math.log(100.0), math.log(1500.0)))
        ef = rng.uniform(0.0, 0.70)
        Tpf = rng.uniform(0.0, Pf)
        wf = rng.uniform(0.0, 2*math.pi)
        dc0, *_ = fit_joint(Pf, ef, Tpf, wf, eAs, eBs, True)
        if dc0 >= dc_ex: inv_ex += 1
        bt, bl = dc0, dc0
        for dPs in (-1.5, 0.0, 1.5):
            for dTs in (-1.5, 0.0, 1.5):
                dct, *_ = fit_joint(Pf*(1+dPs*fP), ef, Tpf + dTs*fT_t*Pf, wf, eAs, eBs, True)
                if (dct - dPs**2 - dTs**2) > bt: bt = dct - dPs**2 - dTs**2
                dcl, *_ = fit_joint(Pf*(1+dPs*fP), ef, Tpf + dTs*fT_l*Pf, wf, eAs, eBs, True)
                if dcl > bl: bl = dcl
        if bt >= best_tight[0]: inv_tight += 1
        if bl >= best_loose[0]: inv_loose += 1

    print(f"  Model-free r_AB = {r_AB:+.4f} | total line chi2 (scaled by {sc_fac:.2f}) = {c_line_tot:.1f}")
    print(f"  [1. EXACT GAIA ORBIT (0 wiggle)]: dchi2 = {dc_ex:.1f} (pure LTTE {dc_nod:.1f}) | s_A = {sA_ex:+.1f}+-{seA_ex:.1f} s (dA={dA_ex:.0f}), s_B = {sB_ex:+.1f}+-{seB_ex:.1f} s (dB={dB_ex:.0f}) | Invented >= real: {inv_ex}/500 ({inv_ex/5:.2f}%)")
    print(f"  [2. COVARIANCE-TIGHT +-2sig]: pen_dchi2 = {best_tight[0]:.1f} | s_A = {best_tight[3]:+.1f}+-{best_tight[4]:.1f} s, s_B = {best_tight[5]:+.1f}+-{best_tight[6]:.1f} s | Fair invented >= real: {inv_tight}/500 ({inv_tight/5:.2f}%)")
    print(f"  [3. MARGINAL +-2sig BOX (Tp+-{2*Tp_e:.0f}d)]: dchi2 = {best_loose[0]:.1f} | s_A = {best_loose[3]:+.1f}+-{best_loose[4]:.1f} s, s_B = {best_loose[5]:+.1f}+-{best_loose[6]:.1f} s | Fair box invented >= real: {inv_loose}/500 ({inv_loose/5:.2f}%)")

    # Also test TIC 306768262 Pair A with ASAS-SN + TESS combined (14 epochs spanning 11 years instead of 3 TESS seasons!)
    if tic == '306768262' and asas_A:
        t_cA = np.r_[tA, [x[0] for x in asas_A]]
        y_cA = np.r_[yA, [x[1] for x in asas_A]]
        e_cA = np.r_[eA, [x[2] for x in asas_A]]
        GA_c, MA_c = kep_shapes(t_cA, Po_g, eo_g, Tp_g, wo_g)
        c0_c, cb_c, sAc, seAc, dAc = fit_one_pair(t_cA, y_cA, e_cA, GA_c, MA_c, True)
        inv_c = 0
        for _ in range(500):
            Pf = math.exp(rng.uniform(math.log(100.0), math.log(1500.0)))
            Gf, Mf = kep_shapes(t_cA, Pf, rng.uniform(0,0.7), rng.uniform(0,Pf), rng.uniform(0,2*math.pi))
            c0f, cbf, *_ = fit_one_pair(t_cA, y_cA, e_cA, Gf, Mf, True)
            if (c0f - cbf) >= (c0_c - cb_c): inv_c += 1
        print(f"  [306768262 Pair A TESS+ASAS-SN (N={len(t_cA)}, 11 yr)]: dchi2 = {c0_c - cb_c:.1f}, s_A = {sAc:+.1f}+-{seAc:.1f} s (dA={dAc:.0f}), Invented >= real: {inv_c}/500 ({inv_c/5:.2f}%)")

    # Check QLP S14/S15 raw vs repaired impact on 11479549!
    if tic == '11479549':
        da_raw_s14, _ = fit_sector_shift(segs_raw[0][2], segs_raw[0][3] - eval_tpl((segs_raw[0][2]-T0B)/PB, tplB)[0], PA, T0A, tplA)
        da_raw_s15, _ = fit_sector_shift(segs_raw[1][2], segs_raw[1][3] - eval_tpl((segs_raw[1][2]-T0B)/PB, tplB)[0], PA, T0A, tplA)
        print(f"  [11479549 QLP S14/S15 bug impact]: Pair A S14 shifted by {yA[0] - da_raw_s14:+.1f} s, S15 by {yA[1] - da_raw_s15:+.1f} s when repaired!")

    all_results[tic] = dict(
        n_sec=len(segs), PA=PA, PB=PB, depthA=tplA[3], depthB=tplB[3], Po_g=Po_g, r_AB=r_AB, sc_fac=sc_fac,
        dc_ex=dc_ex, dc_nod=dc_nod, sA_ex=sA_ex, seA_ex=seA_ex, sB_ex=sB_ex, seB_ex=seB_ex,
        p_inv_ex=inv_ex/500.0, dc_tight=best_tight[0], p_inv_tight=inv_tight/500.0,
        dc_loose=best_loose[0], p_inv_loose=inv_loose/500.0,
        ocA=ocA.tolist(), ocB=ocB.tolist()
    )

json.dump(all_results, open('teams/gemini/four_laps_results.json', 'w'), indent=2)
