import urllib.request, urllib.parse, time, re, io, zipfile, os

CAND9 = [
    '6761074883886230016',  # G=6.64, P=1.4517d
    '316730580832862080',   # G=9.65, P=4.7833d
    '5845606178173190272',  # G=7.80, P=2.1237d
    '6243197244960789888',  # G=12.00, P=2.9493d
    '3737730061399511936',  # G=12.08, P=2.8880d
    '4054252452283369984',  # G=11.35, P=2.1926d
    '2169847886307673472',  # G=12.06, P=4.6764d
    '3200137083794043264',  # G=12.71, P=2.8064d
    '2029662352793694208',  # G=12.19, P=2.8323d
]

TAP_SYNC = 'https://gea.esac.esa.int/tap-server/tap/sync'
def tap_sync(sql):
    data = urllib.parse.urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=sql)).encode('utf-8')
    req = urllib.request.Request(TAP_SYNC, data=data)
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read().decode('utf-8')

os.makedirs('teams/gemini/cache/gaia', exist_ok=True)
print('Fetching gaia_source via sync TAP...')
try:
    src_csv = tap_sync(f"SELECT source_id,ra,dec,parallax,parallax_error,pmra,pmdec,phot_g_mean_mag,bp_rp,ruwe,radial_velocity,radial_velocity_error,rv_nb_transits,vbroad FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(CAND9)})")
    open('teams/gemini/cache/gaia/cand9_source.csv', 'w', encoding='utf-8').write(src_csv)
    print(src_csv)
except urllib.error.HTTPError as e:
    print('sync err:', e.code, e.read().decode('utf-8', errors='replace')[:400])

try:
    veb_csv = tap_sync(f"SELECT * FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN ({','.join(CAND9)})")
    open('teams/gemini/cache/gaia/cand9_veb.csv', 'w', encoding='utf-8').write(veb_csv)
    print('vari_eclipsing_binary rows:', len(veb_csv.splitlines())-1)
except urllib.error.HTTPError as e:
    print('veb err:', e.code, e.read().decode('utf-8', errors='replace')[:300])

def dl_batch(ids, rtype, subdir):
    os.makedirs(f'teams/gemini/cache/gaia/{subdir}', exist_ok=True)
    need = [s for s in ids if not os.path.exists(f'teams/gemini/cache/gaia/{subdir}/{s}.csv')]
    if not need:
        return
    params = dict(ID=','.join(need), RELEASE='Gaia DR4', RETRIEVAL_TYPE=rtype, FORMAT='csv')
    if rtype != 'EPOCH_PHOTOMETRY':
        params['DATA_STRUCTURE'] = 'DATAMODEL_STANDARD'
    url = 'https://gea.esac.esa.int/data-server/data?' + urllib.parse.urlencode(params)
    for _ in range(3):
        try:
            raw = urllib.request.urlopen(url, timeout=240).read()
            if raw[:2] == b'PK':
                z = zipfile.ZipFile(io.BytesIO(raw))
                # For EPOCH_SPECTRUM_RVS there can be multiple files or one zip; save zip or per-star csv!
                if rtype == 'EPOCH_SPECTRUM_RVS':
                    open(f'teams/gemini/cache/gaia/{subdir}/batch.zip', 'wb').write(raw)
                    print(f'Downloaded {rtype} zip with {len(z.namelist())} files')
                    return
                for nm in z.namelist():
                    for s in need:
                        if s in nm:
                            open(f'teams/gemini/cache/gaia/{subdir}/{s}.csv', 'wb').write(z.read(nm))
                print(f'Downloaded {rtype} for {need}: {len(z.namelist())} files')
                return
        except Exception as e:
            print(f'Retry {rtype} {need}: {e}')
            time.sleep(4)

for i in range(0, len(CAND9), 3):
    batch = CAND9[i:i+3]
    dl_batch(batch, 'EPOCH_PARAMETERS_RVS_SINGLE', 'rvs')
    dl_batch(batch, 'EPOCH_PHOTOMETRY', 'phot')

dl_batch(CAND9[:3], 'EPOCH_SPECTRUM_RVS', 'spec')
print('ALL DOWNLOADS COMPLETE!')
