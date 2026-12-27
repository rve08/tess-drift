"""box-shaped dips once per Gaia lap in ASAS-SN. Rule: teams/claude/RULE_dark_disc_sweep.md"""
import pandas as pd, numpy as np, os, sys, time, warnings
from multiprocessing import Pool
warnings.filterwarnings('ignore'); W=os.path.dirname(os.path.abspath(__file__))+'/'; REF=936.875
q=pd.read_csv(W+'sample.csv').drop_duplicates('source_id').set_index('source_id')
def light(g):
    x=pd.read_csv(W+f'as/{g}.csv'); t=x.bjd.values-2457000; m=x.mag.values; e=x.mag_err.values; c=(x.camera.astype(str)+x.band.astype(str)).values
    k=np.isfinite(t+m+e)&(e>0)&(e<.15); t,m,c=t[k],m[k],c[k]; T=[];F=[];S=[]
    for u in np.unique(c):
        i=c==u
        if i.sum()<40: continue
        f=10**(-.4*(m[i]-np.median(m[i]))); d=np.floor(t[i]).astype(int); o=np.argsort(d,kind='stable'); f=f[o]; d=d[o]; tt=t[i][o]; ix=np.r_[0,np.flatnonzero(np.diff(d))+1,len(d)]
        ff=np.array([np.median(f[a:b]) for a,b in zip(ix[:-1],ix[1:])]); td=np.array([tt[a:b].mean() for a,b in zip(ix[:-1],ix[1:])]); s=max(1.4826*np.median(abs(ff-np.median(ff))),.006)
        T.append(td);F.append(ff);S.append(np.full(len(ff),s))
    if not T: return (np.array([]),)*3
    t,f,s=map(np.concatenate,(T,F,S)); k=(f<1+5*s)&(f>.05); return t[k],f[k],s[k]
def nu_t(r,nu):
    e=r.eccentricity; E=2*np.arctan2(np.sqrt(1-e)*np.sin(nu/2),np.sqrt(1+e)*np.cos(nu/2)); return REF+r.t_periastron+(E-e*np.sin(E))/(2*np.pi)*r.period
def limit(r,which):
    T=r.teff if np.isfinite(r.teff) else np.clip(8600-2700*(r.bp_rp if np.isfinite(r.bp_rp) else 1),3300,12000); MG=r.phot_g_mean_mag+5+5*np.log10(max(r.parallax,.05)/1000)-.5; L=10**(-.4*(MG-4.74)); R=np.sqrt(L)*(5772/T)**2
    M=np.clip(L**.28,.7,8)*1.6 if R<15 else 2.4; a=(M*(r.period/365.25)**2)**(1/3)*215.03; e=r.eccentricity; nu=np.radians((90 if which==0 else 270)-r.arg_periastron); v=2*np.pi*a/(r.period*np.sqrt(1-e*e))*(1+e*np.cos(nu)); return R,4*R/v
def box(t,f,s,P0,half):
    w=1/s**2; y=w*(1-f); span=np.ptp(t); dP=.15*max(.004*P0,1.)*P0/span; n=300; i0=np.arange(n); best=(0,)
    for P in (np.arange(-half,half+dP,dP)+P0):
        b=(((t/P)%1)*n).astype(int)%n; a=np.bincount(b,y,n); ww=np.bincount(b,w,n); A=np.r_[0,np.cumsum(np.r_[a,a])]; V=np.r_[0,np.cumsum(np.r_[ww,ww])]; At,Vt=a.sum(),ww.sum()
        for k in (1,2,3,4,6,8,11,15,20,27,36):
            sa=A[i0+k]-A[i0]; sv=V[i0+k]-V[i0]; dep=np.where(sv>0,sa/np.maximum(sv,1e-9),0)-(At-sa)/np.maximum(Vt-sv,1e-9); sn=np.where(dep>0,dep*np.sqrt(np.maximum(sv*(Vt-sv),0)/Vt),0); j=int(np.argmax(sn))
            if sn[j]>best[0]: best=(sn[j],P,((j+k/2)/n)*P,k/n*P,dep[j])
    return best
def judge(t,f,P,T,L,D):
    E=np.round((t-T)/P); x=t-T-E*P; c=abs(x)<max(.3*L,.8); lap=[]; 
    for k in np.unique(E[c]):
        i=c&(E==k)
        if i.sum()>=2: lap.append(np.median(f[i])<1-.4*D)
    return len(lap),int(sum(lap))
def one(g,add=None):
    r=q.loc[g]
    try: t,f,s=light(g)
    except Exception as e: return dict(g=g,note=repr(e)[:60])
    if len(t)<150: return dict(g=g,note='few')
    if add is not None:
        T0,L0,D0=add; f=f*np.where(abs((t-T0+r.period/2)%r.period-r.period/2)<L0/2,1-D0,1)
    b=box(t,f,s,r.period,min(4*r.period_error,.02*r.period)); 
    if len(b)<5: return dict(g=g,note='none')
    sn,P,T,L,D=b; T=T+np.round((np.median(t)-T)/P)*P; cov,hit=judge(t,f,P,T,L,D); m=[]
    for nu in (90,270):
        c=nu_t(r,np.radians(nu-r.arg_periastron)); c0=T+np.round((c-T)/P)*P; m.append((c0-c)/r.period)
    j=int(np.argmin(np.abs(m))); R,lim=limit(r,j); find=sn>12 and D>=.04 and hit>=3 and hit>=.8*cov
    return dict(g=g,sn=round(float(sn),1),P=P,T=T,L=L,frac=L/P,depth=D,cov=cov,laps=hit,miss=m[j],find=bool(find),ok=bool(abs(m[j])<.04+.25*L/P),R=R,lim=lim,ratio=L/lim)
def main():
    G=[g for g in q.index if os.path.exists(W+f'as/{g}.csv')]; done=pd.read_csv(W+'found.csv') if os.path.exists(W+'found.csv') else pd.DataFrame(dict(g=np.array([],dtype='int64'))); G=[g for g in G if g not in set(done.g)]; t0=time.time()
    with Pool(2) as p: R=p.map(one,G,chunksize=8)
    R=pd.concat([done,pd.DataFrame(R)],ignore_index=True); R.to_csv(W+'found.csv',index=False); print(len(G),'new',round(time.time()-t0),'s; total',len(R)); show(R)
def show(R):
    F=R[R.find==True].copy(); F=F.merge(q[['phot_g_mean_mag','cls','part','sr','eccentricity','inclination','bp_rp','period']].reset_index().rename(columns={'source_id':'g'}),on='g'); F['known']=F.g.astype(str).isin(set(pd.read_csv(''+W+'../../chat2/long_eclipses.csv'+'',dtype=str).gaia_dr4))
    print('finds',len(F),'on a line-up date',int(F.ok.sum()),'off',int((~F.ok.astype(bool)).sum())); print('chance to be on the date by luck: %.2f'%np.mean(2*2*(.04+.25*F.frac)))
    print(F[F.ok==True].sort_values('ratio',ascending=False)[['g','part','cls','phot_g_mean_mag','bp_rp','P','T','L','frac','depth','cov','laps','sn','miss','R','ratio','inclination','eccentricity','known']].round(3).head(60).to_string(index=False))
if __name__=='__main__': main()
