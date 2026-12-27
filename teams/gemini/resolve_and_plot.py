import json, urllib.request, urllib.parse
import numpy as np, pandas as pd

# 1. Get coordinates for top prograde benchmarks too via Gaia TAP sync
TAP_SYNC = 'https://gea.esac.esa.int/tap-server/tap/sync'
def tap_sync(sql):
    data = urllib.parse.urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=sql)).encode('utf-8')
    return urllib.request.urlopen(urllib.request.Request(TAP_SYNC, data=data), timeout=90).read().decode('utf-8')

BENCH = ['2026062659135117184', '6489238672751420160', '3030977013710528768', '5267716679183867264']
try:
    b_csv = tap_sync(f"SELECT source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,ruwe,vbroad FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(BENCH)})")
    open('teams/gemini/cache/gaia/bench_source.csv', 'w', encoding='utf-8').write(b_csv)
    print('Benchmarks:\n', b_csv)
except Exception as e:
    print('bench tap err:', e)

# 2. Query MAST TIC API for TIC + HIP + TYC + 2MASS IDs of our key stars!
def mast_tic(ra, dec, rad_deg=0.003):
    req_obj = {
        'service': 'Mast.Catalogs.Filtered.Tic.Position',
        'format': 'json',
        'params': {
            'columns': 'ID,HIP,TYC,TWOMASS,Tmag,Teff,rad,mass,ra,Dec',
            'filters': [],
            'ra': float(ra),
            'dec': float(dec),
            'radius': float(rad_deg)
        }
    }
    data = urllib.parse.urlencode({'request': json.dumps(req_obj)}).encode('utf-8')
    raw = urllib.request.urlopen(urllib.request.Request('https://mast.stsci.edu/api/v0/invoke', data=data), timeout=40).read().decode('utf-8')
    d = json.loads(raw).get('data', [])
    d.sort(key=lambda r: (r.get('Tmag') or 99))
    return d[:2]

all_src = pd.concat([
    pd.read_csv('teams/gemini/cache/gaia/cand9_source.csv', dtype={'source_id': str}),
    pd.read_csv('teams/gemini/cache/gaia/bench_source.csv', dtype={'source_id': str}) if __import__('os').path.exists('teams/gemini/cache/gaia/bench_source.csv') else pd.DataFrame()
], ignore_index=True)

tic_rows = []
for _, r in all_src.iterrows():
    try:
        hits = mast_tic(r['ra'], r['dec'])
        h0 = hits[0] if hits else {}
        print(f"Gaia {r['source_id']} (G={r['phot_g_mean_mag']:.2f}): TIC {h0.get('ID')} | HIP {h0.get('HIP')} | TYC {h0.get('TYC')} | Teff={h0.get('Teff')} | R={h0.get('rad')}")
        tic_rows.append(dict(source_id=r['source_id'], tic=h0.get('ID'), hip=h0.get('HIP'), tyc=h0.get('TYC'), Teff_tic=h0.get('Teff'), R_tic=h0.get('rad')))
    except Exception as e:
        print(f"Gaia {r['source_id']} MAST err: {e}")
pd.DataFrame(tic_rows).to_csv('teams/gemini/cache/gaia/tic_crossmatch.csv', index=False)
