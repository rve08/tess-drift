import io, csv, json, math, zipfile
import numpy as np, pandas as pd

csv.field_size_limit(10**8)
OUT = 'teams/gemini/cache/hidden'
C_AU_S = 499.004784
AU_KMS = 149597870.7 / 86400.0

zr = zipfile.ZipFile(f'{OUT}/EPOCH_PARAMETERS_RVS_SINGLE.zip')
zp = zipfile.ZipFile(f'{OUT}/EPOCH_PHOTOMETRY.zip')
za = zipfile.ZipFile(f'{OUT}/EPOCH_ASTROMETRY.zip')
summ = json.load(open('teams/gemini/hidden_stars_summary.json'))

def kep_E(M, e):
    M = np.mod(M, 2*np.pi)
    E = M + e * np.sin(M)
    for _ in range(40):
        d = (E - e * np.sin(E) - M) / (1.0 - e * np.cos(E))
        E -= d
        if np.max(np.abs(d)) < 1e-12: break
    return E

for tic, sid in [('155168028', '1931502219567603456'), ('30745962', '5331803947790932224')]:
    P_in = summ[tic]['P_in']
    T0_in = summ[tic]['T0_in']

    # 1. Load actual per-transit g_flux from EPOCH_PHOTOMETRY!
    ph_nm = [n for n in zp.namelist() if sid in n][0]
    ph_df = pd.read_csv(zp.open(ph_nm))
    ok_p = ph_df['g_flux'].notna() & (ph_df['g_flux'] > 0)
    f_bright = float(np.nanpercentile(ph_df.loc[ok_p, 'g_flux'], 80))  # out-of-eclipse quadrature top
    f_map = {str(r['transit_id']): float(r['g_flux']) / f_bright for _, r in ph_df[ok_p].iterrows()}

    # 2. Also refine joint RV + ETV orbit (P_out, e, Tp, w_3) using clean RVs + ASAS-SN + TESS from solve_hidden_stars!
    # Re-load RVs
    rv_nm = [n for n in zr.namelist() if sid in n][0]
    rv = pd.read_csv(zr.open(rv_nm))
    ok_r = rv['radial_velocity'].notna() & (rv['rv_validity_flag'].astype(str).str.lower() == 'true')
    rv_v = rv[ok_r].sort_values('obs_time_rv')
    tr = rv_v['obs_time_rv'].values - 1802.5 + rv_v['obs_time_bary_corr'].fillna(0.0).values / 86400e9
    vr = rv_v['radial_velocity'].values
    er = rv_v['radial_velocity_error'].values

    # Load astrometry matched by transit_id to EPOCH_PHOTOMETRY!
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
        tid = str(r['transit_id'])
        F_rel = f_map.get(tid, np.nan)
        vis.append((t_btjd, math.sin(psi_rad), math.cos(psi_rad), float(r['parallax_factor_al']), float(wv[g].mean()), max(float(wv[g].std(ddof=1)/math.sqrt(g.sum())), 0.025), F_rel))
    V = np.array(sorted(vis))
    # Keep visits with valid photometry or model F_rel from phase if missing
    tv, snp, csp, pfv, wv, ev, Fv = V.T
    print(f"\n==================== ASTROMETRY + VIM CHECK: TIC {tic} ({sid}) ====================")
    print(f"Total astrometric visits: {len(tv)}, matched to EPOCH_PHOTOMETRY: {np.isfinite(Fv).sum()}, F_rel min={np.nanmin(Fv):.3f}, visits with F_rel<0.85: {(Fv<0.85).sum()}")

    # Fill the few missing Fv from Gaia phase curve
    okf = np.isfinite(Fv)
    ph_all = ((tv - T0_in)/P_in)%1.0
    ang = 2*np.pi*ph_all
    Xph = np.c_[np.ones_like(ang), np.cos(ang), np.sin(ang), np.cos(2*ang), np.sin(2*ang), np.cos(4*ang), np.sin(4*ang)]
    qph = np.linalg.lstsq(Xph[okf], Fv[okf], rcond=None)[0]
    Fv = np.where(okf, Fv, (Xph @ qph).clip(0.5, 1.05))
    vim_g = (1.0 / Fv) - 1.0  # > 0 in eclipse!

    # Use our joint RV+ETV orbit parameters (let's refine P_out slightly across 12-yr ETV + RV!)
    # Wait: in solve_hidden_stars, ASAS-SN alone gave 627.0 d (vs 621.8 d RV) for 155168028, and 502.3 d (vs 513.8 d RV) for 30745962!
    # Let's scan P_out over +-4% jointly on RV + Astrometry (with VIM)!
    Po_0 = 628.0 if tic == '155168028' else 505.0
    ph_in_r = 2*np.pi*(tr - T0_in)/P_in
    X_in_r = np.c_[np.ones_like(tr), np.sin(ph_in_r), np.cos(ph_in_r)]
    # Iterative 3.5-sigma clean mask on RVs (removes the 3-5 W UMa wing-blend jumps while keeping >90% of visits!)
    E0 = kep_E(2*np.pi*(tr - 2200)/Po_0, 0.15)
    X0r = np.c_[X_in_r, -np.sin(E0)/(1-0.15*np.cos(E0)), math.sqrt(1-0.15**2)*np.cos(E0)/(1-0.15*np.cos(E0))]
    kr = np.ones(len(tr), bool)
    for _ in range(4):
        br = np.linalg.lstsq(X0r[kr], vr[kr], rcond=None)[0]
        rr = vr - X0r @ br
        sr = 1.4826 * np.median(np.abs(rr[kr] - np.median(rr[kr])))
        kr = np.abs(rr) < 3.5 * max(sr, 3.0)
    tr_k, vr_k, er_k = tr[kr], vr[kr], np.hypot(er[kr], max(0.0, np.std((vr-X0r@br)[kr]) - np.median(er[kr])))
    X_in_k = X_in_r[kr]
    print(f"Clean RV core: kept {kr.sum()}/{len(tr)} visits, post-fit scatter = {np.std((vr-X0r@br)[kr]):.2f} km/s")

    yr = (tv - 2200.0) / 365.25
    B5 = np.c_[snp, csp, pfv, yr*snp, yr*csp]
    # Also check slow sky bend (quadratic acceleration) for 155168028 or 30745962!
    B7 = np.c_[B5, 0.5*yr**2*snp, 0.5*yr**2*csp]

    for use_quad, blab in [(False, '5-param linear sky motion'), (True, '7-param sky motion (+quad bend)')]:
        B_sky = B7 if use_quad else B5
        # Calibrate astrometric floor on general sliding-orbit model (rho / F - 1) * r(t) as in v548.py!
        # Wait: Look at the EXACT physics of photocentre of (AB + C)!
        # Relative to CoM, photocentre is: x_phot(t) = (f_3 / F(t) - m_3) * r_rel(t) = m_3 * (rho / F(t) - 1) * r_rel(t), where rho = f_3 / m_3!
        # WHEN rho ~ 1.0 (e.g. f_3 = 0.36, m_3 = 0.36!), OUT OF ECLIPSE (F = 1), (rho / 1 - 1) = 0 (ZERO ASTROMETRIC WOBBLE OUT OF ECLIPSE!!),
        # AND ALL THE ASTROMETRIC SIGNAL IS IN (1/F(t) - 1) * r_rel(t) DURING ECLIPSES, PLUS SMALL (rho - 1) * r_rel(t) OUT OF ECLIPSE!!
        # In solve_hidden_stars.py earlier, we divided H_slide_vec by a_ph (which was ~0 when rho ~ 1!), locking VIM to the noisy out-of-eclipse node!
        # Instead, let's fit the EXACT physical 2-component vector:
        #   w_al(t) = B_sky + [ (f_3 / F(t) - m_3) * a_rel_mas ] * proj_al(u(t), v(t), Omega, i) !
        # Even simpler & linear: for given (P, e, Tp, w_3, i) and fixed m_3 = |s| / (1 + |s|) from RVs+ETVs:
        #   Let g_phot(t; f_3) = (f_3 / F(t) - m_3). Then [a_rel_mas cos O, a_rel_mas sin O] are 2 LINEAR parameters!
        s_abs = abs(summ[tic]['s_comb'])
        m_3 = s_abs / (1.0 + s_abs)

        # First calibrate astrometric floor fl_a using free Thiele-Innes on both 1 and (1/F - 1)
        E_cal = kep_E(2*np.pi*(tv - 2200)/Po_0, 0.15)
        Xc, Yc = np.cos(E_cal)-0.15, math.sqrt(1-0.15**2)*np.sin(E_cal)
        H_cal = np.c_[B_sky, Xc*csp, Xc*snp, Yc*csp, Yc*snp, vim_g*Xc*csp, vim_g*Xc*snp, vim_g*Yc*csp, vim_g*Yc*snp]
        fl_a = 0.04
        for jf in np.linspace(0.02, 1.5, 300):
            sea = np.hypot(ev, jf)
            qc = np.linalg.lstsq(H_cal/sea[:,None], wv/sea, rcond=None)[0]
            if np.sum(((wv - H_cal@qc)/sea)**2) <= (len(tv) - H_cal.shape[1]):
                fl_a = jf; break
        sea = np.hypot(ev, fl_a)
        c_base_a = float(np.sum(((wv - B_sky @ np.linalg.lstsq(B_sky/sea[:,None], wv/sea, rcond=None)[0])/sea)**2))
        c_plain_ti = float(np.sum(((wv - np.c_[B_sky, Xc*csp, Xc*snp, Yc*csp, Yc*snp] @ np.linalg.lstsq(np.c_[B_sky, Xc*csp, Xc*snp, Yc*csp, Yc*snp]/sea[:,None], wv/sea, rcond=None)[0])/sea)**2))

        # Joint scan over (P_out, e, Tp) on RVs, then evaluate EXACT tied astrometry + VIM!
        best_j = None
        for Po in np.linspace(Po_0*0.95, Po_0*1.05, 41):
            for eo in np.linspace(0.02, 0.45, 15):
                for kph in range(16):
                    Tp = 2000.0 + (kph/16.0)*Po
                    Er = kep_E(2*np.pi*(tr_k - Tp)/Po, eo); dr_ = 1.0 - eo*np.cos(Er)
                    Xr = np.c_[X_in_k, -np.sin(Er)/dr_, math.sqrt(1-eo**2)*np.cos(Er)/dr_]
                    br = np.linalg.lstsq(Xr/er_k[:,None], vr_k/er_k, rcond=None)[0]
                    cr = float(np.sum(((vr_k - Xr@br)/er_k)**2))
                    if best_j is None or cr < best_j[0]:
                        best_j = (cr, Po, eo, Tp, br)
        cr, Po_b, eo_b, Tp_b, br_b = best_j
        K3_b = math.hypot(br_b[3], br_b[4])
        w3_b = math.atan2(br_b[3], br_b[4])
        a3_sini_AU = K3_b * Po_b * math.sqrt(1.0 - eo_b**2) / (2*np.pi * AU_KMS)

        # Now on astrometry with (Po_b, eo_b, Tp_b, w3_b) FIXED from RVs: scan i_deg in [15, 165] and f_3 in [0.05, 0.85]!
        # Wait: notice a_rel_AU = a3_sini_AU / ((1 - m_3) * sin(i)) IS FIXED BY RVs + ETVs + i_deg!!
        # Let's leave a_rel_mas FREE first (to test whether astrometry independently recovers the predicted size and direction!), AND also fit tied size!
        Ea = kep_E(2*np.pi*(tv - Tp_b)/Po_b, eo_b)
        Xa, Ya = np.cos(Ea) - eo_b, math.sqrt(1.0 - eo_b**2)*np.sin(Ea)
        cw, sw = math.cos(w3_b), math.sin(w3_b)
        u_o = Xa*cw - Ya*sw
        v_o0 = Xa*sw + Ya*cw

        best_ast = None
        for i_deg in np.linspace(15.0, 165.0, 151):
            ci = math.cos(math.radians(i_deg))
            v_o = ci * v_o0
            c1 = u_o*csp + v_o*snp
            c2 = u_o*snp - v_o*csp
            for f3 in np.linspace(0.05, 0.85, 81):
                g_fac = (f3 / Fv) - m_3
                Ha = np.c_[B_sky, g_fac * c1, g_fac * c2]
                qa = np.linalg.lstsq(Ha/sea[:,None], wv/sea, rcond=None)[0]
                ca = float(np.sum(((wv - Ha@qa)/sea)**2))
                if best_ast is None or ca < best_ast[0]:
                    best_ast = (ca, i_deg, f3, math.hypot(qa[-2], qa[-1]), math.degrees(math.atan2(qa[-1], qa[-2]))%360, qa[2])
        ca, i_b, f3_b, arel_fit_mas, Om_b, plx_b = best_ast

        # Shuffle test of Fv (shuffling brightness Fv among visits while keeping orbit fixed, as in v548.py!)
        rng = np.random.default_rng(77)
        ci_b = math.cos(math.radians(i_b))
        c1_b, c2_b = u_o*csp + ci_b*v_o0*snp, u_o*snp - ci_b*v_o0*csp
        # Compare against f3_var = constant (no VIM slide, i.e., Fv replaced by 1.0!)
        Ha_novim = np.c_[B_sky, c1_b, c2_b]
        c_novim = float(np.sum(((wv - Ha_novim @ np.linalg.lstsq(Ha_novim/sea[:,None], wv/sea, rcond=None)[0])/sea)**2))
        shuf_f_better = 0
        for _ in range(500):
            Fs = Fv[rng.permutation(len(Fv))]
            gs = (f3_b / Fs) - m_3
            Hs = np.c_[B_sky, gs*c1_b, gs*c2_b]
            cs = float(np.sum(((wv - Hs @ np.linalg.lstsq(Hs/sea[:,None], wv/sea, rcond=None)[0])/sea)**2))
            if cs <= ca: shuf_f_better += 1

        # Compare fitted a_rel_mas against RV+ETV predicted a_rel_mas = (a3_sini_AU / ((1 - m_3)*sin(i_b))) * plx_b!
        si_b = math.sin(math.radians(i_b))
        arel_pred_AU = a3_sini_AU / ((1.0 - m_3) * si_b)
        arel_pred_mas = arel_pred_AU * plx_b
        M_tot = arel_pred_AU**3 / ((Po_b / 365.25)**2)
        M_3 = m_3 * M_tot
        M_pair = (1.0 - m_3) * M_tot

        print(f"  [{blab}] floor={fl_a:.3f} mas: chi2 sky_only={c_base_a:.1f} | no-VIM orbit={c_novim:.1f} | +VIM sliding orbit={ca:.1f} (total gain={c_base_a - ca:.1f}, VIM slide gain={c_novim - ca:.1f}, shuffled-F hits={shuf_f_better}/500!)")
        print(f"    RV orbit: P={Po_b:.1f}d, e={eo_b:.2f}, K3={K3_b:.2f} km/s | Astrom: i={i_b:.1f} deg, Om={Om_b:.1f} deg, f_3={f3_b:.2f} (m_3={m_3:.2f})")
        print(f"    a_rel on sky: fitted = {arel_fit_mas:.2f} mas vs RV+ETV predicted = {arel_pred_mas:.2f} mas (ratio = {arel_fit_mas/arel_pred_mas:.2f}!) | Masses: M_3 = {M_3:.2f} Msun, M_pair = {M_pair:.2f} Msun")
