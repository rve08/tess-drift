"""Summarise and vet gaia_sweep_results.csv after the Gaia epoch sweep."""
import pandas as pd, numpy as np, os, glob

TEAM = os.path.dirname(os.path.abspath(__file__))
R = pd.read_csv(os.path.join(TEAM, 'gaia_sweep_results.csv'))
S = pd.read_csv(os.path.join(TEAM, '..', 'claude', 'code', 'dark_disc_sweep', 'sample.csv'))
Q = pd.read_csv(os.path.join(TEAM, 'gaia_sweep_queue.csv'))
print('results', R.shape, 'status\n', R.status.value_counts(dropna=False).to_string())
ok = R[R.status == 'ok']
print('\nok', len(ok), 'of', len(R))
if 'find' in R:
    cand = R[R['find'].astype(str).str.lower().eq('true')].copy()
else:
    cand = R.iloc[0:0].copy()
print('candidates', len(cand))
if len(cand):
    m = cand.merge(S.drop_duplicates('source_id'), on='source_id', how='left', suffixes=('', '_s'))
    cols = ['source_id','part','cls','sr','phot_g_mean_mag','bp_rp','period','eccentricity','inclination',
            'n_epochs','sn','P','T','L','frac','D','cov','hit','miss','R','lim','ratio','dbp','drp','color_ok','reasons']
    cols = [c for c in cols if c in m.columns]
    print(m[cols].sort_values(['part','sn'], ascending=[True,False]).round(3).to_string(index=False))
    # cross-check known lists
    longp = os.path.join(TEAM, '..', 'claude', 'chat2', 'long_eclipses.csv')
    if os.path.exists(longp):
        l = pd.read_csv(longp, dtype=str)
        known = set(l['gaia_dr4'].dropna().astype(str)) if 'gaia_dr4' in l else set()
        print('\nIn claude2 long_eclipses:', sorted(set(m.source_id.astype(str)) & known))
    asp = os.path.join(TEAM, 'cache', 'sweep', 'found.csv')
    if os.path.exists(asp):
        a = pd.read_csv(asp, dtype={'g': str})
        print('In earlier ASAS-SN sweep found.csv:', sorted(set(m.source_id.astype(str)) & set(a.get('g', pd.Series(dtype=str)).astype(str))))
    # any occurrence of candidate id in other team's CSV files (quick, names only)
    ids = set(m.source_id.astype(str))
    hits = []
    for f in glob.glob(os.path.join(TEAM, '..', '..', 'teams', '**', '*.csv'), recursive=True):
        if 'deepseek2' in f: continue
        try:
            with open(f, 'r', encoding='utf-8', errors='ignore') as fh:
                head = fh.read(2000)
            if any(i in head or i in open(f,'r',encoding='utf-8',errors='ignore').read() for i in ids):
                # check without loading huge files repeatedly: simple substring
                txt=open(f,'r',encoding='utf-8',errors='ignore').read()
                found=sorted(i for i in ids if i in txt)
                if found: hits.append((os.path.relpath(f, os.path.join(TEAM,'..','..')), found))
        except Exception: pass
    if hits:
        print('\nOther-team CSV files mentioning candidate source_id(s):')
        for f, found in hits[:100]: print(f, found)
else:
    print('none')
print('\nfar/near counts:')
for cond, name in [(R.get('sn', pd.Series(dtype=float)).fillna(0)>8,'sn>8'),
                   (R.get('long',False).astype(str).str.lower()=='true' if 'long' in R else False,'long'),
                   (R.get('repeat',False).astype(str).str.lower()=='true' if 'repeat' in R else False,'repeat'),
                   (R.get('ondate',False).astype(str).str.lower()=='true' if 'ondate' in R else False,'ondate'),
                   (R.get('color_ok',False).astype(str).str.lower()=='true' if 'color_ok' in R else False,'color'),
                   (R.get('find',False).astype(str).str.lower()=='true' if 'find' in R else False,'find')]:
    print(name, int(np.sum(np.asarray(cond))))
