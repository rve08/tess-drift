"""TESS clock and weights for list 2"""
import sys;sys.path.insert(0,'/home/claude/rv/nh')
import t5,t3;from t5 import *
def load():
    R={}
    for t in('2','2c'):
        if os.path.exists(D+f'res_{t}.json'): R.update(json.load(open(D+f'res_{t}.json')))
    return R
def setup2():
    R=load();T=json.load(open(D+'tic2.json')) if os.path.exists(D+'tic2.json') else {}
    for s,r in R.items():
        o=r.get('t2') or {}
        if 'p' not in o: continue
        n=f'nh{s}';tic=(T.get(s) or {}).get('tic');sl.BY[n]=dict(gaia_dr4=n,tic=tic,P_in=M[s]['P_in'],ra=M[s]['ra'],dec=M[s]['dec']);LC[n]=light(s)
        if tic and len([f for f in os.listdir(t3.L+tic) if f.endswith('.fits')] if os.path.exists(t3.L+tic) else [])>0: TS[n]=(tic,t3.L)
        f=sl.G+f'cache/slide/{n}.npz';z=dict(np.load(f));p=o['p'];q=json.loads(str(z['sol']));b=dict(q=[p[0]*1000,p[1],p[3],p[2]])
        if q[0]!=b: z['sol']=json.dumps([b]+q[:3]);np.savez(f,**z)
    return R,T
R2,T2=setup2()
def tessgo(s):
    o=R2[s]['t2'];return t3.go((s,T2[s]['tic'],M[s]['P_in'],float(M[s]['ra']),float(M[s]['dec']),o['p'],o['K'],o['P']))
def both(s):
    out=dict(gaia_dr4=s)
    if f'nh{s}' in TS: out['tess']=tessgo(s)[1]
    out['main']=run((f'nh{s}',False,True))[1]
    if f'nh{s}' in TS: out['gaiaonly']=run((f'nh{s}',True,False))[1]
    return s,out
