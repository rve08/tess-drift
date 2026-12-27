"""Extra diagnostics: gain at exact Gaia frequency; p_fake with all usable other orbits."""
import numpy as np
import pandas as pd
import kte_clock as C
import kte_compare as K

res = pd.read_csv('teams/deepseek2/kill_the_eight_results.csv', dtype={'tic': str}).set_index('tic')
cq = pd.read_csv('teams/deepseek2/kill_the_eight_clock_quad.csv', dtype={'tic': str}).set_index('tic')
shifts = pd.read_csv(K.SH, dtype={'tic': str})
g, _ = K.load_gaia()
fakes = pd.read_csv('teams/deepseek2/kill_the_eight_fakes.csv')
# all usable other orbits from the same public NSS cache
allorb = pd.read_parquet('teams/deepseek/cache/wrong_laps/nss_in_eb.parquet')
need = ['source_id', 'period', 'eccentricity', 't_periastron', 'arg_periastron', 'inclination', 'semi_major_axis', 'parallax', 'significance', 'solution_type']
a = allorb[need].copy()
for c in need[1:-1]:
    a[c] = pd.to_numeric(a[c], errors='coerce')
ours = set(K.L.META.GAIA.astype(str))
good = a[(a.period >= 20) & (a.period <= 300) & np.isfinite(a.eccentricity) & (a.eccentricity >= 0) &
         (a.eccentricity < 0.9) & np.isfinite(a.t_periastron) & np.isfinite(a.arg_periastron) &
         np.isfinite(a.inclination) & np.isfinite(a.semi_major_axis) & (a.semi_major_axis > 0) &
         np.isfinite(a.parallax) & (a.parallax > 0) & (~a.source_id.astype(str).isin(ours))]
good = good.sort_values('significance', ascending=False).drop_duplicates('source_id')
print('all usable fake orbits', len(good), flush=True)
out = []
for tic in K.TICS:
    df = shifts[(shifts.tic.astype(str) == tic) & (shifts.flux == 'SAP_FLUX')].reset_index(drop=True)
    y = df.delta_s.to_numpy(float); sw = 1.0 / df.err_s.to_numpy(float)
    feats = [f for f in C.FEATS if (df.feature == f).any()]
    Xn, t0, dt = C.build_null(df, feats, deg=2)
    Q, _ = np.linalg.qr(Xn * sw[:, None]); yw = y * sw
    chunks = C.chunk_times(tic, 'SAP_FLUX', df, float(df.P_in.iloc[0]))
    Pg = float(res.loc[tic, 'P_gaia'])
    Cc, Ss = C.wave_cols(chunks, Pg)
    G = np.column_stack([Cc, Ss]) * sw[:, None]
    G = G - Q @ (Q.T @ G)
    co, *_ = np.linalg.lstsq(G, yw, rcond=None)
    gain_g = float(np.sum((G @ co) ** 2))
    ratio = gain_g / float(cq.loc[tic, 'gain'])
    # full fake distribution
    ctx = K.fake_ctx(df, deg=2)
    vals = []
    for _, r in fakes.iterrows():
        if str(r.source_id) != str(K.L.META[K.L.META.tic == tic].GAIA.iloc[0]):
            vals.append(K.fake_dchi2_ctx(ctx, chunks, r, 2017.5))
    # other nine
    for tic2 in K.TICS:
        if tic2 == tic: continue
        sid2 = str(K.L.META[K.L.META.tic == tic2].GAIA.iloc[0])
        r2 = K.pick_orbit(g, sid2, K.CLAIMED[tic2])
        if r2 is not None:
            vals.append(K.fake_dchi2_ctx(ctx, chunks, r2, 2017.5))
    dreal = float(res.loc[tic, 'dchi2_quad'])
    vals = np.array([v for v in vals if np.isfinite(v)])
    # more orbits (all good, deterministic subset of 600)
    rng = np.random.default_rng(7)
    sub = good.iloc[np.sort(rng.choice(len(good), size=min(400, len(good)), replace=False))]
    vals2 = []
    for _, r in sub.iterrows():
        vals2.append(K.fake_dchi2_ctx(ctx, chunks, r, 2017.5))
    vals2 = np.array(vals2)
    rec = dict(tic=tic, gain_gaia_exact=gain_g, gain_max=float(cq.loc[tic, 'gain']),
               gain_ratio=ratio, dchi2_gaia=dreal,
               p_all109=float((1 + (vals >= dreal - 1e-12).sum()) / (1 + len(vals))),
               n_ge_109=int((vals >= dreal - 1e-12).sum()), n109=len(vals),
               p_400=float((1 + (vals2 >= dreal - 1e-12).sum()) / (1 + len(vals2))),
               n_ge_400=int((vals2 >= dreal - 1e-12).sum()), n400=len(vals2),
               fake_med_400=float(np.median(vals2)), fake_max_400=float(vals2.max()))
    out.append(rec)
    print(tic, 'gain@Gaia', round(gain_g, 1), 'ratio', round(ratio, 3), 'dchi2', round(dreal, 1),
          'p109', round(rec['p_all109'], 4), 'p400', round(rec['p_400'], 4),
          'med400', round(rec['fake_med_400'], 1), 'max400', round(rec['fake_max_400'], 1), flush=True)
    pd.DataFrame(out).to_csv('teams/deepseek2/kill_the_eight_extra.csv', index=False)
print('saved extra')
