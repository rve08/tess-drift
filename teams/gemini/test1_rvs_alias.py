import zipfile, math
import numpy as np, pandas as pd

OUT = 'teams/gemini/cache/hidden'
zr = zipfile.ZipFile(f'{OUT}/EPOCH_PARAMETERS_RVS_SINGLE.zip')
zp = zipfile.ZipFile(f'{OUT}/EPOCH_PHOTOMETRY.zip')

def kep_E(M, e):
    M = np.mod(M, 2*np.pi)
    E = M + e * np.sin(M)
    for _ in range(35):
        d = (E - e * np.sin(E) - M) / (1.0 - e * np.cos(E))
        E -= d
        if np.max(np.abs(d)) < 1e-12: break
    return E

for tic, sid, p_nom in [
    ('155168028', '1931502219567603456', 0.4643),
    ('30745962',  '5331803947790932224', 0.5521),
]:
    rv_nm = [n for n in zr.namelist() if sid in n][0]
    ph_nm = [n for n in zp.namelist() if sid in n][0]
    rv = pd.read_csv(zr.open(rv_nm))
    ph = pd.read_csv(zp.open(ph_nm))

    # 1. Refine exact inner eclipsing period P_in from Gaia EPOCH_PHOTOMETRY (2014-2020)!
    ok_p = ph['g_obs_time'].notna() & ph['g_flux'].notna() & (ph['g_flux'] > 0)
    tp = ph['g_obs_time'][ok_p].values + (2455197.5 - 2457000.0)  # approx BTJD (TCB->TDB < 70s, fine for initial P_in)
    fp = ph['g_flux'][ok_p].values
    fp = fp / np.median(fp)
    # Fine 2-harmonic scan around p_nom (since contact/W UMa curves are strong in 2*f_in!)
    f_grid = np.linspace(1.0/p_nom - 0.003, 1.0/p_nom + 0.003, 24001)
    best_p, best_rss = p_nom, 1e99
    for f0 in f_grid[::20]:
        ang = 2*np.pi * f0 * (tp - tp.mean())
        X = np.c_[np.ones_like(tp), np.cos(ang), np.sin(ang), np.cos(2*ang), np.sin(2*ang)]
        q = np.linalg.lstsq(X, fp, rcond=None)[0]
        rss = np.sum((fp - X@q)**2)
        if rss < best_rss:
            best_rss, best_f = rss, f0
    for f0 in np.linspace(best_f - 0.0002, best_f + 0.0002, 4001):
        ang = 2*np.pi * f0 * (tp - tp.mean())
        X = np.c_[np.ones_like(tp), np.cos(ang), np.sin(ang), np.cos(2*ang), np.sin(2*ang)]
        q = np.linalg.lstsq(X, fp, rcond=None)[0]
        rss = np.sum((fp - X@q)**2)
        if rss < best_rss:
            best_rss, best_f = rss, f0
    P_in = 1.0 / best_f
    # Find primary minimum epoch T0_in in Gaia photometry
    grid_ph = np.linspace(0, 1, 1000, endpoint=False)
    ang0 = 2*np.pi * grid_ph
    ang_d = 2*np.pi * (tp / P_in)
    Xd = np.c_[np.ones_like(tp), np.cos(ang_d), np.sin(ang_d), np.cos(2*ang_d), np.sin(2*ang_d), np.cos(3*ang_d), np.sin(3*ang_d), np.cos(4*ang_d), np.sin(4*ang_d)]
    qd = np.linalg.lstsq(Xd, fp, rcond=None)[0]
    Xg = np.c_[np.ones_like(grid_ph), np.cos(ang0), np.sin(ang0), np.cos(2*ang0), np.sin(2*ang0), np.cos(3*ang0), np.sin(3*ang0), np.cos(4*ang0), np.sin(4*ang0)]
    fg = Xg @ qd
    ph_min = grid_ph[np.argmin(fg)]
    T0_in = (round(2000.0 / P_in) + ph_min) * P_in
    depth_g = 1.0 - fg.min()

    # 2. Load valid Gaia per-visit RVs (obs_time_rv is already in days since JD 2455197.5; obs_time_bary_corr is in nanoseconds!)
    ok_r = rv['radial_velocity'].notna() & (rv['rv_validity_flag'].astype(str).str.lower() == 'true')
    rv_v = rv[ok_r].sort_values('obs_time_rv').copy()
    tr = rv_v['obs_time_rv'].values - 1802.5 + rv_v['obs_time_bary_corr'].fillna(0.0).values / 86400e9
    vr = rv_v['radial_velocity'].values
    er = rv_v['radial_velocity_error'].values
    vb = rv_v['vbroad'].values

    print(f"\n==================== TIC {tic} (Gaia {sid}) ====================")
    print(f"Gaia Photometry: N={len(tp)}, refined P_in = {P_in:.8f} d, T0_in = {T0_in:.5f} BTJD, G wave depth = {depth_g*100:.1f}%")
    print(f"Gaia RVs: N_valid = {len(tr)} (total rows {len(rv)}), span = {tr.max()-tr.min():.1f} d, median err = {np.median(er):.2f} km/s, median vbroad = {np.nanmedian(vb):.1f} km/s, raw RV ptp = {np.ptp(vr):.1f} km/s, std = {np.std(vr):.2f} km/s")

    # Fit pure inner-pair harmonics (m=1, 2) ONLY vs constant vs outer period scan!
    ph_in = 2*np.pi * (tr - T0_in) / P_in
    X_const = np.ones((len(tr), 1))
    X_in1 = np.c_[np.ones_like(tr), np.sin(ph_in), np.cos(ph_in)]
    X_in2 = np.c_[X_in1, np.sin(2*ph_in), np.cos(2*ph_in)]

    def fit_lin(X, y, s):
        W = 1.0 / s
        Xw = X * W[:, None]; yw = y * W
        b = np.linalg.lstsq(Xw, yw, rcond=None)[0]
        r = yw - Xw @ b
        return b, float(r @ r)

    b0, c0 = fit_lin(X_const, vr, er)
    b1, c1 = fit_lin(X_in1, vr, er)
    b2, c2 = fit_lin(X_in2, vr, er)
    print(f"Chi2 (formal err): constant = {c0:.1f} | +inner 1-harm = {c1:.1f} (K_in = {np.hypot(b1[1],b1[2]):.2f} km/s) | +inner 2-harm = {c2:.1f}")

    # Blind outer period scan P_out in [80, 3000] d JOINTLY with inner harmonics (X_in1)!
    P_grid = np.geomspace(80.0, 3000.0, 4000)
    chi_scan = np.empty(len(P_grid))
    for i, Po in enumerate(P_grid):
        wo = 2*np.pi * (tr - 2000.0) / Po
        Xo = np.c_[X_in1, np.sin(wo), np.cos(wo), np.sin(2*wo), np.cos(2*wo)]
        _, chi_scan[i] = fit_lin(Xo, vr, er)

    idx_best = int(np.argmin(chi_scan))
    P_best_grid = P_grid[idx_best]
    # Also find top 3 distinct peaks (>12% apart in P)
    peaks = []
    for idx in np.argsort(chi_scan):
        p_cand = P_grid[idx]
        if all(abs(math.log(p_cand / pk[0])) > 0.12 for pk in peaks):
            peaks.append((p_cand, chi_scan[idx]))
        if len(peaks) >= 4: break
    print("Top 4 outer RV period peaks (joint with inner 1-harm):", [(round(p, 1), round(c1 - c, 1)) for p, c in peaks])

    # Full eccentric Keplerian outer orbit + inner 1-harm fit with empirical jitter sj!
    # Grid search over (P, e, Tp_phase) around top peak
    best_kep = None
    for Po in np.linspace(P_best_grid * 0.88, P_best_grid * 1.12, 61):
        for eo in np.linspace(0.0, 0.75, 16):
            for kph in range(16):
                Tp = 2000.0 + (kph / 16.0) * Po
                E = kep_E(2*np.pi * (tr - Tp) / Po, eo)
                d = 1.0 - eo * np.cos(E)
                vx, vy = -np.sin(E) / d, math.sqrt(1.0 - eo*eo) * np.cos(E) / d
                Xk = np.c_[X_in1, vx, vy]
                bk, ck = fit_lin(Xk, vr, er)
                if best_kep is None or ck < best_kep[0]:
                    best_kep = (ck, Po, eo, Tp, bk, Xk)
    ck, Po, eo, Tp, bk, Xk = best_kep
    # Calibrate empirical jitter sj so reduced chi2 of joint Keplerian + inner = 1.0!
    dof = len(tr) - 8
    raw_res = vr - Xk @ bk
    sj = 0.0
    for j_try in np.linspace(0.0, 50.0, 5001):
        if np.sum(raw_res**2 / (er**2 + j_try**2)) <= dof:
            sj = j_try; break
    se_eff = np.hypot(er, sj)
    _, c_null_j = fit_lin(X_in1, vr, se_eff)
    bk_j, c_kep_j = fit_lin(Xk, vr, se_eff)
    K_out = math.hypot(bk_j[3], bk_j[4])
    w_out = math.degrees(math.atan2(bk_j[3], bk_j[4])) % 360.0  # note: v_los = K*(cos(w+nu)+e cos w) = K*(-sin E sin w + sqrt(1-e^2) cos E cos w)/(1-e cos E) -> vx=-sinE/d has coeff K sin w, vy=sqrt(1-e^2)cosE/d has coeff K cos w!
    K_in_j = math.hypot(bk_j[1], bk_j[2])
    print(f"Best Keplerian + inner: P_out = {Po:.2f} d, e = {eo:.3f}, Tp = {Tp:.1f} BTJD, w_RV = {w_out:.1f} deg, K_out = {K_out:.2f} km/s, K_in = {K_in_j:.2f} km/s")
    print(f"  Empirical jitter sj = {sj:.2f} km/s -> chi2_inner_only = {c_null_j:.1f}, chi2_joint = {c_kep_j:.1f}, Delta_chi2 = {c_null_j - c_kep_j:.1f} (for {dof} dof)")

    # 3. ALIAS INJECTION TEST (1,000 pure inner-binary synthetic curves at K_in=100 km/s + 2nd harmonic 30 km/s, evaluated at EXACT timestamps tr!)
    rng = np.random.default_rng(123)
    alias_hits = 0
    # Test what happens if true P_in differs slightly (e.g. by +-0.0001 d or half/double period) without fitting that exact P_in!
    for _ in range(500):
        dp = rng.normal(0, 2e-5)
        ph_true = 2*np.pi * (tr - T0_in) / (P_in + dp) + rng.uniform(0, 2*np.pi)
        v_syn = 80.0 * np.sin(ph_true) + 20.0 * np.cos(2*ph_true) + se_eff * rng.standard_normal(len(tr))
        # Fit with nominal X_in1 + outer Po
        _, cn_s = fit_lin(X_in1, v_syn, se_eff)
        _, ck_s = fit_lin(Xk, v_syn, se_eff)
        if (cn_s - ck_s) >= (c_null_j - c_kep_j):
            alias_hits += 1

    # 4. 500-SHUFFLE TEST (shuffling vr residuals after removing inner orbit!)
    v_in_sub = vr - X_in1 @ fit_lin(X_in1, vr, se_eff)[0]
    shuf_max_dchi2 = []
    P_coarse = np.geomspace(80.0, 3000.0, 400)
    for _ in range(500):
        perm = rng.permutation(len(tr))
        vs = v_in_sub[perm]
        es_p = se_eff[perm]
        _, c0s = fit_lin(X_const, vs, es_p)
        best_cs = c0s
        for Pc in P_coarse:
            wc = 2*np.pi*(tr - 2000.0)/Pc
            Xc = np.c_[X_const, np.sin(wc), np.cos(wc), np.sin(2*wc), np.cos(2*wc)]
            _, cs = fit_lin(Xc, vs, es_p)
            if cs < best_cs: best_cs = cs
        shuf_max_dchi2.append(c0s - best_cs)
    shuf_max_dchi2 = np.array(shuf_max_dchi2)
    obs_2harm_dchi2 = c_null_j - min(fit_lin(np.c_[X_in1, np.sin(2*np.pi*(tr-2000)/Pc), np.cos(2*np.pi*(tr-2000)/Pc), np.sin(4*np.pi*(tr-2000)/Pc), np.cos(4*np.pi*(tr-2000)/Pc)], vr, se_eff)[1] for Pc in P_coarse)
    print(f"  Alias injection hits >= obs: {alias_hits}/500 | 500-shuffle blind scan (80-3000d): obs dchi2={obs_2harm_dchi2:.1f}, max shuf={shuf_max_dchi2.max():.1f}, count>=obs: {(shuf_max_dchi2 >= obs_2harm_dchi2).sum()}/500")
