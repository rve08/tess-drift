"""Diagnostic: two-harmonic clock periodogram (fundamental + first harmonic) for eccentric orbits."""
import numpy as np
import pandas as pd
import kte_clock as C
import kte_lib as L

SH = 'teams/deepseek2/kill_the_eight_shifts.csv'
OUT = 'teams/deepseek2/kill_the_eight_twoharm.csv'
s = pd.read_csv(SH, dtype={'tic': str})
rows = []
tics = list(dict.fromkeys(s.tic.astype(str)))
for tic in tics:
    df = s[(s.tic.astype(str) == tic) & (s.flux == 'SAP_FLUX')].reset_index(drop=True)
    y = df.delta_s.to_numpy(float); sig = df.err_s.to_numpy(float); sw = 1.0 / sig
    feats = [f for f in C.FEATS if (df.feature == f).any()]
    Xn, t0, dt = C.build_null(df, feats, deg=2)
    Q, _ = np.linalg.qr(Xn * sw[:, None])
    yw = y * sw
    P_in = float(df.P_in.iloc[0])
    chunks = C.chunk_times(tic, 'SAP_FLUX', df, P_in)
    span = float(df.t_mean.max() - df.t_mean.min())
    dfreq = 1.0 / (10.0 * span)
    fmin, fmax = 1 / 300.0, 1 / 20.0
    nf = int(np.ceil((fmax - fmin) / dfreq)) + 1
    freqs = fmin + np.arange(nf) * dfreq
    per = 1 / freqs
    gains = np.zeros(len(per))
    for j, p in enumerate(per):
        C1, S1 = C.wave_cols(chunks, p)
        C2, S2 = C.wave_cols(chunks, p / 2.0)
        G = np.column_stack([C1, S1, C2, S2]) * sw[:, None]
        G = G - Q @ (Q.T @ G)
        # orthonormalise
        U, sv, _ = np.linalg.svd(G, full_matrices=False)
        keep = sv > 1e-8 * max(sv[0], 1e-30)
        U = U[:, keep]
        c = U.T @ yw
        gains[j] = float(c @ c)
    i = int(np.argmax(gains))
    order = np.argsort(gains)[::-1]
    tops = []
    for j in order:
        f = freqs[j]
        if all(abs(f - ff) > 5 * dfreq for ff, _ in tops):
            tops.append((float(f), float(gains[j])))
        if len(tops) >= 8:
            break
    Pg = float(pd.read_csv('teams/deepseek2/kill_the_eight_results.csv', dtype={'tic': str}).set_index('tic').loc[tic, 'P_gaia'])
    g_at_g = float(gains[np.argmin(abs(1 / freqs - 1 / Pg))])
    rec = dict(tic=tic, P_2h=float(per[i]), gain_2h=float(gains[i]), P_gaia=Pg,
               gain_at_Pgaia=g_at_g, ratio=g_at_g / float(gains[i]),
               tops=[(round(1 / f, 2), round(g, 0)) for f, g in tops])
    rows.append(rec)
    print(tic, 'P_2h', round(per[i], 2), 'gain', round(gains[i], 0), 'gain@Pgaia', round(g_at_g, 0),
          'ratio', round(g_at_g / gains[i], 3), flush=True)
    print('   ', rec['tops'], flush=True)
    pd.DataFrame([{**r, 'tops': str(r['tops'])} for r in rows]).to_csv(OUT, index=False)
print('saved', OUT)
