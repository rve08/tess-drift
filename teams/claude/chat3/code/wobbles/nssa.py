from tapa import atap
import json,sys
ids=json.load(open(sys.argv[1]));inv={str(v):k for k,v in ids.items()};L=','.join(map(str,ids.values()));out={}
for t in('nss_two_body_orbit','nss_resolved_pair','nss_acceleration_astro','nss_non_linear_spectro','resolved_pair_orbit','nss_multiple_orbits'):
    R=atap(f"SELECT * FROM gaiadr4.{t} WHERE source_id IN ({L})");out[t]=R;print('##',t,None if R is None else len(R),flush=True)
    for r in R or []:print('  ',inv.get(r['source_id']),{k:(v[:11]) for k,v in r.items() if v and k not in('source_id','solution_id','bit_index') and 'corr' not in k and not k.startswith(('ra','dec','pmra','pmdec')) and 'thiele' not in k},flush=True)
    json.dump(out,open(sys.argv[2],'w'))
