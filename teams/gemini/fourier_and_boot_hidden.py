import io, csv, json, math, zipfile
import numpy as np, pandas as pd

OUT = 'teams/gemini/cache/hidden'
C_KMS = 299792.458
C_AU_S, AU_KMS = 499.004784, 149597870.7 / 86400.0
zr = zipfile.ZipFile(f'{OUT}/EPOCH_PARAMETERS_RVS_SINGLE.zip')
zs = zipfile.ZipFile(f'{OUT}/EPOCH_SPECTRUM_RVS.zip')
summ = json.load(open('teams/gemini/hidden_stars_summary.json'))

def kep_E(M, e):
    M = np.mod(M, 2*np.pi); E = M + e*np.sin(M)
    for _ in range(35): E -= (E - e*np.sin(E) - M)/(1 - e*np.cos(E))
    return E

# High-frequency Fourier Doppler measurement of the narrow third star in EPOCH_SPECTRUM_RVS!
N_GRID = 1024
L0, L1 = math.log(846.4), math.log(869.4)
X_LOG = np.linspace(L0, L1, N_GRID, endpoint=False)
WL = np.exp(X_LOG)
V_SPAN = (L1 - L0) * C_KMS

for tic, sid, Po_nom in [('155168028','1931502219567603456', 628.0), ('30745962','5331803947790932224', 505.0)]:
    rv_nm = [n for n in zr.namelist() if sid in n][0]
    rv = pd.read_csv(zr.open(rv_nm))
    rv_map = {}
    for _, r in rv.iterrows():
        if pd.notna(r['obs_time_rv']) and str(r['rv_validity_flag']).lower() == 'true':
            t_b = float(r['obs_time_rv']) - 1802.5 + (float(r['obs_time_bary_corr']) if pd.notna(r['obs_time_bary_corr']) else 0.0)/86400e9
            bcorr = float(r['rad_vel_bary_corr']) if pd.notna(r['rad_vel_bary_corr']) else 0.0
            rv_map[str(r['transit_id'])] = (t_b, float(r['radial_velocity']), bcorr)

    # Check whether EPOCH_SPECTRUM_RVS wavelengths are already barycentric-corrected or spacecraft-frame!
    spec_rows = []
    tap = np.ones(N_GRID); ed = 36; r_t = 0.5 - 0.5*np.cos(np.pi*(np.arange(ed)+0.5)/ed); tap[:ed] = r_t; tap[-ed:] = r_t[::-1]
    for nm in zs.namelist():
        if f'_{sid}-' not in nm: continue
        tid = nm.split('-')[-1].replace('.csv','')
        if tid not in rv_map: continue
        t_b, v_cat, bcorr = rv_map[tid]
        sp = pd.read_csv(zs.open(nm))
        ok = sp['flux'].notna() & (sp['flux'] > 0) & sp['flux_error'].notna() & (sp['flux_error'] > 0)
        if ok.sum() < 600: continue
        fl = np.interp(WL, sp['wavelength'][ok].values, sp['flux'][ok].values)
        er = np.interp(WL, sp['wavelength'][ok].values, sp['flux_error'][ok].values)
        # Continuum normalize
        c_p = np.polyfit(X_LOG - X_LOG.mean(), fl, 2)
        cont = np.polyval(c_p, X_LOG - X_LOG.mean())
        y = (fl / cont - 1.0) * tap
        sig = float(np.median(er / cont))
        spec_rows.append((t_b, v_cat, bcorr, np.fft.rfft(y), sig))

    t_s = np.array([x[0] for x in spec_rows])
    v_c = np.array([x[1] for x in spec_rows])
    bc  = np.array([x[2] for x in spec_rows])
    F_s = np.array([x[3] for x in spec_rows])
    sg  = np.array([x[4] for x in spec_rows])

    # Test Fourier shift v(t) = v0 + K_3 * u(t) (both with and without +bc to verify wavelength frame!)
    # Use high-s modes s in [40, 260] where broad >100 km/s W UMa binary vanishes!
    s_lo, s_hi = 40, 260
    f_idx = np.arange(s_lo, s_hi)
    F_hi = F_s[:, s_lo:s_hi]
    w_s = 2.0 / (N_GRID * sg**2)

    # Unit velocity shape from clean Keplerian fit
    eo = 0.11 if tic == '155168028' else 0.06
    # Quick phase scan for circular/low-e unit curve u_rv(t) on v_c
    best_u = None
    for P_try in np.linspace(Po_nom*0.97, Po_nom*1.03, 25):
        ang = 2*np.pi*(t_s - 2200.0)/P_try
        Xu = np.c_[np.ones_like(t_s), np.cos(ang), np.sin(ang)]
        bu = np.linalg.lstsq(Xu, v_c, rcond=None)[0]
        ru = np.sum((v_c - Xu@bu)**2)
        if best_u is None or ru < best_u[0]:
            K0 = math.hypot(bu[1], bu[2])
            best_u = (ru, P_try, K0, (bu[1]*np.cos(ang) + bu[2]*np.sin(ang))/K0)
    _, P_sp, K_cat_circ, u_shape = best_u

    for add_bc, flab in [(0.0, 'wavelengths already barycentric'), (1.0, 'wavelengths + rad_vel_bary_corr')]:
        best_K = None
        for K_try in np.linspace(0.0, 40.0, 161):
            vel = K_try * u_shape - add_bc * bc
            # Shift each spectrum back to third-star rest frame: multiply by exp(+2j*pi*vel*f/V_SPAN)
            sh = np.exp(2j * np.pi * vel[:, None] * f_idx[None, :] / V_SPAN)
            stack = (w_s[:, None] * sh * F_hi).sum(axis=0)
            power = float((np.abs(stack)**2).sum() / w_s.sum())
            if best_K is None or power > best_K[0]:
                best_K = (power, K_try)
        p0_val = float((np.abs((w_s[:, None] * np.exp(-2j*np.pi*add_bc*bc[:,None]*f_idx[None,:]/V_SPAN) * F_hi).sum(axis=0))**2).sum() / w_s.sum())
        print(f"TIC {tic} [{flab}]: P={P_sp:.1f}d, catalog circ K={K_cat_circ:.2f} km/s -> High-freq Fourier (s=40..260, W UMa filtered out!) best K_3 = {best_K[1]:.2f} km/s (chi2 drop = {best_K[0] - p0_val:.1f}!)")
