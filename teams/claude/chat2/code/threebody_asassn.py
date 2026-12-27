import sys,csv,json;sys.path.insert(0,'/home/claude/rv/tri');import lc,numpy as np
S=json.load(open('/mnt/user-data/outputs/chat2/data/SPOILER_three_body_solutions.json'))['solutions']
R=[r for r in csv.DictReader(l for l in open('/home/claude/rv/et/asas_35430474.csv') if l[0]!='#') if r['detected']=='1' and r['mag'] and (int(r['quality'])&0x617)==0]
t=np.array([float(r['bjd']) for r in R])-2457000;m=np.array([float(r['mag']) for r in R]);cam=np.array([r['band']+r['camera'] for r in R]);o=np.argsort(t);t,m,cam=t[o],m[o],cam[o];print('visits',len(t),{c:(cam==c).sum() for c in set(cam)},t.min().round(),t.max().round())
p=np.array(S[0][2:]);tmax=4500.;g=.5
import tri
lc.setup(p[:14],tmin=-1830.,tmax=tmax,h=.4)
q=lc.lq(p,0.);T=lc.flux(t,q)
def ev(t0,sg):return lc.events([0],[1],[t0],[1.2],[sg])[0][0]
P1=p[3];n0=np.arange(-420,170);mids={sg:np.array([ev(p[4]+f*P1+n*P1,sg) if -1800<p[4]+f*P1+n*P1<tmax-30 else np.nan for n in n0]) for sg,f in((1,0.),(-1,.4705))}
ref={sg:mids[sg][np.nanargmin(abs(mids[sg]-1735))] for sg in mids}
def models(tt,shift=0.):
    # T: frozen model; C: 2019 eclipse at the same distance from mid eclipse
    a=np.ones(len(tt));c=np.ones(len(tt))
    for sg in mids:
        M=mids[sg];k=np.nanargmin(abs(tt[:,None]-shift-M[None,:]),1);d=tt-shift-M[k];w=abs(d)<.35
        if w.any(): c[w]=np.minimum(c[w],lc.flux(ref[sg]+d[w],q))
        if shift and w.any(): a[w]=np.minimum(a[w],lc.flux(tt[w]-shift,q))
    return (T if not shift else a),c
def run(shift=0.,show=False):
    a,c=models(t,shift);ina=(a<.9999)|(c<.9999);realE=(models0[0]<.9999)|(models0[1]<.9999) if shift else ina
    use=np.ones(len(t),bool)
    if shift: use&=~realE
    y=np.full(len(t),np.nan);sg=np.full(len(t),np.nan)
    for cm in set(cam):
        i=np.where((cam==cm)&use)[0];oo=i[~ina[i]]
        for k in i:
            n=oo[abs(t[oo]-t[k])<15];n=n[n!=k]
            if len(n)>4: y[k]=m[k]-np.median(m[n])
        r=y[oo];s=1.48*np.nanmedian(abs(r-np.nanmedian(r)));bad=oo[~(abs(y[oo])<5*s)];y[bad]=np.nan;sg[i]=np.nanstd(y[oo])
    f=10**(-.4*y);f[ina&((f<.85)|(f>1.08))]=np.nan;ok=np.isfinite(f)&ina;res={}
    for lab,sel in(('before TESS',t<1325),('after',t>=1325)):
        k=ok&sel;d=f[k]-1;s=sg[k]/1.0857;A=g*(a[k]-1);Cc=g*(c[k]-1);x=dict(n=int(k.sum()),T=float(((d-A)**2/s**2).sum()),C=float(((d-Cc)**2/s**2).sum()),N=float((d**2/s**2).sum()),scaleT=float((d*A/s**2).sum()/(A*A/s**2).sum()),errT=float(1/np.sqrt((A*A/s**2).sum())),noise=float(np.median(s)))
        res[lab]=x
        if show:
            print(lab,x)
            for lo,hi in((-1100,0),(0,365),(365,730),(730,1095),(1095,1325),(1325,2000),(2000,3000),(3000,4500)):
                kk=ok&sel&(t>=lo)&(t<hi)&(c<.985)
                if kk.sum()>1:
                    w=1/sg[kk]**2;print('   years %.1f-%.1f visits %d: seen %.2f%% +- %.2f | tilting %.2f%% constant %.2f%%'%(2014.94+lo/365.25,2014.94+hi/365.25,kk.sum(),100*np.average(1-f[kk],weights=w),100/np.sqrt((1/(sg[kk]/1.0857)**2).sum()),100*np.average(g*(1-a[kk]),weights=w),100*np.average(g*(1-c[kk]),weights=w)))
    return res
models0=models(t);r=run(show=True);rng=np.random.default_rng(4);Z=[]
while len(Z)<200:
    s=rng.uniform(.8,P1-.8)
    if min(abs(s-.4705*P1),abs(s-.5295*P1))<.8: continue
    x=run(s)['before TESS'];Z.append((x['N']-x['T'],x['C']-x['T'],x['scaleT']/x['errT']))
Z=np.array(Z);x=r['before TESS'];print('control: N-T >= real in',(Z[:,0]>=x['N']-x['T']).sum(),'of 200; C-T >= real in',(Z[:,1]>=x['C']-x['T']).sum(),'; scale/err scatter',Z[:,2].std().round(2))
