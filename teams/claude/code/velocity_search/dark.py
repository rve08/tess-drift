"""Dead third stars: for eclipsing pairs with a Gaia position orbit, fit the per-visit velocities with the pair's own swing plus
s x (the swing that the light centre's path predicts). s = +1 or -1 (positions leave the sign open): the velocity star carries all the light.
If the velocities also swing with the eclipses, that star sits in the pair, so the third body is dark."""
import sys, time, numpy as np, pandas as pd
sys.path.insert(0, '/home/claude/tess-drift/bulk/')
from multiprocessing import Pool
from search import W, load, base, nullfit, coef, clean, IDS
AU, D = 1.495978707e8, 86400.
REF = 2457936.875 - 2455197.5      # J2017.5 in the velocity clock (days since J2010)


def kep(t, P, e, T0):
    M = 2 * np.pi * (((t - T0) / P) % 1); E = M + e * np.sin(M)
    for _ in range(40): E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))


def one(r):
    d = load(int(r['source_id']))
    if d is None: return None
    t, v, e, nall, sb2 = d; n = len(t); o = dict(source_id=int(r['source_id']), n=n, nall=nall, sb2=round(sb2, 2))
    if n < 10: return o
    tref, f0 = r['reference_time'], r['frequency']; a = r['semi_major_axis'] / r['parallax']; ec = min(max(r['eccentricity'], 0), .97); si = np.sin(np.radians(r['inclination']))
    Kp = 2 * np.pi * a * AU * si / (r['period'] * D * np.sqrt(1 - ec ** 2)); w = np.radians(r['arg_periastron'])
    H = 2 if n >= 22 else 1; best = None
    for fac in (1., .5, 2.):
        for P in r['period'] + r['period_error'] * np.array([-1.5, 0, 1.5]):
            for T0 in REF + r['t_periastron'] + r['t_periastron_error'] * np.array([-1.5, -.75, 0, .75, 1.5]) if np.isfinite(r['t_periastron_error']) else [REF + r['t_periastron']]:
                nu = kep(t, P, ec, T0); g = np.cos(nu + w) + ec * np.cos(w); Dm = np.vstack([base(t - tref, f0 * fac, H), Kp * g]); LL, s = nullfit(Dm, v, e)
                LL += (0 if fac == 1 else 10) + ((P - r['period']) / r['period_error']) ** 2 + ((T0 - REF - r['t_periastron']) / max(r['t_periastron_error'], 1e-6)) ** 2
                if best is None or LL < best[0]: best = (LL, s, fac, g.copy())
    LL, s, fac, g = best; B = base(t - tref, f0 * fac, H); Dm = np.vstack([B, Kp * g]); k = clean(Dm, v, e); t, v, e, B, g, Dm = t[k], v[k], e[k], B[:, k], g[k], Dm[:, k]
    L1, s1 = nullfit(Dm, v, e); L0, s0 = nullfit(B, v, e); Lc, sc = nullfit(np.vstack([np.ones(len(t)), Kp * g]), v, e); c, res = coef(Dm, v, e, s1)
    wt = 1 / np.hypot(e, s1); C = np.linalg.pinv((Dm * wt) @ (Dm * wt).T); err = np.sqrt(np.diag(C))
    a1, b1 = c[1], c[2]; pe = 2 * np.pi * r['ph1'] * fac if fac != 1 else 2 * np.pi * r['ph1']; Ks, Kc = a1 * np.cos(pe) + b1 * np.sin(pe), -a1 * np.sin(pe) + b1 * np.cos(pe)
    o.update(used=len(t), med_err=round(float(np.median(e)), 2), P_in=1 / (f0 * fac), fac=fac, P_out=r['period'], e_out=round(ec, 3), incl=round(r['inclination'], 1), a0=round(a, 4), a0_rel=round(np.hypot(r['semi_major_axis_error'] / r['semi_major_axis'], r['parallax_error'] / r['parallax']), 3),
             Kpred=round(Kp, 2), s=round(float(c[-1]), 3), s_err=round(float(err[-1]), 3), dL_out=round(L0 - L1, 1), dL_in=round(Lc - L1, 1), K_in=round(float(np.hypot(a1, b1)), 2), K_sin=round(float(Ks), 2), K_cos=round(float(Kc), 2), jit=round(float(s1), 2),
             fdark=round(a ** 3 / (r['period'] / 365.25) ** 2, 4), sig=r['significance'], gof=r['gof'], G=r['g_median'], plx=r['parallax'], dep1=r['derived_primary_ecl_depth'], dep2=r['derived_secondary_ecl_depth'], ra=r['ra_deg'], dec=r['dec_deg'])
    return o


if __name__ == '__main__':
    x = pd.concat([pd.read_csv(W + 'eb_orbital.csv')] + ([pd.read_csv(W + 'eb_outer.csv').query("solution_type=='AstroSpectroSB1'")] if len(sys.argv) > 2 else []), ignore_index=True)
    x['ph1'] = x.derived_primary_ecl_phase.fillna(0); x = x[x.source_id.isin(IDS)]; t0 = time.time()
    if 't_periastron_error' not in x: x['t_periastron_error'] = np.nan
    J = x.to_dict('records')
    with Pool(2) as p: R = [r for r in p.imap_unordered(one, J, chunksize=8) if r]
    d = pd.DataFrame(R); d.to_csv(sys.argv[1], index=False); print(len(x), 'pairs with a position orbit and velocities;', d.s.notna().sum(), 'tested', '%.0f s' % (time.time() - t0))
