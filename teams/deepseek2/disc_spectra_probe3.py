import requests, time

TAP = 'https://gea.esac.esa.int/tap-server/tap/sync'
def q(sql):
    r = requests.post(TAP, data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'QUERY': sql}, timeout=120)
    return r.text

print('=== gaia_source xp/spectrum/has flags cols ===')
t = q("SELECT column_name, description FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.gaia_source' AND (column_name LIKE '%xp%' OR column_name LIKE '%rvs%' OR column_name LIKE 'has_%' OR column_name LIKE '%spect%')")
print(t[:3000])
print('=== xp_summary cols ===')
t = q("SELECT column_name, description, unit FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.xp_summary'")
print(t[:8000])
print('=== all_source_flags cols with xp/rvs/spect ===')
t = q("SELECT column_name, description FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.all_source_flags' AND (column_name LIKE '%xp%' OR column_name LIKE '%rvs%' OR column_name LIKE '%spect%' OR column_name LIKE '%phot%' OR column_name LIKE '%epoch%')")
print(t[:4000])

print('=== data-server probes ===')
base = 'https://gea.esac.esa.int/data-server/data'
for typ in ['MEAN_SPECTRUM_BP', 'MEAN_SPECTRUM_RP', 'MEAN_SPECTRUM_XP', 'XP_CONTINUOUS',
            'MEAN_SPECTRUM_RVS', 'EPOCH_SPECTRUM_RVS', 'EPOCH_SPECTRA', 'MEAN_SPECTRA_BP', 'MEAN_SPECTRA_RP',
            'MEAN_SPECTRUM_BLUE', 'MEAN_SPECTRUM_RED', 'EPOCH_SPECTRUM_BP', 'EPOCH_SPECTRUM_RP']:
    for params in [dict(ID='5404908173836312448', RELEASE='Gaia DR4', RETRIEVAL_TYPE=typ, FORMAT='csv', DATA_STRUCTURE='DATAMODEL_STANDARD')]:
        try:
            r = requests.get(base, params=params, timeout=(10, 25), stream=True)
            first = next(r.iter_content(300), b'')
            print(typ, r.status_code, r.headers.get('content-type'), len(first), repr(first[:120]))
            r.close()
        except Exception as e:
            print(typ, 'ERR', repr(e)[:160])
for u in ['https://gea.esac.esa.int/data-server/capabilities',
          'https://gea.esac.esa.int/data-server/datalink/capabilities',
          'https://gea.esac.esa.int/data-server/availability']:
    try:
        r = requests.get(u, timeout=20)
        print('URL', u, r.status_code, len(r.content), r.text[:300])
    except Exception as e:
        print('URL', u, 'ERR', repr(e)[:160])
