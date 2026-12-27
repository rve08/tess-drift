import os, io, csv, json, time, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

OUT = 'teams/gemini/cache/four_laps'
os.makedirs(OUT + '/tess', exist_ok=True)

# 1. Resolve TIC 195335089 via ASAS-SN V3 to match it to one of the blank-TIC rows in more_laps.csv!
res195 = json.loads(urllib.request.urlopen('https://asassn-v3.ifa.hawaii.edu/v3/resolve?q=TIC%20195335089', timeout=30).read().decode())
print('Resolved TIC 195335089:', res195)
ra195 = res195['candidates'][0]['ra']
dec195 = res195['candidates'][0]['dec']

ml_rows = list(csv.DictReader(open('teams/claude/chat4/more_laps.csv')))
targets = {}
for r in ml_rows:
    if r['tic'] in ('470026602', '306768262', '11479549'):
        targets[r['tic']] = r
    elif not r['tic']:
        if abs(float(r['ra']) - ra195) < 0.05 and abs(float(r['dec']) - dec195) < 0.05:
            r['tic'] = '195335089'
            targets['195335089'] = r
print('Matched all 4 targets in more_laps.csv:', list(targets.keys()))
for t, r in targets.items():
    print(f"  TIC {t}: Gaia {r['gaia_dr4']} | PA={r['pair_A_d']} d, PB={r['pair_B_d']} d | P_out={float(r['P_out_d']):.2f}+-{float(r['P_out_err']):.2f} d, e={float(r['e']):.3f}, Tp={float(r['t_peri_btjd_tcb']):.1f}+-{float(r['t_peri_err']):.1f}, w={float(r['omega_deg']):.1f} deg")
json.dump(targets, open(f'{OUT}/targets.json', 'w'), indent=2)

# 2. Fetch exact nss_two_body_orbit rows (including Thiele-Innes A, B, F, G!) from Gaia TAP
sids = [r['gaia_dr4'] for r in targets.values()]
try:
    data = urllib.parse.urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv',
        QUERY=f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({','.join(sids)})")).encode()
    nss_txt = urllib.request.urlopen(urllib.request.Request('https://gea.esac.esa.int/tap-server/tap/sync', data=data), timeout=60).read().decode()
    open(f'{OUT}/nss_orbits.csv', 'w', encoding='utf-8').write(nss_txt)
    print('Saved exact nss_two_body_orbit rows:', len(nss_txt.splitlines())-1)
except Exception as e:
    print('NSS sync err (will use more_laps.csv if 503):', e)

# 3. Fetch ASAS-SN V3 light curves for all 4 stars
for tic in targets:
    fn = f'{OUT}/asassn_{tic}.csv'
    if os.path.exists(fn) and os.path.getsize(fn) > 500: continue
    try:
        rj = json.loads(urllib.request.urlopen(f'https://asassn-v3.ifa.hawaii.edu/v3/resolve?q=TIC%20{tic}', timeout=30).read().decode())
        cid = rj['candidates'][0]['star_id']
        lc = urllib.request.urlopen(f'https://asassn-v3.ifa.hawaii.edu/v3/stars/{cid}/lc?format=csv&cols=full', timeout=60).read()
        open(fn, 'wb').write(lc)
        print(f'  ASAS-SN TIC {tic}: {len(lc)} bytes')
    except Exception as e:
        print(f'  ASAS-SN TIC {tic} err:', e)

# 4. Query MAST for all SPOC, TESS-SPOC, and QLP light curves for the 4 targets!
t_vals = list(targets.keys()) + [f'{int(t):016d}' for t in targets] + [f'{int(t):09d}' for t in targets]
req_hlsp = {
    'service': 'Mast.Caom.Filtered', 'format': 'json',
    'params': {
        'columns': 'obsid,obs_id,target_name,provenance_name,sequence_number,dataURL',
        'filters': [
            {'paramName': 'obs_collection', 'values': ['TESS', 'HLSP']},
            {'paramName': 'dataproduct_type', 'values': ['timeseries']},
            {'paramName': 'target_name', 'values': t_vals},
            {'paramName': 'provenance_name', 'values': ['SPOC', 'TESS-SPOC', 'QLP']},
        ]
    }
}
obs = json.loads(urllib.request.urlopen(urllib.request.Request('https://mast.stsci.edu/api/v0/invoke',
    data=urllib.parse.urlencode({'request': json.dumps(req_hlsp)}).encode()), timeout=90).read().decode()).get('data', [])
print(f'MAST returned {len(obs)} observations across the 4 stars')

# For any SPOC row where dataURL is empty, query Mast.Caom.Products
spoc_obsids = [str(o['obsid']) for o in obs if not str(o.get('dataURL','')).endswith('.fits')]
extra_uris = []
if spoc_obsids:
    pr = json.loads(urllib.request.urlopen(urllib.request.Request('https://mast.stsci.edu/api/v0/invoke',
        data=urllib.parse.urlencode({'request': json.dumps({'service':'Mast.Caom.Products','format':'json','params':{'obsid':','.join(spoc_obsids)}})}).encode()), timeout=90).read().decode()).get('data', [])
    for p in pr:
        u = str(p.get('dataURI',''))
        if u.endswith('_lc.fits'):
            # match tic
            for t in targets:
                if f'{int(t):016d}' in u or f'{int(t):09d}' in u:
                    import re
                    m = re.search(r'-s(\d{4})-', u)
                    if m: extra_uris.append((t, int(m[1]), 'SPOC', u))

dl_tasks = []
for o in obs:
    u = str(o.get('dataURL',''))
    if u.endswith('.fits'):
        tic = str(int(o['target_name']))
        if tic in targets:
            sec = int(o['sequence_number'])
            prov = o['provenance_name']
            dl_tasks.append((f'{OUT}/tess/{tic}_s{sec:04d}_{prov}.fits', u))
for tic, sec, prov, u in extra_uris:
    dl_tasks.append((f'{OUT}/tess/{tic}_s{sec:04d}_{prov}.fits', u))

def dl_one(it):
    fn, uri = it
    if os.path.exists(fn) and os.path.getsize(fn) > 5000: return fn, os.path.getsize(fn)
    url = 'https://mast.stsci.edu/api/v0.1/Download/file?' + urllib.parse.urlencode({'uri': uri})
    for _ in range(3):
        try:
            raw = urllib.request.urlopen(url, timeout=90).read()
            if raw[:6] == b'SIMPLE':
                open(fn, 'wb').write(raw); return fn, len(raw)
        except Exception: time.sleep(2)
    return fn, -1

with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(dl_one, dl_tasks))

by_t = {}
for fn, sz in res:
    b = os.path.basename(fn); t = b.split('_')[0]
    by_t.setdefault(t, []).append((b.split('_')[1], b.split('_')[2].replace('.fits',''), sz))
for t, lst in by_t.items():
    print(f'TIC {t}: downloaded {len(lst)} files ->', [(s,p) for s,p,sz in sorted(lst) if sz>0])
