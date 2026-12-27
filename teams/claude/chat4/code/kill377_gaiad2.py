import numpy as np,zipfile,csv,io; from phot import *
# whole folded curve per season (drift per orbit removed only by a constant per 2.52-day cycle)
c=(-.3456,262.6); n=120; F={}
for nm,L in (('2019-20',[('tp',17),('tp',18),('tp',24)]),('2022',[('tp',57),('tp',58)]),('2024',[('tp',77),('tp',78),('ffi',84),('ffi',85)])):
    A=[]
    for kind,s in L:
        t,y,ex,*_=light(kind,s,2.0); k=np.round((t-T0)/P); x=t-T0-k*P-(c[0]*k+c[1])/86400; ph=x/P
        for q in np.unique(k):
            m=(k==q)&(np.abs(ph)<=.5)
            if m.sum()<.8*P/ex: continue
            z=y[m]/np.median(y[m]); b=np.clip(((ph[m]+.5)*n).astype(int),0,n-1); A.append([np.median(z[b==i]) if (b==i).any() else np.nan for i in range(n)])
    A=np.array(A); F[nm]=np.nanmedian(A,0); print(nm,'cycles',len(A),'curve (%, every 6th bin):',np.round(100*(F[nm][::6]-1),2),'lowest %.2f'%(100*(F[nm].min()-1)))
xc=(np.arange(n)+.5)/n-.5; o=np.abs(xc)>.04; H=np.column_stack([np.ones(o.sum())]+[f(2*np.pi*h*xc[o]) for h in (1,2,3) for f in (np.cos,np.sin)]); 
base={k:np.linalg.lstsq(H,v[o],rcond=None)[0] for k,v in F.items()}; ev=lambda b,p:np.column_stack([np.ones(len(p))]+[f(2*np.pi*h*p) for h in (1,2,3) for f in (np.cos,np.sin)])@b
for k,b in base.items(): print(k,'light just outside the eclipse %.2f%%, true eclipse at the middle %.2f%%'%(100*(ev(b,np.array([.045]))[0]-1),100*(1-F[k][n//2-1:n//2+1].mean()/ev(b,np.array([0.]))[0])))
z=zipfile.ZipFile('gp.bin'); nme=[a for a in z.namelist() if '786256000' in a][0]; R=list(csv.DictReader(io.StringIO(z.read(nme).decode())))
for band,tc,fc in (('G','g_obs_time','g_flux'),('BP','bp_obs_time','bp_flux'),('RP','rp_obs_time','rp_flux')):
    d=np.array([(float(r[tc]),float(r[fc])) for r in R if r[tc] and r[fc]]); t=d[:,0]+455197.5-457000; y=d[:,1]; q=np.round((t-T0)/P); x=t-T0-q*P-(c[0]*q+c[1])/86400; g=shape(x,.6835/24/np.log(2)**(1/2.8),2.8,1e-4); out=np.abs(x)>.09
    # baseline: own harmonics of Gaia (6 terms, 80 points) and TESS's curve with free size
    for lab in ('TESS curve, free size','own curve'):
        B=np.column_stack([np.ones(len(t)),ev(base['2019-20'],x/P)-1]) if lab[0]=='T' else np.column_stack([np.ones(len(t))]+[f(2*np.pi*h*x/P) for h in (1,2) for f in (np.cos,np.sin)]); A=np.column_stack([B,-g*(t<936)*(B@np.r_[np.median(y),np.zeros(B.shape[1]-1)]),-g*(t>=936)*np.median(y)]); w=np.ones(len(t))
        for _ in range(4): co,*_=np.linalg.lstsq(A*w[:,None],y*w,rcond=None); r=y-A@co; s=1.4826*np.median(np.abs(r[out])); w=(np.abs(r)<4*s)|~out; w=w*1.
        C=np.linalg.inv((A*w[:,None]).T@(A*w[:,None]))*s*s; print(band,lab,'scatter %.2f%%'%(100*s/co[0]),'depth before 2017.5: %.2f +- %.2f, 2018-19: %.2f +- %.2f'%(100*co[-2]/1*(1 if True else 0),100*C[-2,-2]**.5,100*co[-1],100*C[-1,-1]**.5),'n used',int(w.sum()))
