import numpy as np
import pandas as pd

df = pd.read_csv('teams/claude/shared/eclipse_speeds.csv')
print('Total rows:', len(df), 'Unique source_id:', df['source_id'].nunique())
print('Columns:', list(df.columns))
print('Valid==1 rows:', (df['valid']==1).sum(), 'Valid==0 rows:', (df['valid']==0).sum())

# Inspect clean selection as in RULE_tilted_spins.md & README
Kabs = np.hypot(df['K_sin'], df['K_cos'])
# Check eccentricity/phase alignment: K_sin vs K_cos
# Note: at eclipse=1, covered=1 means K_sin < 0. At eclipse=2, covered=1 means K_sin > 0 (if circular, ph2 ~ ph1 + 0.5).
print('covered value counts:\n', df['covered'].value_counts(dropna=False))

# Check crowd profile for ALL clean stars vs SB1-clean stars (low depth2/depth1) vs twin SB2 stars (high depth2/depth1)!
clean = (df['valid'] == 1) & (df['scatter_kms'] < 8.0) & (df['error_kms'] < 8.0) & (Kabs > np.maximum(15.0, 4.0 * df['scatter_kms'])) & (df['K_sin'].abs() > 2.0 * df['K_cos'].abs())
d_clean = df[clean].copy()
d_clean['d_ratio'] = d_clean['depth2'].fillna(0.0) / d_clean['depth1'].clip(lower=0.01)

print('\n=== CROWD PROFILE BY x BIN: ALL CLEAN vs LOW D2/D1 (<0.25, SB1-like) vs HIGH D2/D1 (>=0.5, SB2-like) ===')
for label, sub_mask in [
    ('ALL CLEAN (covered=1)', d_clean['covered'] == 1),
    ('ALL CLEAN (covered=0, control)', d_clean['covered'] == 0),
    ('SB1-LIKE D2/D1 < 0.25 (covered=1)', (d_clean['covered'] == 1) & (d_clean['d_ratio'] < 0.25)),
    ('SB1-LIKE D2/D1 < 0.25 (covered=0)', (d_clean['covered'] == 0) & (d_clean['d_ratio'] < 0.25)),
    ('SB2-TWINS D2/D1 >= 0.50 (covered=1)', (d_clean['covered'] == 1) & (d_clean['d_ratio'] >= 0.50)),
    ('SB2-TWINS D2/D1 >= 0.50 (covered=0)', (d_clean['covered'] == 0) & (d_clean['d_ratio'] >= 0.50)),
]:
    sub = d_clean[sub_mask]
    print(f'\n--- {label}: {len(sub)} visits, {sub.source_id.nunique()} stars ---')
    bins = np.arange(-1.5, 1.51, 0.25)
    for b0, b1 in zip(bins[:-1], bins[1:]):
        v = sub['leftover_kms'][(sub['x'] >= b0) & (sub['x'] < b1)].values
        if len(v) == 0:
            continue
        med = np.median(v)
        se = 1.253 * 1.4826 * np.median(np.abs(v - med)) / np.sqrt(len(v))
        print(f'  x [{b0:+5.2f}, {b1:+5.2f}): N={len(v):4d}  median={med:+6.2f} +- {se:4.2f} km/s')
