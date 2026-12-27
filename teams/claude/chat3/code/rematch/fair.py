"""Fair control: all of our 411 stars with four-team times, one method for everybody, flagged stars included."""
from gtest import *
from scipy.stats import fisher_exact
A=set(plan['A']);O=set(plan['O']);acc={r['tic']:float(r['significance'] or 0) for f in('multi','acc') for r in json.load(open(GD+f+'.json'))}
res=json.load(open(GD+'resolved.json'))['one']
def f(t):
    try:
        S,_=channels(merge(T[t]));sea=np.r_[0,np.cumsum(np.diff(S[:,0])>200)]
        if len(S)<7 or sea.max()<1:return None
        r=bend(t);r['pass']=r['p']<.002 and r['b'] and r['c'] is not False and r['d'] and r['e'];return r
    except Exception:return None
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    X=[t for t in T if t in res]
    with ProcessPoolExecutor(2) as ex:R=[r for r in ex.map(f,X,chunksize=4) if r]
    pickle.dump(R,open('fair.pkl','wb'))
    for name,cond in(('all rules',lambda r:r['pass']),('p<.002 and survives dropping a sector',lambda r:r['p']<.002 and r['d'])):
        P=[r for r in R if r['tic'] in A and acc.get(r['tic'],0)>10];C=[r for r in R if r['tic'] not in A and r['tic'] not in O];a,b=sum(map(cond,P)),sum(map(cond,C));print(name,'| pulled %d of %d = %.0f%% | not listed %d of %d = %.0f%%'%(a,len(P),100*a/len(P),b,len(C),100*b/len(C)),'Fisher p = %.1e'%fisher_exact([[a,len(P)-a],[b,len(C)-b]],alternative='greater')[1])
