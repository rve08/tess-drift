import os, io, re, json, time, zipfile, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

OUT = 'teams/gemini/cache/hidden'
os.makedirs(OUT + '/tess', exist_ok=True)

TARGETS = [
    ('155168028', '1931502219567603456', 0.4643),
    ('30745962',  '5331803947790932224', 0.5521),
]
SIDS = [s for _, s, _ in TARGETS]

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None
opener = urllib.request.build_opener(NoRedirect)

def tap_query(sql, wait=120):
    # Try sync first, fall back to async on 503
    data = urllib.parse.urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=sql)).encode('utf-8')
    try:
        return urllib.request.urlopen(urllib.request.Request('https://gea.esac.esa.int/tap-server/tap/sync', data=data), timeout=60).read().decode('utf-8')
    except Exception:
        pass
    data_a = urllib.parse.urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', PHASE='RUN', QUERY=sql)).encode('utf-8')
    loc = None
    for _ in range(4):
        try:
            opener.open(urllib.request.Request('https://gea.esac.esa.int/tap-server/tap/async', data=data_a), timeout=60)
        except urllib.error.HTTPError as e:
            if e.code in (302, 303):
                loc = e.headers['Location']; break
        time.sleep(4)
    if not loc:
        raise RuntimeError('TAP failed')
    t0 = time.time()
    while time.time() - t0 < wait:
        ph = urllib.request.urlopen(loc + '/phase', timeout=45).read().decode('utf-8').strip()
        if ph in ('COMPLETED', 'ERROR', 'ABORTED'): break
        time.sleep(3)
    if ph != 'COMPLETED':
        raise RuntimeError('TAP ' + ph)
    return urllib.request.urlopen(loc + '/results/result', timeout=90).read().decode('utf-8')

print('1. Gaia DR4 TAP metadata...')
src = tap_query(f"SELECT source_id,ra,dec,parallax,parallax_error,pmra,pmdec,phot_g_mean_mag,bp_rp,ruwe,radial_velocity,radial_velocity_error,rv_nb_transits,vbroad FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(SIDS)})")
open(f'{OUT}/gaia_source.csv', 'w', encoding='utf-8').write(src)
print(src.strip())

for tbl in ['nss_two_body_orbit', 'nss_acceleration_astro', 'nss_non_linear_spectro']:
    try:
        res = tap_query(f"SELECT * FROM gaiadr4.{tbl} WHERE source_id IN ({','.join(SIDS)})")
        open(f'{OUT}/{tbl}.csv', 'w', encoding='utf-8').write(res)
        print(f'  {tbl}: {len(res.splitlines())-1} rows')
    except Exception as e:
        print(f'  {tbl} err: {e}')

# Parse RA, Dec for neighbour & ASAS-SN queries
import csv
coords = {}
for r in csv.DictReader(io.StringIO(src)):
    coords[r['source_id']] = (float(r['ra']), float(r['dec']))
    nb = tap_query(f"SELECT source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,pmra,pmdec,ruwe,DISTANCE(POINT({r['ra']},{r['dec']}),POINT(ra,dec))*3600 AS sep_arcsec FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({r['ra']},{r['dec']},0.008)) AND phot_g_mean_mag<17.5 ORDER BY sep_arcsec")
    open(f"{OUT}/neighbours_{r['source_id']}.csv", 'w', encoding='utf-8').write(nb)
    print(f"  Neighbours <29\" of {r['source_id']}: {len(nb.splitlines())-1} rows")

print('2. Gaia DR4 DataLink (RVS single/double, Photometry, Astrometry, RVS Spectra) — 2 stars per request, serial...')
for rtype in ['EPOCH_PARAMETERS_RVS_SINGLE', 'EPOCH_PARAMETERS_RVS_DOUBLE', 'EPOCH_PHOTOMETRY', 'EPOCH_ASTROMETRY', 'EPOCH_SPECTRUM_RVS']:
    zp_fn = f'{OUT}/{rtype}.zip'
    if os.path.exists(zp_fn): continue
    params = dict(ID=','.join(SIDS), RELEASE='Gaia DR4', RETRIEVAL_TYPE=rtype, FORMAT='csv')
    if rtype != 'EPOCH_PHOTOMETRY':
        params['DATA_STRUCTURE'] = 'DATAMODEL_STANDARD'
    url = 'https://gea.esac.esa.int/data-server/data?' + urllib.parse.urlencode(params)
    for _ in range(3):
        try:
            raw = urllib.request.urlopen(url, timeout=240).read()
            if raw[:2] == b'PK':
                open(zp_fn, 'wb').write(raw)
                z = zipfile.ZipFile(io.BytesIO(raw))
                print(f'  {rtype}: saved zip with {len(z.namelist())} files')
                break
            else:
                print(f'  {rtype}: empty/non-zip ({len(raw)} bytes)')
                break
        except Exception as e:
            print(f'  {rtype} retry: {e}')
            time.sleep(3)

print('3. ASAS-SN Sky Patrol V3 light curves...')
for tic, sid, _ in TARGETS:
    ra, dec = coords[sid]
    fn = f'{OUT}/asassn_{tic}.csv'
    if os.path.exists(fn) and os.path.getsize(fn) > 200: continue
    # Query ASAS-SN V3 cone search / stars endpoint
    for url_try in [
        f'https://asassn-v3.ifa.hawaii.edu/v3/stars?ra={ra}&dec={dec}&radius=8&format=json',
        f'https://asassn-v3.ifa.hawaii.edu/v3/cone?ra={ra}&dec={dec}&radius=8&format=json',
        f'https://asassn-v3.ifa.hawaii.edu/v3/resolve?q=TIC%20{tic}',
        f'https://asassn-v3.ifa.hawaii.edu/v3/resolve?q=Gaia%20DR3%20{sid}',
    ]:
        try:
            txt = urllib.request.urlopen(url_try, timeout=30).read().decode('utf-8')
            print(f'  ASAS-SN query {url_try.split("/v3/")[1][:32]} -> {txt[:180]}')
            d = json.loads(txt)
            # Extract star_id if present
            cand_id = None
            if isinstance(d, dict):
                if 'star_id' in d: cand_id = d['star_id']
                elif 'candidates' in d and d['candidates']:
                    cand_id = d['candidates'][0].get('star_id') or d['candidates'][0].get('id')
                elif 'data' in d and d['data']:
                    cand_id = d['data'][0].get('star_id') or d['data'][0].get('id') or d['data'][0].get('asas_sn_id')
            elif isinstance(d, list) and d:
                cand_id = d[0].get('star_id') or d[0].get('id')
            if cand_id:
                lc = urllib.request.urlopen(f'https://asassn-v3.ifa.hawaii.edu/v3/stars/{cand_id}/lc?format=csv&cols=full', timeout=60).read()
                open(fn, 'wb').write(lc)
                print(f'  Saved ASAS-SN LC for TIC {tic} (id={cand_id}): {len(lc)} bytes')
                break
        except Exception as e:
            print(f'  ASAS-SN try {url_try.split("/v3/")[1][:25]} err: {e}')

print('4. MAST TESS light curves (SPOC, TESS-SPOC, QLP)...')
req_obj = {
    'service': 'Mast.Caom.Filtered',
    'format': 'json',
    'params': {
        'columns': 'obs_id,target_name,provenance_name,sequence_number,dataURL,t_min,t_max',
        'filters': [
            {'paramName': 'obs_collection', 'values': ['TESS', 'HLSP']},
            {'paramName': 'dataproduct_type', 'values': ['timeseries']},
            {'paramName': 'target_name', 'values': ['155168028', '0000000155168028', '30745962', '0000000030745962']},
            {'paramName': 'provenance_name', 'values': ['SPOC', 'TESS-SPOC', 'QLP']},
        ]
    }
}
data_m = urllib.parse.urlencode({'request': json.dumps(req_obj)}).encode('utf-8')
raw_m = urllib.request.urlopen(urllib.request.Request('https://mast.stsci.edu/api/v0/invoke', data=data_m), timeout=90).read().decode('utf-8')
obs_list = json.loads(raw_m).get('data', [])
open(f'{OUT}/mast_obs.json', 'w').write(json.dumps(obs_list, indent=2))
print(f'  MAST returned {len(obs_list)} timeseries observations')

# Query product list for obs_ids to get exact _lc.fits / _llc.fits dataURI!
# Actually in CAOM, dataURL is often already populated for HLSP, or Mast.Caom.Products gives exact _lc.fits!
# Let's check!
obs_by_tic = {'155168028': [], '30745962': []}
for o in obs_list:
    tn = str(int(o['target_name']))
    if tn in obs_by_tic:
        obs_by_tic[tn].append(o)
for k, v in obs_by_tic.items():
    print(f"  TIC {k}: {len(v)} obs, provenances: { {x['provenance_name']: sum(1 for y in v if y['provenance_name']==x['provenance_name']) for x in v} }")
