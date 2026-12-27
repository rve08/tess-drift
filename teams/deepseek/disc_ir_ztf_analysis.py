"""ZTF g, r, i colours during the fades of the Cassiopeia star B.

Rule: teams/deepseek/rule_discs_infrared.md, section 5 (fixed before the ZTF
download): catflags == 0 and finite mag/magerr; fold on T0=619.90, P=240.452 d;
narrow window |phase|<=0.017; wide window 0.12<=phase<0.46; baseline elsewhere
(0.46<=phase<0.983 and 0.017<phase<0.12); opposite window 0.45<=phase<0.55,
reported separately.

Outputs: teams/deepseek/disc_ir_ztf_summary.csv, disc_ir_ztf_points.csv,
         disc_ir_ztf_report.txt
"""
import numpy as np
import pandas as pd

TEAM = 'teams/deepseek'
T0, P = 619.90, 240.452

d = pd.read_csv(f'{TEAM}/cache/disc_ir/B_ztf_lightcurve.csv')
print('raw rows', len(d), d.filtercode.value_counts().to_dict())
d = d[np.isfinite(d.mag) & np.isfinite(d.magerr) & (d.catflags == 0)].copy()
d['btjd'] = d.mjd - 56999.5
d['phase'] = ((d.btjd - T0) / P) % 1.0
d['in_narrow'] = (d.phase <= 0.017) | (d.phase >= 0.983)
d['in_wide'] = (d.phase >= 0.12) & (d.phase < 0.46)
d['in_opposite'] = (d.phase >= 0.45) & (d.phase < 0.55)
d['baseline'] = (~d.in_narrow) & (~d.in_wide) & (~d.in_opposite)
d['night'] = np.floor(d.mjd).astype(int)

print('after catflags==0:', len(d), d.filtercode.value_counts().to_dict())
print('date range', d.btjd.min(), d.btjd.max())
pd.set_option('display.width', 250)
print(d.groupby('filtercode').agg(n=('mag', 'size'), mjd0=('mjd', 'min'), mjd1=('mjd', 'max'),
                                 med=('mag', 'median'), err=('magerr', 'median')).to_string())
for b in ['zg', 'zr', 'zi']:
    g = d[d.filtercode == b]
    print(b, 'counts narrow/wide/opposite/base:',
          int(g.in_narrow.sum()), int(g.in_wide.sum()), int(g.in_opposite.sum()), int(g.baseline.sum()))


def wmean(g):
    if len(g) == 0:
        return np.nan, np.nan
    w = 1.0 / g.magerr.values ** 2
    return float(np.sum(w * g.mag.values) / np.sum(w)), float(1.0 / np.sqrt(np.sum(w)))


def night_err(g):
    """Error from scatter of nightly weighted means."""
    if len(g) == 0:
        return np.nan, 0
    nm = g.groupby('night').apply(lambda x: wmean(x)[0], include_groups=False)
    if len(nm) < 2:
        return wmean(g)[1], len(nm)
    return float(np.std(nm.values, ddof=1) / np.sqrt(len(nm))), len(nm)


rows = []
for b in ['zg', 'zr', 'zi']:
    g = d[d.filtercode == b]
    mb, eb = wmean(g[g.baseline])
    nb_err, nn = night_err(g[g.baseline])
    rows.append(dict(filter=b, window='baseline', n=len(g[g.baseline]), n_nights=nn,
                     mag=mb, err_formal=eb, err_night=nb_err))
    for wn, m in [('narrow', g.in_narrow), ('wide', g.in_wide), ('opposite', g.in_opposite)]:
        gg = g[m]
        mm, ee = wmean(gg)
        ne, nn = night_err(gg)
        rows.append(dict(filter=b, window=wn, n=len(gg), n_nights=nn, mag=mm,
                         err_formal=ee, err_night=ne))
        print('%-3s %-8s n=%4d nights=%3d  mag=%7.4f  formal=%.4f  night_err=%.4f  dmag=%+.4f' % (
            b, wn, len(gg), nn, mm, ee, ne, mm - mb if np.isfinite(mm) else np.nan))

df = pd.DataFrame(rows)
df.to_csv(f'{TEAM}/disc_ir_ztf_summary.csv', index=False)
d.to_csv(f'{TEAM}/disc_ir_ztf_points.csv', index=False)

# colours: use the same weighted means.  g-r = g - r.
def get(b, w, col):
    r = df[(df['filter'] == b) & (df.window == w)]
    return float(r[col].iloc[0]) if len(r) else np.nan

lines = []
for w in ['baseline', 'narrow', 'wide', 'opposite']:
    for pair in [('zg', 'zr'), ('zr', 'zi'), ('zg', 'zi')]:
        b1, b2 = pair
        m1 = get(b1, w, 'mag'); m2 = get(b2, w, 'mag')
        e1 = get(b1, w, 'err_night'); e2 = get(b2, w, 'err_night')
        lines.append(f'{w:8s} {b1}-{b2} = {m1 - m2:+.4f} +- {np.sqrt(e1**2 + e2**2):.4f}')
    lines.append('')
# colour changes relative to baseline
print('\nCOLOUR (mag):')
for w in ['narrow', 'wide', 'opposite']:
    for b1, b2 in [('zg', 'zr'), ('zr', 'zi'), ('zg', 'zi')]:
        c_w = get(b1, w, 'mag') - get(b2, w, 'mag')
        c_b = get(b1, 'baseline', 'mag') - get(b2, 'baseline', 'mag')
        ec = np.sqrt(get(b1, w, 'err_night') ** 2 + get(b2, w, 'err_night') ** 2 +
                     get(b1, 'baseline', 'err_night') ** 2 + get(b2, 'baseline', 'err_night') ** 2)
        lines.append(f'delta({b1}-{b2}) {w:8s} = {c_w - c_b:+.4f} +- {ec:.4f}')
    print('\n'.join(lines[-3:]))

# per-band depths relative to baseline with night errors
lines.append('\nDEPTHS relative to baseline:')
for b in ['zg', 'zr', 'zi']:
    for w in ['narrow', 'wide', 'opposite']:
        dm = get(b, w, 'mag') - get(b, 'baseline', 'mag')
        e = np.sqrt(get(b, w, 'err_night') ** 2 + get(b, 'baseline', 'err_night') ** 2)
        ef = np.sqrt(get(b, w, 'err_formal') ** 2 + get(b, 'baseline', 'err_formal') ** 2)
        lines.append(f'{b} {w:8s} dmag={dm:+.4f} +- {e:.4f} (night) / {ef:.4f} (formal)  depth={1-10**(-0.4*dm):+.4f}')
        print(lines[-1])
open(f'{TEAM}/disc_ir_ztf_report.txt', 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print('\n'+'\n'.join(lines))
