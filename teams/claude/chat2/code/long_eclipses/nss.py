import sys;sys.path.insert(0,'/home/claude/rv');exec(open('/home/claude/rv/lib.py').read())
import csv,json
G=[r['gaia_dr4'] for r in csv.DictReader(open('/home/claude/rv/g2t/list.csv'))];O=[]
C='source_id,solution_type,period,period_error,t_periastron,t_periastron_error,eccentricity,eccentricity_error,arg_periastron,arg_periastron_error,inclination,inclination_error,semi_amplitude_primary,semi_major_axis,parallax,significance,gof'
for n in('nss_two_body_orbit','nss_two_body_orbit_supp'):
    for i in range(0,len(G),150):
        ids=','.join(G[i:i+150])
        try: x=tap(f"SELECT {C} FROM gaiadr4.{n} WHERE source_id IN ({ids})",tries=8)
        except Exception as e: print(n,i,repr(e)[:300],flush=True);continue
        for r in x: r['table']=n
        O+=x;print(n,i,len(x),flush=True)
json.dump(O,open('/home/claude/rv/le/nss_all.json','w'))
