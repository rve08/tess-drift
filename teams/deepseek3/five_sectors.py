import requests, pandas as pd, json, time

df = pd.read_csv('teams/deepseek3/five_stars_coords.csv')
out = {}
for _, r in df.iterrows():
    ra, dec = float(r.ra), float(r.dec)
    for k in range(4):
        try:
            rr = requests.get('https://mast.stsci.edu/tesscut/api/v0.1/sector',
                              params=dict(ra=ra, dec=dec), timeout=90)
            print(r.tic, k, rr.status_code, len(rr.text))
            if rr.status_code == 200:
                j = rr.json()
                secs = sorted({int(x['sector']) for x in j.get('results', [])})
                out[str(r.tic)] = secs
                print('  sectors', secs)
                break
        except Exception as e:
            print('err', repr(e)[:200])
        time.sleep(3)
json.dump(out, open('teams/deepseek3/cache/five_sectors.json', 'w'))
