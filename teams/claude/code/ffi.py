import sys,os,io,json,time,warnings,re,numpy as np;warnings.filterwarnings('ignore');sys.path.insert(0,'claude')
import pipeline as p,analyze as a,csv
from astropy.io import fits
from astroquery.mast import Observations
import requests
def get(tic):
    fn=f'ffi/{tic}.json'
    if not os.path.exists(fn):
        for k in range(7):
            try:o=Observations.query_criteria(target_name=str(tic),dataproduct_type='timeseries',provenance_name=['QLP','TESS-SPOC']);break
            except Exception:time.sleep(8)
        L=[(str(r['provenance_name']),int(r['sequence_number']),float(r['t_exptime']),str(r['dataURL'])) for r in o];json.dump(L,open(fn,'w'))
    out=[]
    for pr,s,ex,u in json.load(open(fn)):
        f=f'ffi/{tic}_{pr}_{s}.fits'
        if not os.path.exists(f):
            for k in range(5):
                r=requests.get('https://mast.stsci.edu/api/v0.1/Download/file',params={'uri':u},timeout=90)
                if r.ok and r.content[:6]==b'SIMPLE':open(f,'wb').write(r.content);break
                time.sleep(3)
        if os.path.exists(f):out.append((pr,s,ex,f))
    return out
def template(tic,row):
    """phase template of the 120 s data, aligned with the measured per-sector shifts"""
    z=p.fetch(tic);r=p.solve(z,float(row['period_d']),float(row['t0_btjd']));P,T0,cs=r['P'],r['T0'],r['cs'];tp={}
    for ty,off,pts,hw in(('p',0,r['pri'],r['hw']/24),('s',cs,r['sec'],r['hw']/24)):
        sh={s:np.median([(x[2]-T0-off-x[1]*P) for x in pts if x[0]==s]) for s in {x[0] for x in pts}};X=[];Y=[]
        W=min(2.0*hw,.2*P)
        for s,d in sh.items():
            m=z['s']==s;x=p.ph(z['t'][m],T0+off+d,P);q=np.abs(x)<W;f=z['f'][m][q];x=x[q]
            e=np.abs(x)>1.3*hw
            if e.sum()<20:continue
            f=f/np.polyval(np.polyfit(x[e],f[e],1),x);X.append(x);Y.append(f)
        X=np.concatenate(X);Y=np.concatenate(Y);n=160;ed=np.linspace(-W,W,n+1);i=np.digitize(X,ed)-1;c=(ed[1:]+ed[:-1])/2;m=np.array([np.median(Y[i==k]) if (i==k).sum()>3 else np.nan for k in range(n)]);g=np.isfinite(m);tp[ty]=(c[g],1-m[g],W,hw,off)
    return P,T0,tp
def conv(c,y,ex):
    x=np.linspace(-ex/2,ex/2,15);return np.mean([np.interp(c+q,c,y,left=0,right=0) for q in x],0)
def measure(t,f,ex,P,T0,off,c,d,W,hw,guess=0.):
    """one shift per sector: common shift and depth, own offset+slope for each eclipse"""
    yc=conv(c,d,ex/86400);E=np.round((t-T0-off)/P).astype(int);x=t-T0-off-E*P;q=np.abs(x-guess)<W*.95;E,x,y=E[q],x[q],f[q];ids=[e for e in np.unique(E) if (E==e).sum()>=6 and ((x[E==e]-guess)<-hw*.3).any() and ((x[E==e]-guess)>hw*.3).any()]
    k=np.isin(E,ids);E,x,y=E[k],x[k],y[k]
    if len(ids)<3:return None
    def chi(s,mask=None,ret=False):
        T=np.interp(x-s,c,yc,left=0,right=0);r2=y.copy();T2=T.copy()
        for e in ids:
            m=E==e;M=np.c_[np.ones(m.sum()),x[m]];u,_=np.linalg.qr(M);r2[m]-=u@(u.T@r2[m]);T2[m]-=u@(u.T@T2[m])
        a_=-(T2@(r2*wt))/(T2@(T2*wt));res=r2+a_*T2;return (res,a_) if ret else (res*res*wt).sum()
    wt=np.ones(len(x));G=np.linspace(guess-.012,guess+.012,97)
    for it in range(3):
        C=np.array([chi(s) for s in G]);s0=G[np.argmin(C)];res,a_=chi(s0,ret=True);sg=1.48*np.median(np.abs(res));wt=(np.abs(res)<4*sg).astype(float)
    g=np.linspace(s0-.0012,s0+.0012,25);C=np.array([chi(s) for s in g]);pf=np.polyfit(g-s0,C,2);best=s0-pf[1]/(2*pf[0]);res,a_=chi(best,ret=True);s2=(res**2*wt).sum()/(wt.sum()-2*len(ids)-2)
    # jackknife over eclipses for an honest error
    J=[];allw=wt.copy();grp=np.array_split(np.array(ids),min(10,len(ids)))
    for h in grp:
        wt=allw*(~np.isin(E,h));C=np.array([chi(s) for s in g]);pf=np.polyfit(g-s0,C,2);J.append(s0-pf[1]/(2*pf[0]))
    J=np.array(J);je=np.sqrt((len(J)-1)/len(J)*((J-J.mean())**2).sum());wt=allw
    return best*86400,max(je,np.sqrt(s2/max(pf[0],1e-9)))*86400,a_,len(ids),np.median(t)
if __name__=='__main__':
    rows={r['tic']:r for r in csv.DictReader(open('data/all_eligible.csv'))}
    for tic in sys.argv[1:]:
        P,T0,tp=template(int(tic),rows[tic]);old={(r['type'],int(r['sector'])):(float(r['time_btjd']),float(r['cycle']),float(r['oc_seconds']),float(r['err_seconds'])) for r in csv.DictReader(open('claude/times_extended.csv')) if r['tic']==tic}
        # put everything on the published O-C zero point: regress published oc on (time - T0 - off - cycle*P)
        cal={}
        for ty in 'ps':
            K=[k for k in old if k[0]==ty];
            if len(K)<3:continue
            t=np.array([old[k][0] for k in K]);raw=np.array([(old[k][0]-T0-tp[ty][4]-old[k][1]*P)*86400 for k in K]);oc=np.array([old[k][2] for k in K]);cal[ty]=np.polyfit(t-2700,oc-raw,1)
        print(tic,'P=%.7f'%P,'calibration slopes',{k:np.round(v,4).tolist() for k,v in cal.items()});new={}
        for pr,s,ex,f in sorted(get(tic),key=lambda q:(q[1],q[0])):
            h=fits.open(f);d=h[1].data;n=d.columns.names;t=np.array(d['TIME'],float);qk='QUALITY' if 'QUALITY' in n else None
            fl=next((x for x in('SAP_FLUX','PDCSAP_FLUX','DET_FLUX') if x in n),None)
            if fl is None:print('  sector',s,pr,'skipped: not a light curve file');continue
            y=np.array(d[fl],float);m=np.isfinite(t)&np.isfinite(y)
            if qk:m&=(np.array(d[qk])&(4095 if pr=='QLP' else 65535))==0
            t,y=t[m],y[m]/np.median(y[m])
            if len(t)<100:continue
            ex2=np.median(np.diff(t))*86400;L=[]
            for ty in 'ps':
                if ty not in cal:continue
                r=measure(t,y,ex2,P,T0,tp[ty][4],*tp[ty][:4])
                if r:
                    oc=r[0]+np.polyval(cal[ty],r[4]-2700);o=old.get((ty,s));L.append(f"{ty}: {oc:.0f}+-{r[1]:.0f} (depth x{r[2]:.2f}, {r[3]} ecl)"+(f" vs 120s {o[2]:.0f}+-{o[3]:.0f}" if o else ' NEW'));new.setdefault((ty,s),[]).append((pr,r[4],oc,r[1],bool(o)))
            print('  sector',s,pr,'%.0fs'%ex2,'|',' | '.join(L),flush=True)
        json.dump({f'{k[0]}{k[1]}':v for k,v in new.items()},open(f'ffi/{tic}_oc.json','w'))
