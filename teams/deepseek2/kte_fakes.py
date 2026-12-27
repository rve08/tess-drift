"""Pick 100 other Gaia DR4 NSS orbits (20-300 d) for the fake-orbit clock test.

Source: the public Gaia DR4 NSS table, already saved locally by DeepSeek 1 for its
wrong_laps job as teams/deepseek/cache/wrong_laps/nss_in_eb.parquet (read-only use).
One row per source, random selection with fixed seed 20261226, the ten targets excluded.
"""
import numpy as np
import pandas as pd

SRC = 'teams/deepseek/cache/wrong_laps/nss_in_eb.parquet'
OUT = 'teams/deepseek2/kill_the_eight_fakes.csv'
meta = pd.read_csv('teams/deepseek2/cache/kill_the_eight/tic_meta.csv', dtype={'GAIA': str})
exclude = set(meta.GAIA.astype(str))

d = pd.read_parquet(SRC)
need = ['source_id', 'period', 'eccentricity', 't_periastron', 'arg_periastron',
        'inclination', 'semi_major_axis', 'parallax', 'solution_type', 'significance', 'gof', 'flags']
d = d[need].copy()
for c in need[1:-4]:
    d[c] = pd.to_numeric(d[c], errors='coerce')
good = d[(d.period >= 20) & (d.period <= 300) & np.isfinite(d.eccentricity) &
         (d.eccentricity >= 0) & (d.eccentricity < 0.9) & np.isfinite(d.t_periastron) &
         np.isfinite(d.arg_periastron) & np.isfinite(d.inclination) &
         np.isfinite(d.semi_major_axis) & (d.semi_major_axis > 0) &
         np.isfinite(d.parallax) & (d.parallax > 0)]
good = good[~good.source_id.astype(str).isin(exclude)]
good = good.sort_values('significance', ascending=False).drop_duplicates('source_id')
good = good[good.solution_type.isin(['Orbital', 'AstroSpectroSB1', 'AstroSpectroSB1Combined',
                                     'OrbitalAlternative', 'OrbitalCentaur', 'OrbitalUnconstrained'])]
print('usable unique sources (20-300 d, complete elements):', len(good), flush=True)
print(good.solution_type.value_counts().to_dict(), flush=True)

rng = np.random.default_rng(20261226)
idx = np.sort(rng.choice(len(good), size=100, replace=False))
sel = good.iloc[idx].copy()
sel['fake_idx'] = np.arange(100)
sel.to_csv(OUT, index=False)
print('saved', OUT, len(sel), 'period range', sel.period.min(), sel.period.max(), flush=True)
print(sel[['fake_idx', 'source_id', 'period', 'eccentricity', 'inclination']].head(10).to_string(index=False))
