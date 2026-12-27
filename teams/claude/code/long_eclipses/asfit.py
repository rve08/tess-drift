"""date, lap and length of the dip from ASAS-SN alone (lap within 1% of claude2's lap)"""
import pandas as pd, numpy as np, json, os, time
from multiprocessing import Pool
W='/home/claude/tess-drift/bulk/le/'
d=pd.read_csv('/mnt/user-data/uploads/tess-drift/teams/claude/chat2/long_eclipses.csv',dtype={'gaia_dr4':str,'tic':str}).set_index('gaia_dr4')
def light(g):
    x=pd.read_csv(W+f'as/{g}.csv',comment='#'); x=x[(x.quality.astype(str)=='0')&(x.detected.astype(str)=='1')]
    t=x.bjd.values-2457000; m=pd.to_numeric(x.mag,errors='coerce').values; e=pd.to_numeric(x.mag_err,errors='coerce').values; c=(x.camera.astype(str)+x.band.astype(str)).values
    k=np.isfinite(t+m+e)&(e>0)&(e<.15); t,m,e,c=t[k],m[k],e[k],c[k]; f=np.zeros(len(t)); s=np.ones(len(t))
    for u in np.unique(c):
        i=c==u; md=np.median(m[i]); f[i]=10**(-.4*(m[i]-md)); s[i]=max(1.4826*np.median(abs(f[i]-1)),.005)
        if i.sum()<40: s[i]=9
    k=(s<1)&(f<1+5*s)&(f>.05); return t[k],f[k],np.hypot(s[k],e[k]*.5)
def fit(g):
    t,f,s=light(g); P0=d.lap_d[g]; w=1/s**2; best=(0,)
    if len(t)<200: return dict(g=g)
    dP=.15*max(.012*P0,.15)*P0/np.ptp(t); y=w*(1-f); n=int(np.clip(round(P0/max(.003*P0,.06)),60,340)); i0=np.arange(n)
    for P in np.arange(P0*.99,P0*1.01,dP):
        b=(((t/P)%1)*n).astype(int)%n; a=np.bincount(b,y,n); ww=np.bincount(b,w,n); A=np.r_[0,np.cumsum(np.r_[a,a])]; V=np.r_[0,np.cumsum(np.r_[ww,ww])]; At,Vt=a.sum(),ww.sum()
        for k in (1,2,3,4,6,9,14,20):
            if k/n>.08: break
            sa=A[i0+k]-A[i0]; sv=V[i0+k]-V[i0]; dep=np.where(sv>0,sa/np.maximum(sv,1e-9),0)-(At-sa)/np.maximum(Vt-sv,1e-9); sn=np.where(dep>0,dep*np.sqrt(np.maximum(sv*(Vt-sv),0)/Vt),0); j=int(np.argmax(sn))
            if sn[j]>best[0]: best=(sn[j],P,((j+k/2)/n)*P,k/n*P,dep[j])
    S,P,T0,L,D=best; tm=np.median(t); T0+=np.round((tm-T0)/P)*P; r=(0,)
    for p in P+np.linspace(-1.5,1.5,31)*dP:
        for T in T0+np.linspace(-.6,.6,41)*L:
            x=abs((t-T+p/2)%p-p/2)<L/2
            if x.sum()<3: continue
            v=(w[x]*(1-f[x])).sum()/np.sqrt(w[x].sum())
            if v>r[0]: r=(v,p,T,x)
    v,p,T,x=r; n_=np.round((t[x]-T)/p)
    return dict(g=g,sn=round(float(v),1),P=float(p),T=float(T),L=float(L),depth=float(D),laps=len(np.unique(np.round((t[x&(f<1-.4*D)]-T)/p))),eP=float(.25*L/max(np.ptp(n_),1)))
def main():
    G=[g for g in d.index if os.path.exists(W+f'as/{g}.csv')]; t0=time.time()
    with Pool(2) as p: R=p.map(fit,G,chunksize=1)
    R=pd.DataFrame(R).set_index('g'); R['tic']=[d.tic[g] for g in R.index]
    R['tic2']=[(json.load(open(W+f'as/{g}.json'))['tic'] or [''])[0].replace('TIC ','') for g in R.index]
    for a,b in (('lap2','lap_d'),('date2','eclipse_btjd'),('len2','length_d'),('dep2','depth_pct')): R[a]=d[b].reindex(R.index)
    m=((R.date2-R['T']+R.P/2)%R.P)-R.P/2; R['differ_d']=m; R.to_csv(W+'asfit.csv'); print(round(time.time()-t0),'s'); print(len(R),'same date within half a length + 0.3 d:',int((abs(m)<R.L/2+.3).sum())); print(R[['tic','sn','P','L','depth','laps','lap2','len2','dep2','differ_d']].round(3).to_string(index=False))
if __name__=='__main__': main()
