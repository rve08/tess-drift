"""ASAS-3 (2000-2009) depth of both eclipses for every pair, on the clock set by all TESS sectors; compared with TESS and with Gaia's own depths"""
from hist import *
from concurrent.futures import ProcessPoolExecutor
def clock(T,k):
    """one lap from all TESS sectors: shifts of both eclipses against cycle number"""
    o=ST[k];P=o['P'];t=[];y=[];w=[]
    for r in o['rows']:
        T0=np.median(T.d[(r['sector'],r['src'])][0]) if (r['sector'],r['src']) in T.d else (r['yr']-2014.9335)*365.25
        for i in(0,1):
            q=r.get(f'e{i+1}')
            if q and q['es']<.1*q['s'] and q['s']>.2: t.append(T0);y.append((q['sh']+0)*o['half_h'][i]/24);w.append(1/max(.002,q['es']/q['s']*o['half_h'][i]/24)**2*(1 if r['te']<700 else .3))
    t,y,w=map(np.array,(t,y,w));
    ref=next((v for r in o['rows'] for v in [r] if f"{r['sector']}{r['src']}"==o['ref']),None);y0=ref['e1']['sh']*o['half_h'][0]/24 if ref and ref.get('e1') else np.median(y)
    y=y0+((y-y0+P/2)%P-P/2);d=(T.cen[1]-T.cen[0])*P
    if T.dep[1]>.75*T.dep[0]:      # two equal eclipses can be swapped between sectors
        C=np.array([y,y-d,y+d,y+P-d,y-P+d]);y=C[np.argmin(abs(C-y0),0),np.arange(len(y))]
    if len(t)<3 or np.ptp(t)<300: return None
    m=np.sum(w*t)/w.sum();
    for _ in range(3):
        X=np.c_[np.ones(len(t)),t-m];c=np.linalg.lstsq(X*np.sqrt(w)[:,None],y*np.sqrt(w),rcond=None)[0];r=y-X@c;s=1.4826*np.median(abs(r))+.0005;w=w/(1+(r/s/4)**2)
    return P*(1+c[1]),m,c[0],float(s*24)   # lap, date of the reference, shift there (days)
def one(k):
    try:
        T=Two(k);T.master();o=ST[k];P0=o['P'];c=clock(T,k);O=tele(k)
        if 'ASAS-3 V' not in O: return k,dict(fail='no ASAS-3')
        t,m=O['ASAS-3 V']
        if c is None: return k,dict(fail='clock')
        P,tm,sh,s=c
        # template phases are t/P0 ; at tm the pair is later by sh. make the same phase with lap P
        n=(tm/P0)%1;E=tm+sh-n*P if False else tm-((tm-sh)/P0%1)*P
        a=fitdepth(T,t,m,P,E,rng=(.8,65));y=YR(t);H=[]
        for lo,hi in((2000,2005),(2005,2010.5)):
            j=(y>=lo)&(y<hi)
            if j.sum()>50: H.append(fitdepth(T,t[j],m[j],P,E,a['sh'],rng=(.25,11)))
        # luck: same fit at 40 wrong places in the lap
        F=[]
        for f in np.linspace(.06,.94,40):
            if min(abs((f+.5)%1-.5),abs((f-(T.cen[1]-T.cen[0])+.5)%1-.5),abs((f+(T.cen[1]-T.cen[0])+.5)%1-.5))<2.5*max(T.half): continue
            b=fitdepth(T,t,m,P,E+f*P,rng=(.8,17));F.append(b['s'])
        return k,dict(P=P,P0=P0,clock_h=s,V=len(t),a=a,H=H,F=F,dep=T.dep,ref=o['ref'])
    except Exception as e: return k,dict(fail=repr(e)[:100])
if __name__=='__main__':
    K=[k for k in ST if os.path.exists(D+f'a3/{k}.txt')];O={}
    with ProcessPoolExecutor(2) as ex:
        for k,r in ex.map(one,K,chunksize=4): O[k]=r
    json.dump(O,open(D+'old.json','w'));print(len(K),sum('fail' in r for r in O.values()))
