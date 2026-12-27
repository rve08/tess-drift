
from tclk import *
def tt(tics):
    D=json.load(open(W+'/all.json'));F=W+'/tess.json';O=json.load(open(F)) if os.path.exists(F) else {}
    for t in tics:
        try:
            x,r,s,f,nob=test(t,D[t]);S0=sorted(set(x[:,3]));pr=lambda q:[round(float(np.mean(q[x[:,3]==k]))) for k in S0]
            O[t]=dict(sec=[int(k) for k in S0],n=len(x),rms=float(np.std(r[0])),rms0=float(np.std(r[1])),x=x.tolist(),r=r[0].tolist(),r0=r[1].tolist());json.dump(O,open(F,'w'))
            print(t,'chunks',len(x),'sectors',O[t]['sec'],'| rms with %.0f s, without %.0f s | half-size %.0f s'%(np.std(r[0]),np.std(r[1]),abs(D[t]['tied']['A'])),'with',pr(r[0]),'without',pr(r[1]),flush=True)
        except Exception as e: print(t,repr(e)[:200],flush=True)
