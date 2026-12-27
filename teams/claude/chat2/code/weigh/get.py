exec(open('/home/claude/rv/lib.py').read())
import json
R=list(csv.DictReader(open('/home/claude/rv/le/long_eclipses.csv')));ids=','.join(r['gaia_dr4'] for r in R);O={}
O['nss']=tap(f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids})",tries=40);print(len(O['nss']),flush=True)
O['src']=tap(f"SELECT * FROM gaiadr4.gaia_source WHERE source_id IN ({ids})",tries=40);print(len(O['src']),flush=True)
t=[x['table_name'] for x in tap("SELECT table_name FROM tap_schema.tables WHERE table_name LIKE 'gaiadr4.nss%' OR table_name LIKE 'gaiadr4.astrophys%' OR table_name LIKE 'gaiadr4.binary%'",tries=40)];print(t,flush=True)
for n in t:
    if 'mass' in n or n.endswith('astrophysical_parameters'):
        try: O[n]=tap(f"SELECT * FROM {n} WHERE source_id IN ({ids})",tries=20);print(n,len(O[n]),list(O[n][0])[:60] if O[n] else '',flush=True)
        except BaseException as e: print(n,repr(e)[:200],flush=True)
json.dump(O,open('/home/claude/rv/we/gaia.json','w'));print('OK')
