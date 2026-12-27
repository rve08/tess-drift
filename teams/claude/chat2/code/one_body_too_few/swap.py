"""Gaia's clock of 20 other stars on each star's times; plants in stars that fit"""
from run import *
import fit
def sw(a):
    k,L,others,own=a;t,y,e,ec=arr(L);ec=ec.astype(int);W2[k]=own[2];o=[];r0=solve(t,y,e,ec,k,'1')
    for q in others:
        z=solve(t,y,e,ec,q,'1');n=len(t);es=s_err(t,y,e,ec,q,z,max(1,np.sqrt(z['chi']/max(1,n-z['nk']))));s=abs(z['c'][-1]);o.append((float(s),float(es),float(z['chi']/r0['chi'])))
    return k,o
if __name__=='__main__':
    R=json.load(open(D+'r5.json'));K=[k for k,r in R.items() if 'fail' not in r and r['seas']>=4 and r['es']<=.25];F=[k for k in K if R[k]['bic'][0]-min(R[k]['bic'][1:])<=10];rng=np.random.default_rng(7);J=[]
    for k in F: J.append((k,R[k]['L'],[str(x) for x in rng.choice([q for q in S if q!=k],20,replace=False)],(0,0,R[k]['w2'])))
    with ProcessPoolExecutor(1) as ex: Q=dict(ex.map(sw,J))
    a=[x for v in Q.values() for x in v];fine=[.9-3*e<=s<=3 and e<=.25 for s,e,c in a];good=[f and c<=1.5 for f,(s,e,c) in zip(fine,a)]
    print(len(F),'pairs that fit; wrong clocks:',len(a),'size fine by accident %.0f%%'%(100*np.mean(fine)),'size fine and as good a fit (chi2 up to 1.5 times the own) %.1f%%'%(100*np.mean(good)),'median chi2 ratio %.0f'%np.median([c for s,e,c in a]))
