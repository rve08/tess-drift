import sys,json;sys.path.insert(0,'/home/claude/rv/nh')
from atap import atap
P=json.load(open('plan.json'));U={u['tic']:u for k in 'FNE' for u in P[k]}
from concurrent.futures import ThreadPoolExecutor
def q(t):
    u=U[t];return t,atap(f"select source_id,ra,dec,phot_g_mean_mag as g,bp_rp,parallax,distance(point({u['ra']},{u['dec']}),point(ra,dec))*3600 as sep from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle({u['ra']},{u['dec']},0.0175)) and phot_g_mean_mag<{u['G']+4}")
R={}
with ThreadPoolExecutor(4) as ex:
    for t,r in ex.map(q,sys.argv[1:]):
        R[t]=r;print(t,U[t]['G']);
        for x in sorted(r,key=lambda x:float(x['sep']))[:9]: print('   ',x['source_id'],'%.2f"'%float(x['sep']),'G',x['g'][:6],'plx',x['parallax'][:6],'bp-rp',x['bp_rp'][:5])
json.dump(R,open('nb.json','w'))
