import sys,json;sys.path.insert(0,'/home/claude/rv/nh')
from atap import atap
P=json.load(open('plan.json'));U={u['tic']:u for k in 'FNE' for u in P[k]};T=['353151196','421256472','270848701','322159738','170740143'];ids=','.join(U[t]['id'] for t in T)
r=atap(f"select * from gaiadr4.nss_two_body_orbit where source_id in ({ids})");json.dump(r,open('nss5.json','w'))
s=atap(f"select * from gaiadr4.gaia_source where source_id in ({ids})");json.dump(s,open('src5.json','w'))
if isinstance(r,list):
    print([k for k in r[0] if 'bias' in k or 'flag' in k or 'mass' in k or 'flux' in k])
    for x in r: print(x['source_id'],x['solution_type'],x['period'],x.get('tentative_parallax_bias'),x.get('parallax'),x.get('parallax_error'),x.get('semi_major_axis'),x.get('semi_major_axis_error'),x.get('flags'))
else: print(r)
if isinstance(s,list):
    print([k for k in s[0] if 'teff' in k or 'ruwe' in k or 'ag_' in k or 'dist' in k or 'ebpmin' in k])
    for x in s: print(x['source_id'],{k:x[k] for k in x if ('teff' in k or 'ag_' in k or 'ebpmin' in k or k in('ruwe','bp_rp','parallax','parallax_error','pmra','pmdec','l','b')) and x[k]})
