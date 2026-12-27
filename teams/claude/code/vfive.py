
import sys; sys.path.insert(0,'/home/claude/tess-drift/bulk')
import quadcheck,etv,numpy as np,time
W='/home/claude/tess-drift/bulk/'
PP={125787704:(6.5593,7.6917),412074304:(7.3424,6.7208),59453672:(7.5126,8.3576),370440624:(2.235057,8.70498),414026507:(4.229981,6.455288)}
def bins(z,step=10/1440):
    t,f,s=etv.prep(z); T,F,S=[],[],[]
    for q in np.unique(s):
        m=s==q; k=np.floor(t[m]/step).astype(int); u,i,c=np.unique(k,return_inverse=True,return_counts=True); o=np.argsort(i,kind='stable'); st=np.r_[0,np.cumsum(c)[:-1]]; y=f[m][o]; T.append(np.bincount(i,t[m])/c); F.append(np.array([np.median(y[a:a+n]) for a,n in zip(st,c)])); S.append(np.full(len(u),q))
    t,f,s=map(np.concatenate,(T,F,S)); 
    if np.median(t)>2.4e6: t=t-2457000.
    return t,f,s
def flat(t,f,s,mask):
    from scipy.ndimage import median_filter
    g=np.full(len(f),np.nan)
    for q in np.unique(s):
        i=np.flatnonzero(s==q)
        for seg in np.split(i,np.flatnonzero(np.diff(t[i])>.6)+1):
            if len(seg)<40: continue
            y=f[seg].copy(); k=~mask[seg]
            if k.sum()<20: continue
            y=np.interp(t[seg],t[seg][k],y[k]); g[seg]=f[seg]/median_filter(y,145,mode='nearest')
    return g
def bls(t,y,P,w=.2):
    best=(0,0,0)
    for p in P:
        nb=int(p/(w/4)); j=((t/p)%1*nb).astype(int); a=np.bincount(j,y,nb); n=np.bincount(j,minlength=nb); a=np.convolve(np.r_[a,a[:3]],np.ones(4),'valid'); n=np.convolve(np.r_[n,n[:3]],np.ones(4),'valid'); g=n>=6
        if not g.any(): continue
        z=np.where(g,a/np.sqrt(np.maximum(n,1)),0); k=int(np.argmax(z))
        if z[k]>best[0]: best=(z[k],p,(k+2)/nb*p)
    return best
def ephem(t,g,s,P0):
    """period and date from the light itself: strongest dips near the listed period, then a straight line through single eclipse centres"""
    k=np.isfinite(g); T=np.ptp(t[k]); P=P0*(1+np.arange(-.0012,.0012,.05/T/P0*1.0)); sc,p,t0=bls(t[k],np.clip(1-g[k],-.02,.5),P)
    return p,t0,sc

def width0(t,g,p,t0):
    x=(t-t0)/p; x=(x-np.round(x))*p; k=np.isfinite(g)&(np.abs(x)<.6); c=np.arange(-.5,.501,.02); pr=np.array([np.median(g[k&(np.abs(x-a)<.015)]) if (k&(np.abs(x-a)<.015)).sum()>2 else np.nan for a in c]); d=1-pr; h=np.nanmax(d)/2; w=c[d>h]; return (w.max()-w.min())/2+.01,(w.max()+w.min())/2,np.nanmax(d)
def single(t,f,s,p,t0,hw,other):
    """each eclipse: straight line (or parabola) through the light around it, other pair's eclipses cut out; depth of the middle, centre by mirror"""
    R=[]; n0,n1=int(np.floor((t.min()-t0)/p)),int(np.ceil((t.max()-t0)/p))
    for n in range(n0,n1+1):
        c=t0+n*p; k=np.abs(t-c)<3.2*hw
        if k.sum()<12: continue
        x=t[k]-c; y=f[k]; ok=~other[k]; o=ok&(np.abs(x)>1.45*hw)
        if (o&(x<0)).sum()<4 or (o&(x>0)).sum()<4: continue
        a=np.polyfit(x[o],y[o],1); r=y/np.polyval(a,x); sg=1.48*np.median(np.abs(r[o]-np.median(r[o]))); m=ok&(np.abs(x)<.22*hw); i=ok&(np.abs(x)<1.3*hw)
        if m.sum()<2 or i.sum()<6: continue
        z=1-r; z0=np.where(i,z,0); area=np.trapezoid(z[i],x[i]); R.append((n,c,1-np.median(r[m]),sg/np.sqrt(m.sum())*1.25,area,np.sum(z[i]*x[i])/max(np.sum(z[i]),1e-9),s[k][0]))
    return np.array(R,float).reshape(-1,7)
def inecl(t,p,t0,hw): x=(t-t0)/p; return np.abs((x-np.round(x))*p)<1.3*hw
SEAS=lambda y:np.digitize(y,[2020,2022,2024,2025.7])
if __name__=='__main__':
    for tic in PP:
        z=quadcheck.get(tic,40); t,f,s=bins(z); g=flat(t,f,s,np.zeros(len(t),bool)); g=flat(t,f,s,~np.isfinite(g)|(g<.985)); E=[]
        for P0 in PP[tic]:
            p,t0,sc=ephem(t,g,s,P0); hw,off,d=width0(t,g,p,t0); t0+=off; E.append([p,t0,hw])
        # second eclipses: look for them half a round away (free place)
        S2=[]
        for (p,t0,hw) in E:
            oth=np.zeros(len(t),bool)
            for (p2,t2,h2) in E:
                if p2!=p: oth|=inecl(t,p2,t2,h2)
            x=((t-t0)/p)%1; k=np.isfinite(g)&~oth; ph=np.arange(.25,.75,.004); v=[np.median(1-g[k&(np.abs(x-a)*p<.6*hw)]) if (k&(np.abs(x-a)*p<.6*hw)).sum()>5 else 0 for a in ph]; j=int(np.argmax(v)); S2.append((ph[j],v[j]))
        for _ in range(2):                          # dates and lengths again, now with the other pair cut out
            for q in range(2):
                p,t0,hw=E[q]; oth=inecl(t,E[1-q][0],E[1-q][1],E[1-q][2])
                if S2[1-q][1]>.004: oth|=inecl(t,E[1-q][0],E[1-q][1]+S2[1-q][0]*E[1-q][0],E[1-q][2])
                R=single(t,f,s,p,t0,hw,oth); k=(R[:,2]>5*R[:,3])&(np.abs(R[:,5])<.5*hw)
                if k.sum()>=4: c=np.polyfit(R[k,0],R[k,1]+R[k,5],1); r=R[k,1]+R[k,5]-np.polyval(c,R[k,0]); kk=np.abs(r)<4*1.48*np.median(np.abs(r))+.003; c=np.polyfit(R[k,0][kk],(R[k,1]+R[k,5])[kk],1); E[q][0],E[q][1]=c[0],c[1]
        print('\nTIC',tic,' '.join(z['prov'])); tab={}
        for q in range(2):
            p,t0,hw=E[q]; oth=inecl(t,E[1-q][0],E[1-q][1],E[1-q][2])
            if S2[1-q][1]>.004: oth|=inecl(t,E[1-q][0],E[1-q][1]+S2[1-q][0]*E[1-q][0],E[1-q][2])
            for w,(dt,nm) in enumerate(((0,'main'),(S2[q][0]*p,'second'))):
                if w and S2[q][1]<.004: print('  pair %s: no second eclipse seen (at most %.4f)'%('AB'[q],S2[q][1])); continue
                R=single(t,f,s,p,t0+dt,hw,oth); o=[]
                for sec in np.unique(R[:,6]):
                    m=R[:,6]==sec; d=np.median(R[m,2]); e=max(np.median(R[m,3])/np.sqrt(m.sum()),1.25*np.std(R[m,2])/np.sqrt(m.sum()) if m.sum()>2 else 0,.0004); W_=np.median(R[m,4])/max(d,1e-4) if d>6*e else np.nan; o.append((sec,R[m,1].mean(),d,e,W_,m.sum())); tab.setdefault((q,w),{})[int(sec)]=(d,e)
                print('  pair %s %s: P %.5f, half width %.3f d%s'%('AB'[q],nm,p,hw,'' if not w else ', at phase %.3f'%S2[q][0])); print('     '+'  '.join('S%d %.1f: %.2f+-%.2f%%%s (n%d)'%(a,2000+(b+2457000-2451545)/365.25,100*d,100*e,'' if np.isnan(w2) else ', length %.3f'%w2,n) for a,b,d,e,w2,n in o))
        A,B=tab.get((0,0),{}),tab.get((1,0),{}); print('  ratio B/A:','  '.join('S%d %.3f+-%.3f'%(q,B[q][0]/A[q][0],abs(B[q][0]/A[q][0])*np.hypot(A[q][1]/A[q][0],B[q][1]/B[q][0]) if B[q][0] else 0) for q in sorted(A) if q in B and A[q][0]>.002))
