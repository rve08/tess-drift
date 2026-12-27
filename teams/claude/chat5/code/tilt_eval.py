# Verdicts of the third search (RULE_depth_changes.md)
import sys,json;sys.path.insert(0,'code')
from fine_search import *
def comb(sec,which=None):
    """tilt change per sector; p and s combined by weight, or one of them"""
    d={}
    for ty,s,t,v,e,A,n in sec:
        if which and ty!=which:continue
        if not (np.isfinite(v) and np.isfinite(e) and e>0):continue
        d.setdefault(s,[]).append((t,v,e))
    o=[]
    for s in sorted(d):x=np.array(d[s]);w=1/x[:,2]**2;o.append((s,x[:,0].mean(),(w*x[:,1]).sum()/w.sum(),1/np.sqrt(w.sum())))
    return np.array(o)
def verdict(r,Q,n=10000,shuf=0):
    if 'err' in r or not r.get('sec'):return None
    c=comb(r['sec']);
    if len(c)<8:return None
    med=np.median(c[:,3]);c=c[c[:,3]<8*med];t,y,e=c[:,1],c[:,2],np.hypot(c[:,3],.15*med)
    if shuf:k=np.random.default_rng(int(r['tic'])*13+shuf).permutation(len(y));y,e=y[k],e[k]
    p,b,s,j=slope_p(t,y,e,n,int(r['tic'])%2**31+shuf);o=dict(tic=r['tic'],P=r['P'],n=len(c),rate=b,rate_err=s,p=p,scatter=j)
    if shuf:return o
    for ty in 'ps':
        q=comb(r['sec'],ty);
        if len(q)>=5:m=np.median(q[:,3]);q=q[q[:,3]<8*m];_,bb,ss,_=slope_p(q[:,1],q[:,2],np.hypot(q[:,3],.15*m),200,1);o['rate_'+ty],o['err_'+ty]=bb,ss
    ch={m:r.get('chi_'+m,np.nan) for m in('tilt','light','turn','J','size')};o.update({'chi_none':r['chi0'],**{'chi_'+k:v for k,v in ch.items()},'npts':r['n'],'restless':Q.get(r['tic'],np.nan),'b':r['ci']/r['r1']*(1),'r1':r['r1'],'k':r['k'],'J':r['J'],'f3':r['f3'],'h':r['h'],'i':float(np.degrees(np.arccos(r['ci'])))})
    best=min([v for v in ch.values() if np.isfinite(v)]+[r['chi0']]);o['fits']=best/r['n']<3;o['tilt_best']=bool(np.isfinite(ch['tilt']) and ch['tilt']==min(v for v in ch.values()))
    o['same']=bool('rate_s' in o and o['rate_p']*o['rate_s']>0 and abs(o['rate_p']-o['rate_s'])<3*np.hypot(o['err_p'],o['err_s']))
    sig=o['fits'] and p<=.001 and o['same'] and o['tilt_best'];o['verdict']='tilting' if sig and o['restless']<=.03 else 'possible' if sig else '';return o
if __name__=='__main__':
    R=json.load(open('out/tilt_all.json'));Q=dict(pd.read_csv('out/quiet.csv')[['tic','restless']].values);V=pd.DataFrame([v for v in (verdict(r,Q) for r in R) if v]);V.to_csv('out/tilt_verdict.csv',index=False)
    pd.set_option('display.width',260);pd.set_option('display.max_columns',50);print(len(R),'results,',len(V),'judged, model fits',int(V.fits.sum()));c=['tic','P','n','rate','rate_err','p','rate_p','err_p','rate_s','err_s','chi_none','chi_tilt','chi_light','chi_turn','chi_J','chi_size','npts','restless','i','fits','same','tilt_best','verdict']
    print('median error of the tilt rate (deg per 1000 d):',V[V.fits].rate_err.median());print(V[(V.verdict!='')].sort_values('p')[c].round(4).to_string());print('\np<=0.001 but failing something');print(V[(V.p<=.001)&(V.verdict=='')][c].round(4).to_string())
    if len(sys.argv)>1:
        N=int(sys.argv[1]);G=[r for r in R if r['tic'] in set(V.tic[V.fits])];k=sum((verdict(r,Q,2000,s) or dict(p=1))['p']<=.001 for s in range(1,N+1) for r in G);print(f'{N} shuffled copies of {len(G)} stars: p<=0.001 in {k}, before the other conditions: {k/N:.2f} per search')
