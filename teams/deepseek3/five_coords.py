import requests, time, json
import pandas as pd

# five TICs and their Gaia DR4 source ids (from the public star catalogue; source ids given in chat5 code)
G = {'458740670': '5351127310598407680',
     '271186951': '5329659041142860032',
     '414475823': '5880732619728164736',
     '466187603': '5240486208614271488',
     '29046597': '5328736825763543680'}
ids = ','.join(G.values())
q = f"SELECT source_id, ra, dec, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, parallax FROM gaiadr4.gaia_source WHERE source_id IN ({ids})"
r = requests.get('https://gea.esac.esa.int/tap-server/tap/sync',
                 params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q, PHASE='RUN'), timeout=120)
print(r.status_code, r.text[:2000])
d = pd.io.common.StringIO(r.text)
df = pd.read_csv(d)
print(df.to_string())
rev = {v: k for k, v in G.items()}
df['tic'] = df.source_id.astype(str).map(rev)
df.to_csv('teams/deepseek3/five_stars_coords.csv', index=False)
print(df[['tic', 'ra', 'dec']].to_string(index=False))
