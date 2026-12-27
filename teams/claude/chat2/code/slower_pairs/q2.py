import sys,json,os,numpy as np;sys.path.insert(0,'/home/claude/rv/nh')
from atap import atap
from concurrent.futures import ThreadPoolExecutor
E={x['source_id']:x for x in json.load(open('/home/claude/rv/nh/eb_all.json'))};S={x['source_id'] for x in json.load(open('/home/claude/rv/nh/src_all.json'))}
ids=sorted(s for s in S if s in E and .65<=1/float(E[s]['frequency'])<2)
def run(tab,cols,key,L,name,n=3000,wh=''):
    f=f'nss_{name}.json'
    if os.path.exists(f): return json.load(open(f))
    def one(i):
        for k in range(3):
            r=None
            try: r=atap(f"select {cols} from {tab} where {key} in ({','.join(L[i:i+n])}){wh}",600)
            except Exception as x: r=repr(x)
            if isinstance(r,list): return r
            print(name,i,r[:200],flush=True)
        return None
    with ThreadPoolExecutor(4) as p: R=list(p.map(one,range(0,len(L),n)))
    if any(r is None for r in R): print(name,'INCOMPLETE');return None
    R=[x for r in R for x in r];json.dump(R,open(f,'w'));print(name,len(R),flush=True);return R
if __name__=='__main__':
    print(len(ids));run('gaiadr4.nss_two_body_orbit','source_id,solution_type,period,eccentricity','source_id',ids,'tb4');run('gaiadr4.nss_acceleration_astro','source_id,solution_type','source_id',ids,'ac4')
    n=run('gaiadr4.dr3_neighbourhood','source_id,dr3_source_id,angular_distance','source_id',ids,'n3',n=3000,wh=' and angular_distance<150')
    L=sorted({x['dr3_source_id'] for x in n})
    for k,t,c in(('tb3','nss_two_body_orbit',',period,eccentricity'),('ac3','nss_acceleration_astro',''),('nl3','nss_non_linear_spectro',''),('vf3','nss_vim_fl','')): run('gaiadr3.'+t,'source_id,nss_solution_type'+c,'source_id',L,k)
