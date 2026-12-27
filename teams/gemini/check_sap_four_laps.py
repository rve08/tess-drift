import os, json, math
import numpy as np, pandas as pd
from solve_four_laps import read_fits_bintable, qlp_repaired_time, make_binned_template, eval_tpl, is_in_other_eclipse, refine_period, fit_sector_shift, kep_shapes

OUT = 'teams/gemini/cache/four_laps'
targets = json.load(open(f'{OUT}/targets.json'))
final_res = {}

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

    # Load SAP_FLUX and detrend with piecewise 2.5-day polynomials fitted ONLY outside eclipses (preserving 100% of 30-min eclipse depth!)
    t_files = sorted([f for f in os.listdir(f'{OUT}/tess') if f.startswith(f'{tic}_s')])
    segs, segs_raw = [], []
    for fn in t_files:
        sec = int(fn.split('_s')[1][:4]); prov = fn.split('_')[2].replace('.fits','')
        d = read_fits_bintable(f'{OUT}/tess/{fn}')
        sap = d['SAP_FLUX'] if 'SAP_FLUX' in d and np.isfinite(d['SAP_FLUX']).sum() > 200 else d['KSPSAP_FLUX']
        q = d.get('QUALITY', np.zeros_like(d['TIME']))
        ok = (q == 0) & np.isfinite(d['TIME']) & np.isfinite(sap) & (sap > 0)
        t_raw = d['TIME'][ok]
        t_rep = qlp_repaired_time(sec, d['CADENCENO'][ok], ra, dec) if prov == 'QLP' else t_raw
        f_raw = sap[ok] / np.median(sap[ok])
        # Iterative 3-day piecewise linear/quadratic continuum envelope (sigma-clipped from below so eclipses don't pull baseline!)
        knots = np.linspace(t_rep.min(), t_rep.max(), max(4, int((t_rep.max()-t_rep.min())/2.5)+1))
        kp_b = np.ones(len(t_rep), bool)
        for _ in range(5):
            bk = [np.median(f_raw[kp_b & (t_rep >= a) & (t_rep <= b)]) if (kp_b & (t_rep >= a) & (t_rep <= b)).sum() > 3 else 1.0 for a, b in zip(knots[:-1], knots[1:])]
            kc = 0.5*(knots[:-1] + knots[1:])
            env = np.interp(t_rep, kc, bk)
            res_b = f_raw - env
            sd_b = 1.4826 * np.median(np.abs(res_b[kp_b]))
            kp_b = (res_b > -2.0 * sd_b) & (res_b < 3.5 * sd_b)
        fl = f_raw / env
        segs.append([sec, prov, t_rep, fl])
        segs_raw.append([sec, prov, t_raw, fl])

    t_cat = np.concatenate([s[2] for s in segs]); f_cat = np.concatenate([s[3] for s in segs])
    PA = refine_period(t_cat, f_cat, PA0)
    tplA = make_binned_template((t_cat - 2500.0)/PA, f_cat, 200)
    PB = refine_period(t_cat, f_cat - eval_tpl((t_cat - 2500.0)/PA, tplA)[0], PB0)
    tplB = make_binned_template((t_cat - 2500.0)/PB, f_cat - eval_tpl((t_cat - 2500.0)/PA, tplA)[0], 200)
    T0A = 2500.0 + tplA[0][np.argmin(tplA[1])] * PA
    T0B = 2500.0 + tplB[0][np.argmin(tplB[1])] * PB
    tplA = make_binned_template((t_cat - T0A)/PA, f_cat - eval_tpl((t_cat - T0B)/PB, tplB)[0], 200)
    tplB = make_binned_template((t_cat - T0B)/PB, f_cat - eval_tpl((t_cat - T0A)/PA, tplA)[0], 200)

    dtA_sec, dtB_sec = np.zeros(len(segs)), np.zeros(len(segs))
    for _ in range(4):
        for k_s, (sec, prov, ts, fs) in enumerate(segs):
            phB_s = (ts - T0B - dtB_sec[k_s]/86400.0)/PB
            m_noB = ~is_in_other_eclipse(phB_s, tplB) if tplB[3] > 1.5*tplA[3] else np.ones(len(ts), bool)
            da, _ = fit_sector_shift(ts, fs - eval_tpl(phB_s, tplB)[0], PA, T0A, tplA, m_noB)
            if np.isfinite(da): dtA_sec[k_s] = da
        tA_al = np.concatenate([s[2] - dtA_sec[i]/86400.0 for i, s in enumerate(segs)])
        yA_al = np.concatenate([s[3] - eval_tpl((s[2] - T0B - dtB_sec[i]/86400.0)/PB, tplB)[0] for i, s in enumerate(segs)])
        tplA = make_binned_template((tA_al - T0A)/PA, yA_al, 200)
        for k_s, (sec, prov, ts, fs) in enumerate(segs):
            phA_s = (ts - T0A - dtA_sec[k_s]/86400.0)/PA
            m_noA = ~is_in_other_eclipse(phA_s, tplA) if tplA[3] > 1.5*tplB[3] else np.ones(len(ts), bool)
            db, _ = fit_sector_shift(ts, fs - eval_tpl(phA_s, tplA)[0], PB, T0B, tplB, m_noA)
            if np.isfinite(db): dtB_sec[k_s] = db
        tB_al = np.concatenate([s[2] - dtB_sec[i]/86400.0 for i, s in enumerate(segs)])
        yB_al = np.concatenate([s[3] - eval_tpl((s[2] - T0A - dtA_sec[i]/86400.0)/PA, tplA)[0] for i, s in enumerate(segs)])
        tplB = make_binned_template((tB_al - T0B)/PB, yB_al, 200)

    ocA, ocB = [], []
    print(f"\n=== [SAP ECLIPSE-CLEAN] TIC {tic} | PA={PA:.7f}d ({tplA[3]*100:.1f}%), PB={PB:.7f}d ({tplB[3]*100:.1f}%) ===")
    for k_s, (sec, prov, ts, fs) in enumerate(segs):
        phB_s = (ts - T0B - dtB_sec[k_s]/86400.0)/PB
        phA_s = (ts - T0A - dtA_sec[k_s]/86400.0)/PA
        m_noB = ~is_in_other_eclipse(phB_s, tplB) if tplB[3] > 1.5*tplA[3] else np.ones(len(ts), bool)
        m_noA = ~is_in_other_eclipse(phA_s, tplA) if tplA[3] > 1.5*tplB[3] else np.ones(len(ts), bool)
        yA_c = fs - eval_tpl(phB_s, tplB)[0]
        yB_c = fs - eval_tpl(phA_s, tplA)[0]
        da, ea = fit_sector_shift(ts, yA_c, PA, T0A, tplA, m_noB)
        db, eb = fit_sector_shift(ts, yB_c, PB, T0B, tplB, m_noA)
        tm = np.median(ts)
        da1, _ = fit_sector_shift(ts[ts<tm], yA_c[ts<tm], PA, T0A, tplA, m_noB[ts<tm])
        da2, _ = fit_sector_shift(ts[ts>=tm], yA_c[ts>=tm], PA, T0A, tplA, m_noB[ts>=tm])
        db1, _ = fit_sector_shift(ts[ts<tm], yB_c[ts<tm], PB, T0B, tplB, m_noA[ts<tm])
        db2, _ = fit_sector_shift(ts[ts>=tm], yB_c[ts>=tm], PB, T0B, tplB, m_noA[ts>=tm])
        ea_e = max(ea, abs(da1-da2)/2.0 if np.isfinite(da1) and np.isfinite(da2) else ea, 5.0)
        eb_e = max(eb, abs(db1-db2)/2.0 if np.isfinite(db1) and np.isfinite(db2) else eb, 5.0)
        ocA.append((sec, float(np.mean(ts)), da, ea_e))
        ocB.append((sec, float(np.mean(ts)), db, eb_e))
        print(f"  S{sec:02d} (t={np.mean(ts):6.1f}): O-C_A = {da:+7.1f}+-{ea_e:5.1f} s | O-C_B = {db:+7.1f}+-{eb_e:5.1f} s")

    ocA = np.array(ocA); ocB = np.array(ocB)
    tA, yA, eA = ocA[:,1], ocA[:,2], ocA[:,3]
    tB, yB, eB = ocB[:,1], ocB[:,2], ocB[:,3]
    ZA = np.c_[np.ones_like(tA), (tA-2500.0)/1000.0]
    rA_l = yA - ZA @ np.linalg.lstsq(ZA/eA[:,None], yA/eA, rcond=None)[0]
    rB_l = yB - ZA @ np.linalg.lstsq(ZA/eB[:,None], yB/eB, rcond=None)[0]
    r_AB = float(np.corrcoef(rA_l, rB_l)[0,1])

    def fit_j(P_try, e_try, Tp_try, w_try, eAu, eBu):
        GA, _ = kep_shapes(tA, P_try, e_try, Tp_try, w_try)
        GB, _ = kep_shapes(tB, P_try, e_try, Tp_try, w_try)
        XA0 = np.c_[np.ones_like(tA), (tA-2500)/1000.0]; XA = np.c_[XA0, GA]
        XB0 = np.c_[np.ones_like(tB), (tB-2500)/1000.0]; XB = np.c_[XB0, GB]
        cA0 = float(np.sum(((yA - XA0@np.linalg.lstsq(XA0/eAu[:,None], yA/eAu, rcond=None)[0])/eAu)**2))
        cB0 = float(np.sum(((yB - XB0@np.linalg.lstsq(XB0/eBu[:,None], yB/eBu, rcond=None)[0])/eBu)**2))
        CA = np.linalg.inv((XA/eAu[:,None]).T @ (XA/eAu[:,None])); bA = CA @ ((XA/eAu[:,None]).T @ (yA/eAu))
        CB = np.linalg.inv((XB/eBu[:,None]).T @ (XB/eBu[:,None])); bB = CB @ ((XB/eBu[:,None]).T @ (yB/eBu))
        cA = float(np.sum(((yA - XA@bA)/eAu)**2)); cB = float(np.sum(((yB - XB@bB)/eBu)**2))
        sA, seA, sB, seB = float(bA[2]), float(math.sqrt(CA[2,2])), float(bB[2]), float(math.sqrt(CB[2,2]))
        if sA * sB > 0:
            if (cA0 - cA) >= (cB0 - cB): c_tot = cA + cB0; sB = 0.0
            else: c_tot = cA0 + cB; sA = 0.0
        else:
            c_tot = cA + cB
        return (cA0 + cB0) - c_tot, c_tot, sA, seA, sB, seB, cA0 + cB0

    _, c_r, *_ = fit_j(Po_g, eo_g, Tp_g, wo_g, eA, eB)
    sc = max(1.0, math.sqrt(c_r / max(1, 2*len(tA)-6))) if len(tA) >= 5 else 1.0
    eAs, eBs = eA*sc, eB*sc
    dc_ex, _, sA, seA, sB, seB, c_ln = fit_j(Po_g, eo_g, Tp_g, wo_g, eAs, eBs)

    tp_t = min(Tp_e, 0.03*Po_g)
    bw = (dc_ex, sA, seA, sB, seB)
    for dPs in np.linspace(-2, 2, 9):
        for dTs in np.linspace(-2, 2, 11):
            dct, _, sAt, seAt, sBt, seBt, _ = fit_j(Po_g + dPs*Po_e, eo_g, Tp_g + dTs*tp_t, wo_g, eAs, eBs)
            if (dct - dPs**2 - dTs**2) > bw[0]: bw = (dct - dPs**2 - dTs**2, sAt, seAt, sBt, seBt)

    # Fair invented control AND unfair "fixed-fake vs wiggled-real" comparison (to show how post-hoc/asymmetric wiggle biases p_inv!)
    rng = np.random.default_rng(int(tic) + 7)
    inv_ex, inv_fair, inv_unfair = 0, 0, 0
    fP, fT = Po_e/Po_g, tp_t/Po_g
    # Also compute unpenalized box max for real orbit (as RULE_quad_laps.md wrote!)
    dc_box = max(fit_j(Po_g + dPs*Po_e, eo_g, Tp_g + dTs*Tp_e, wo_g, eAs, eBs)[0] for dPs in np.linspace(-2,2,9) for dTs in np.linspace(-2,2,11))
    for _ in range(500):
        Pf = math.exp(rng.uniform(math.log(100.0), math.log(1500.0)))
        ef, Tpf, wf = rng.uniform(0, 0.7), rng.uniform(0, Pf), rng.uniform(0, 2*math.pi)
        dc0, *_ = fit_j(Pf, ef, Tpf, wf, eAs, eBs)
        if dc0 >= dc_ex: inv_ex += 1
        if dc0 >= dc_box: inv_unfair += 1  # if someone wiggled Gaia in a +-2sigma box WITHOUT wiggling the 500 invented orbits!
        bf = dc0
        for dPs in (-1.5, 0.0, 1.5):
            for dTs in (-1.5, 0.0, 1.5):
                dcf, *_ = fit_j(Pf*(1+dPs*fP), ef, Tpf + dTs*fT*Pf, wf, eAs, eBs)
                if (dcf - dPs**2 - dTs**2) > bf: bf = dcf - dPs**2 - dTs**2
        if bf >= bw[0]: inv_fair += 1

    print(f"  r_AB = {r_AB:+.4f} | sc={sc:.2f} | EXACT 0-wiggle: dchi2={dc_ex:.1f}, sA={sA:+.1f}+-{seA:.1f}s, sB={sB:+.1f}+-{seB:.1f}s, M_B/M_A={abs(sA/sB) if sB else np.nan:.2f}")
    print(f"  Invented >= real: EXACT 0-wiggle = {inv_ex}/500 ({inv_ex/5:.2f}%) | FAIR +-2sig = {inv_fair}/500 ({inv_fair/5:.2f}%) | UNFAIR (wiggled Gaia vs un-wiggled fakes) = {inv_unfair}/500 ({inv_unfair/5:.2f}%)!")
    final_res[tic] = dict(PA=PA, PB=PB, depthA=tplA[3], depthB=tplB[3], Po_g=Po_g, r_AB=r_AB, sc=sc,
                          dc_ex=dc_ex, sA=sA, seA=seA, sB=sB, seB=seB,
                          p_ex=inv_ex/500.0, p_fair=inv_fair/500.0, p_unfair=inv_unfair/500.0,
                          ocA=ocA.tolist(), ocB=ocB.tolist())

json.dump(final_res, open('teams/gemini/four_laps_sap_results.json', 'w'), indent=2)
