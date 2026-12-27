"""Fetch Gaia DR4 NSS orbits + source info for the ten kill-the-eight TICs, one source at a time."""
import json, pathlib, time
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "kill_the_eight" / "gaia"
OUT.mkdir(parents=True, exist_ok=True)
URL = 'https://gea.esac.esa.int/tap-server/tap/sync'


def tap(q, name):
    f = OUT / name
    if f.exists() and f.stat().st_size > 100:
        try:
            j = json.loads(f.read_text())
            if 'data' in j:
                return j
        except Exception:
            pass
    for attempt in range(25):
        try:
            r = requests.get(URL, params={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'json', 'QUERY': q}, timeout=240)
            if r.status_code == 200 and r.text.lstrip().startswith('{'):
                j = r.json()
                if 'data' in j:
                    f.write_text(r.text)
                    return j
            print('tap status', r.status_code, r.text[:80].replace('\n', ' '), flush=True)
            if r.status_code == 400:
                raise RuntimeError('ADQL error for ' + name + ': ' + r.text[:800])
        except Exception as e:
            print('tap err', repr(e)[:150], flush=True)
        time.sleep(min(5 + 3 * attempt, 30))
    raise RuntimeError('tap failed for ' + name)


meta = pd.read_csv(TEAM / "cache" / "kill_the_eight" / "tic_meta.csv", dtype={'GAIA': str, 'tic': str})

cols = ('source_id, solution_type, original_solution_types, subtype, gof, significance, efficiency, bic, flags, '
        'parallax, parallax_error, period, period_error, t_periastron, t_periastron_error, eccentricity, eccentricity_error, '
        'inclination, inclination_error, arg_periastron, arg_periastron_error, pos_ascending_node, pos_ascending_node_error, '
        'semi_major_axis, semi_major_axis_error, a_thiele_innes, a_thiele_innes_error, b_thiele_innes, b_thiele_innes_error, '
        'f_thiele_innes, f_thiele_innes_error, g_thiele_innes, g_thiele_innes_error, astrometric_jitter, ref_flux_g, '
        'rv_used, rv_used_in_astrometry, rv_n_obs_primary, rv_n_good_obs_primary, rv_n_obs_secondary, rv_n_good_obs_secondary')

nss_rows = []
src_rows = []
eb_rows = []
for i, r in meta.iterrows():
    sid = str(r.GAIA)
    j = tap(f"SELECT {cols} FROM gaiadr4.nss_two_body_orbit WHERE source_id={sid}", f'nss_{sid}.json')
    d = pd.DataFrame(j['data'], columns=[m['name'] for m in j['metadata']])
    nss_rows.append(d)
    print(sid, r.tic, 'NSS rows', len(d), flush=True)
    if len(d):
        print(d[['source_id', 'solution_type', 'subtype', 'period', 'period_error', 'eccentricity',
                 't_periastron', 'inclination', 'arg_periastron', 'semi_major_axis', 'parallax',
                 'significance', 'gof', 'flags']].to_string(index=False), flush=True)
    j2 = tap(f"SELECT source_id, ref_epoch, ra, dec, phot_g_mean_mag, phot_g_mean_flux, phot_g_mean_flux_error, "
             f"parallax, parallax_error, ruwe, phot_variable_flag FROM gaiadr4.gaia_source "
             f"WHERE source_id={sid}", f'source_{sid}.json')
    s = pd.DataFrame(j2['data'], columns=[m['name'] for m in j2['metadata']])
    src_rows.append(s)
    print('   source', s.to_dict('records'), flush=True)
    try:
        j3 = tap(f"SELECT * FROM gaiadr4.vari_eclipsing_binary WHERE source_id={sid}", f'vari_eb_{sid}.json')
        e = pd.DataFrame(j3['data'], columns=[m['name'] for m in j3['metadata']])
        eb_rows.append(e)
        print('   vari_eb cols', e.columns.tolist(), 'rows', len(e), flush=True)
        if len(e):
            print(e.to_string(index=False)[:1000], flush=True)
    except Exception as ex:
        print('   vari_eb failed', repr(ex)[:200], flush=True)

g = pd.concat(nss_rows, ignore_index=True)
g.to_csv(OUT / 'nss.csv', index=False)
s = pd.concat(src_rows, ignore_index=True)
s.to_csv(OUT / 'source.csv', index=False)
if eb_rows:
    e = pd.concat(eb_rows, ignore_index=True)
    e.to_csv(OUT / 'vari_eb.csv', index=False)
print('done', len(g), 'nss rows', flush=True)
