# Second, finer search of RULE_depth_changes.md: small common trends in the durations and depths of both eclipses of quiet pairs
import sys;sys.path.insert(0,'code')
from tilt_search import *
from scipy.stats import chi2
from multiprocessing import Pool
def slope_p(t,y,e,n,seed):
    """weighted straight line with fitted extra scatter; two-sided p from shuffles; slope per 1000 d and its error"""
    s=jitter(y,e);w=1/(e*e+s*s);x=(t-t.mean())/1000;rng=np.random.default_rng(seed)
    def b(Y,W):sw=W.sum(1);mx=(W*x).sum(1)/sw;my=(W*Y).sum(1)/sw;sxx=(W*(x-mx[:,None])**2).sum(1);return (W*(x-mx[:,None])*(Y-my[:,None])).sum(1)/sxx,sxx
    o,sxx=b(y[None],w[None]);z=abs(o[0])*np.sqrt(sxx[0]);c=0
    for k in range(0,n,2000):P=np.argsort(rng.random((min(2000,n-k),len(y))),1);q,sx=b(y[P],w[P]);c+=int((np.abs(q)*np.sqrt(sx)>=z-1e-12).sum())
    m=y-o[0]*x;s2=jitter(m,e);w2=1/(e*e+s2*s2);mx=(w2*x).sum()/w2.sum();sx2=(w2*(x-mx)**2).sum();my=(w2*y).sum()/w2.sum();b2=(w2*(x-mx)*(y-my)).sum()/sx2
    return (c+1)/(n+1),float(b2),float(1/np.sqrt(sx2)),float(s2)
def fisher(a,b):return float(chi2.sf(-2*(np.log(a)+np.log(b)),4))
def one(a):
    t,d,n,sh=a;r=dict(tic=t);rng=np.random.default_rng(int(t)*7+sh)
    pm=None
    for ty in 'ps':
        q=d[d.type==ty].sort_values('sector')
        if sh:                                              # shuffled sectors: values of width and depth stay together
            t0=q.t.values.copy();q=q.iloc[rng.permutation(len(q))].copy();q['t']=t0
        for k in('lnw','lnS'):
            z,y,e=series(q,k)
            if len(z)<8 or np.ptp(z.t.values)<700:return None
            p,b,s,j=slope_p(z.t.values,y,e,n,int(t)%2**31+sh);r.update({f'{k}_{ty}_p':p,f'{k}_{ty}':b*100,f'{k}_{ty}_e':s*100,f'{k}_{ty}_j':j*100})
    r['Fw']=fisher(r['lnw_p_p'],r['lnw_s_p']);r['Fd']=fisher(r['lnS_p_p'],r['lnS_s_p']);sg=[np.sign(r[k]) for k in('lnw_p','lnw_s','lnS_p','lnS_s')]
    r['tilt']=bool(r['Fw']<=.001 and r['Fd']<=.001 and abs(sum(sg))==4);r['turn']=bool(r['Fw']<=.001 and sg[0]*sg[1]<0);return r
if __name__=='__main__':
    W=pd.read_csv('out/width.csv');g=W.groupby('tic').oor.median();Q=set(g[g<.015].index);c=W.groupby(['tic','type']).size().unstack(fill_value=0);Q=[t for t in Q if c.loc[t].get('p',0)>=8 and c.loc[t].get('s',0)>=8]
    J=[(t,W[W.tic==t],10000,0) for t in sorted(Q)]
    with Pool(2) as p:R=pd.DataFrame([r for r in p.map(one,J,chunksize=4) if r])
    R=R.merge(EL[['tic','period_d','tmag']],on='tic').merge(W[W.type=='p'].groupby('tic').agg(n=('t','size'),dp=('depth0','first'),oor=('oor','median')).reset_index(),on='tic').merge(W[W.type=='s'].groupby('tic').agg(ds=('depth0','first')).reset_index(),on='tic');R['cls']=R.tic.map(dict(zip(FL.tic,FL['class']))).fillna('')
    R.to_csv('out/fine_search.csv',index=False);pd.set_option('display.width',260);print('quiet pairs searched',len(R));cols=['tic','period_d','tmag','n','dp','ds','oor','cls']+[f'{k}_{ty}{x}' for k in('lnw','lnS') for ty in 'ps' for x in('','_e','_p')]+['Fw','Fd']
    print('TILT LEADS');print(R[R.tilt].sort_values('Fw')[cols].round(4).to_string());print('TURNING ORBIT LEADS');print(R[R.turn].sort_values('Fw')[cols].round(4).to_string())
    print('widths change, same sign, but depth rule not met');print(R[(R.Fw<=.001)&~R.tilt&~R.turn][cols].round(4).to_string())
    if len(sys.argv)>1:
        N=int(sys.argv[1]);D={t:W[W.tic==t] for t in R.tic};a=b=0
        with Pool(2) as p:
            for s in range(1,N+1):
                q=[r for r in p.map(one,[(t,D[t],2000,s) for t in R.tic],chunksize=16) if r];a+=sum(r['tilt'] for r in q);b+=sum(r['turn'] for r in q)
        print(f'false alarms in {N} shuffled copies of {len(R)} stars: tilt {a}, turning {b}  -> expected per search {a/N:.3f} and {b/N:.3f}')
