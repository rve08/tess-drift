import pandas as pd, numpy as np

d = pd.read_csv('teams/deepseek3/cache/epoch/427087807010098048_EPOCH_PHOTOMETRY.csv')
P = 241.20175458484377
T0 = -75.37711485833071
d['ph'] = ((d.g_obs_time - T0) / P) % 1
for col in ['g_flux', 'bp_flux', 'rp_flux']:
    d['r_' + col] = d[col] / d[col].median()
print('medians g bp rp', d.g_flux.median(), d.bp_flux.median(), d.rp_flux.median())

# colour in magnitudes relative to median
for col in ['g_mag', 'bp_mag', 'rp_mag']:
    d['dm_' + col] = d[col] - d[col].median()

sel = d[(d.r_g_flux < 0.9) | (d.r_bp_flux < 0.9) | (d.r_rp_flux < 0.9)].sort_values('g_obs_time')
print('\nall points with any band <0.9:')
print(d.loc[sel.index, ['g_obs_time', 'ph', 'dm_g_mag', 'dm_bp_mag', 'dm_rp_mag', 'r_g_flux', 'r_bp_flux', 'r_rp_flux']].to_string(index=False))

# colours relative to G: (BP-G) and (RP-G) changes
d['bp_g'] = d.bp_mag - d.g_mag
d['rp_g'] = d.rp_mag - d.g_mag
print('\nmedian BP-G / RP-G', d.bp_g.median(), d.rp_g.median())
print('\ncolour changes for dim points:')
for i, r in d.iterrows():
    if r.r_g_flux < 0.9 and np.isfinite(r.bp_g):
        print(f"t={r.g_obs_time:8.2f} ph={r.ph:.3f} dmG={r.dm_g_mag:+.3f} dBP={r.dm_bp_mag:+.3f} dRP={r.dm_rp_mag:+.3f} "
              f"(BP-G)={r.bp_g - d.bp_g.median():+.3f} (RP-G)={r.rp_g - d.rp_g.median():+.3f}")

# narrow and wide separately
for name, sel in [('narrow', (d.ph > .33) & (d.ph < .38)),
                  ('wide', (d.ph > .65) & (d.ph < .86))]:
    x = d[sel & (d.r_g_flux < 0.95)]
    print('\n', name, 'n=', len(x), 'median dm G/BP/RP:',
          x.dm_g_mag.median(), x.dm_bp_mag.median(), x.dm_rp_mag.median())
    # weighted average of colour shifts for deep points
    print('median (BP-G) shift', (x.bp_g - d.bp_g.median()).median(),
          ' (RP-G) shift', (x.rp_g - d.rp_g.median()).median())
