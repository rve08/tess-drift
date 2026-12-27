"""Gaia-orbit vs TESS-clock comparison and orbit fakes for 71-ds2-a."""
from __future__ import annotations
import glob, json, os, sys
import numpy as np
import pandas as pd
import kte_lib as L
import kte_clock as C
from who_ltte import true_anomaly

SH = 'teams/deepseek2/kill_the_eight_shifts.csv'
CQ = 'teams/deepseek2/kill_the_eight_clock_quad.csv'
CL = 'teams/deepseek2/kill_the_eight_clock.csv'
GAIA = 'teams/deepseek2/cache/kill_the_eight/gaia'
CLAIMED = {'207496306': 112.67, '141621375': 122.53, '331549024': 140.01,
           '144767136': 84.68, '137752520': 131.49, '365680941': 101.54,
           '462488564': 125.37, '264218477': 109.27, '307047854': 96.45,
           '267897033': 136.63}
TICS = list(CLAIMED)


def load_gaia():
    g = pd.read_csv(f'{GAIA}/gaia_rows.csv')
    g['source_id'] = g['source_id'].astype('int64')
    return g, None


def pick_orbit(g, sid, claimed):
    gg = g[g.source_id == int(sid)].copy()
    if len(gg) == 0:
        return None
    gg['rel'] = abs(gg.period - claimed) / claimed
    r = gg.sort_values('rel').iloc[0]
    return r


def pred_curve(row, ref_epoch, chunks):
    P = float(row.period); e = float(row.eccentricity); om = np.deg2rad(float(row.arg_periastron))
    tp = float(row.t_periastron)
    refjd = 2451545.0 + (float(ref_epoch) - 2000.0) * 365.25
    out = np.empty(len(chunks))
    a_mas = row.get('semi_major_axis', np.nan) if hasattr(row, 'get') else np.nan
    plx = row.get('parallax', np.nan) if hasattr(row, 'get') else np.nan
    inc = row.get('inclination', np.nan) if hasattr(row, 'get') else np.nan
    K = row.get('semi_amplitude_primary', np.nan) if hasattr(row, 'get') else np.nan
    astrometric = np.isfinite(a_mas) and np.isfinite(plx) and np.isfinite(inc) and float(plx) > 0
    if astrometric:
        a = float(a_mas) / float(plx)
        sini = np.sin(np.deg2rad(float(inc)))
        scale = a * sini * 499.004784  # seconds
    else:
        # SB1 only: K (km/s) gives a*sin(i) through K = 2 pi a sin i / (P sqrt(1-e^2))
        scale = float(K) * P * 86400.0 / (2 * np.pi * 299792.458)  # seconds
    fac = (1 - e * e) ** 1.5 if not astrometric else (1 - e * e)
    for i, tw in enumerate(chunks):
        t = tw + 2457000.0 - refjd
        nu = true_anomaly(t, P, e, tp)
        shape = fac / (1 + e * np.cos(nu)) * np.sin(nu + om)
        if astrometric:
            shape = shape * 1.0
        out[i] = float(np.mean(shape)) * scale
    return out


def fit_pred(df, pred, deg=2):
    df = df.reset_index(drop=True)
    feats = [f for f in C.FEATS if (df.feature == f).any()]
    y = df.delta_s.to_numpy(float); sig = df.err_s.to_numpy(float)
    sw = 1.0 / sig
    Xn, t0, dt = C.build_null(df, feats, deg=deg)
    Xw = Xn * sw[:, None]
    Q, _ = np.linalg.qr(Xw)
    yw = y * sw
    z = np.asarray(pred, float) * sw
    zperp = z - Q @ (Q.T @ z)
    zz = float(zperp @ zperp)
    if zz <= 1e-30:
        return None
    s = float(zperp @ yw / zz)
    resid = yw - Q @ (Q.T @ yw) - zperp * s
    chi2 = float(resid @ resid)
    chi2_null = float(yw @ yw - (Q.T @ yw) @ (Q.T @ yw))
    dof = len(y) - Xw.shape[1] - 1
    s_err_nom = float(1.0 / np.sqrt(zz))
    return dict(s=s, s_err_nom=s_err_nom,
                s_err_scaled=s_err_nom * np.sqrt(max(chi2 / max(dof, 1), 1e-30)),
                chi2=chi2, chi2_null=chi2_null, dchi2=chi2_null - chi2,
                dof=int(dof), n=int(len(y)))


def free_sin_at(df, chunks, P, deg=2):
    """Free sinusoid fit at fixed P (no Gaia phase used); returns dchi2, A,B and phase."""
    df = df.reset_index(drop=True)
    feats = [f for f in C.FEATS if (df.feature == f).any()]
    y = df.delta_s.to_numpy(float); sig = df.err_s.to_numpy(float); sw = 1.0 / sig
    Xn, t0, dt = C.build_null(df, feats, deg=deg)
    Q, _ = np.linalg.qr(Xn * sw[:, None])
    yw = y * sw
    Cc, Ss = C.wave_cols(chunks, P)
    G = np.column_stack([Cc, Ss]) * sw[:, None]
    G = G - Q @ (Q.T @ G)
    coef, *_ = np.linalg.lstsq(G, yw, rcond=None)
    resid = yw - Q @ (Q.T @ yw) - G @ coef
    chi2 = float(resid @ resid)
    chi2_null = float(yw @ yw - (Q.T @ yw) @ (Q.T @ yw))
    return dict(A=float(coef[0]), B=float(coef[1]), amp=float(np.hypot(*coef)),
                dchi2=chi2_null - chi2, chi2=chi2, chi2_null=chi2_null,
                phase_deg=float(np.degrees(np.arctan2(coef[1], coef[0]))))


def fake_ctx(df, deg=2):
    df = df.reset_index(drop=True)
    feats = [f for f in C.FEATS if (df.feature == f).any()]
    y = df.delta_s.to_numpy(float); sw = 1.0 / df.err_s.to_numpy(float)
    Xn, t0, dt = C.build_null(df, feats, deg=deg)
    Q, _ = np.linalg.qr(Xn * sw[:, None])
    return Q, y * sw, sw


def fake_dchi2_ctx(ctx, chunks, row, ref_epoch):
    Q, yw, sw = ctx
    pred = pred_curve(row, ref_epoch, chunks)
    z = pred * sw
    zperp = z - Q @ (Q.T @ z)
    zz = float(zperp @ zperp)
    if zz <= 1e-30:
        return 0.0
    return float((zperp @ yw) ** 2 / zz)


def load_shifts():
    s = pd.read_csv(SH, dtype={'tic': str})
    return s


def get_alt_for(tics=None):
    """Load the ALT shifts measured with the corresponding period fields."""
    s = pd.read_csv(SH, dtype={'tic': str})
    return s[s.flux == 'ALT_FLUX']


if __name__ == '__main__':
    g, src = load_gaia()
    shifts = load_shifts()
    cq = pd.read_csv(CQ, dtype={'tic': str}).set_index('tic')
    cl = pd.read_csv(CL, dtype={'tic': str}).set_index('tic')
    if os.path.exists('teams/deepseek2/kill_the_eight_fakes.csv'):
        fakes = pd.read_csv('teams/deepseek2/kill_the_eight_fakes.csv')
    else:
        fakes = pd.DataFrame()
    out = []
    for tic in TICS:
        sid = str(L.META[L.META.tic == tic].GAIA.iloc[0])
        claimed = CLAIMED[tic]
        row = pick_orbit(g, sid, claimed)
        if row is None:
            print(tic, 'NO GAIA NSS ROW'); continue
        ref_epoch = 2017.5
        # SAP shifts / chunks
        ds = shifts[(shifts.tic.astype(str) == tic) & (shifts.flux == 'SAP_FLUX')].reset_index(drop=True)
        P_in = float(ds.P_in.iloc[0])
        chunks = C.chunk_times(tic, 'SAP_FLUX', ds, P_in)
        assert all(len(tw) == int(ds.n.iloc[i]) for i, tw in enumerate(chunks))
        pred = pred_curve(row, ref_epoch, chunks)
        f_quad = fit_pred(ds, pred, deg=2)
        f_lin = fit_pred(ds, pred, deg=1)
        fs = free_sin_at(ds, chunks, float(row.period), deg=2)
        # CONTRAST: predicted sinusoid projection at Pgaia
        feats = [f for f in C.FEATS if (ds.feature == f).any()]
        Xn, t0, dt = C.build_null(ds, feats, deg=2)
        Cc, Ss = C.wave_cols(chunks, float(row.period))
        G = np.column_stack([Xn, Cc, Ss])
        sw = 1.0 / ds.err_s.to_numpy(float)
        yw = ds.delta_s.to_numpy(float) * sw
        cc = np.linalg.lstsq(G * sw[:, None], pred * sw, rcond=None)[0]
        Ap, Bp = cc[-2], cc[-1]
        ang = np.degrees(np.arctan2(fs['A'] * Bp - fs['B'] * Ap, fs['A'] * Ap + fs['B'] * Bp))
        # per-feature Gaia scale
        feat_s = {}
        for ft in C.FEATS:
            sub = ds[ds.feature == ft].reset_index(drop=True)
            if len(sub) > 6:
                pp = pred[(ds.feature == ft).to_numpy()]
                ff = fit_pred(sub, pp, deg=2)
                if ff:
                    feat_s[ft] = ff['s']
        # ALT shifts
        da = shifts[(shifts.tic.astype(str) == tic) & (shifts.flux == 'ALT_FLUX')].reset_index(drop=True)
        alt = None
        if len(da) > 6:
            chunks_a = C.chunk_times(tic, 'ALT_FLUX', da, float(da.P_in.iloc[0]))
            preda = pred_curve(row, ref_epoch, chunks_a)
            alt = fit_pred(da, preda, deg=2)
        # fakes
        fk_d = {}
        if len(fakes):
            # other nine + 100 random; skip the real one
            for deg, tag in [(2, 'quad'), (1, 'lin')]:
                ctx = fake_ctx(ds, deg=deg)
                vals = []
                # other nine orbits
                for tic2 in TICS:
                    if tic2 == tic: continue
                    sid2 = str(L.META[L.META.tic == tic2].GAIA.iloc[0])
                    r2 = pick_orbit(g, sid2, CLAIMED[tic2])
                    if r2 is not None:
                        vals.append(fake_dchi2_ctx(ctx, chunks, r2, ref_epoch))
                ffake = fakes[fakes.source_id.astype(str) != sid]
                for _, rk in ffake.iterrows():
                    try:
                        vals.append(fake_dchi2_ctx(ctx, chunks, rk, ref_epoch))
                    except Exception:
                        pass
                vals = np.array([v for v in vals if np.isfinite(v)])
                dreal = f_quad['dchi2'] if deg == 2 else f_lin['dchi2']
                fk_d[tag] = dict(nfake=int(len(vals)),
                                 p_fake=float((1 + (vals >= dreal - 1e-12).sum()) / (1 + len(vals))),
                                 n_ge=int((vals >= dreal - 1e-12).sum()),
                                 fake_med=float(np.median(vals)) if len(vals) else np.nan,
                                 fake_p95=float(np.percentile(vals, 95)) if len(vals) else np.nan,
                                 fake_max=float(vals.max()) if len(vals) else np.nan,
                                 rank_ge=int((vals >= dreal - 1e-12).sum()))
        sm = pd.to_numeric(row['semi_major_axis'], errors='coerce')
        plx = pd.to_numeric(row['parallax'], errors='coerce')
        incv = pd.to_numeric(row['inclination'], errors='coerce')
        Kv = pd.to_numeric(row['semi_amplitude_primary'], errors='coerce')
        if np.isfinite(sm) and np.isfinite(plx) and np.isfinite(incv) and plx > 0 and sm > 0:
            a_AU = float(sm / plx)
            amp_g = float(499.004784 * a_AU * np.sin(np.deg2rad(incv)))
        else:
            a_AU = np.nan
            amp_g = float(np.ptp(pred) / 2)
        rec = dict(tic=tic, gaia_id=sid, claimed=claimed,
                   P_gaia=float(row.period), P_gaia_err=float(row.period_error),
                   e=float(row.eccentricity), inc=float(incv),
                   omega=float(row.arg_periastron), tp=float(row.t_periastron),
                   a_mas=float(sm), parallax=float(plx),
                   a_AU=a_AU,
                   amp_gaia_s=amp_g,
                   amp_pred_obs=float(np.ptp(pred) / 2),
                   K=(float(Kv) if np.isfinite(Kv) else np.nan),
                   sig=float(row.significance), gof=float(row.gof),
                   solution_type=str(row.solution_type), subtype=str(row.get('subtype', '')),
                   flags=str(row.flags),
                   P_clock_lin=float(cl.loc[tic, 'P_clock']), p_clock_lin=float(cl.loc[tic, 'p_clock']),
                   P_clock_quad=float(cq.loc[tic, 'P_clock']), p_clock_quad=float(cq.loc[tic, 'p_clock']),
                   gain_quad=float(cq.loc[tic, 'gain']),
                   s_quad=f_quad['s'], s_quad_err_nom=f_quad['s_err_nom'],
                   s_quad_err_scaled=f_quad['s_err_scaled'],
                   dchi2_quad=f_quad['dchi2'], chi2_null_quad=f_quad['chi2_null'],
                   s_lin=f_lin['s'], s_lin_err_nom=f_lin['s_err_nom'],
                   dchi2_lin=f_lin['dchi2'],
                   free_dchi2_at_Pgaia=fs['dchi2'], free_amp=fs['amp'],
                   free_phase_deg=fs['phase_deg'], pred_phase_deg=float(np.degrees(np.arctan2(Bp, Ap))),
                   phase_diff_deg=float(ang),
                   s_alt=(alt['s'] if alt else np.nan),
                   s_alt_err_nom=(alt['s_err_nom'] if alt else np.nan),
                   dchi2_alt=(alt['dchi2'] if alt else np.nan),
                   features_s={'pri': None, 'sec': None, 'top1': None, 'top2': None})
        rec.update({f's_{k}': v for k, v in feat_s.items()})
        rec.update({'p_fake_quad': fk_d.get('quad', {}).get('p_fake', np.nan),
                    'n_ge_quad': fk_d.get('quad', {}).get('n_ge', np.nan),
                    'fake_med_quad': fk_d.get('quad', {}).get('fake_med', np.nan),
                    'fake_max_quad': fk_d.get('quad', {}).get('fake_max', np.nan),
                    'p_fake_lin': fk_d.get('lin', {}).get('p_fake', np.nan),
                    'n_ge_lin': fk_d.get('lin', {}).get('n_ge', np.nan)})
        rec.pop('features_s')
        out.append(rec)
        print(tic, 'P_gaia', round(float(row.period), 2), 's_quad', round(f_quad['s'], 3),
              '+-', round(f_quad['s_err_nom'], 3), 'dchi2', round(f_quad['dchi2'], 0),
              'p_fake', fk_d.get('quad', {}).get('p_fake'), 'phase', round(ang, 1),
              'feats', {k: round(v, 2) for k, v in feat_s.items()},
              'alt s', round(alt['s'], 2) if alt else None, flush=True)
        pd.DataFrame(out).to_csv('teams/deepseek2/kill_the_eight_results.csv', index=False)
    print('saved results')
