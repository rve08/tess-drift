import csv,numpy as np
exec(open('../gd/g377.py').read().split("# TESS folded")[0].replace("'../hunt/","'/home/claude/work/hunt/"))
R=[r for r in csv.DictReader(l for l in open('as377.csv') if not l.startswith('#')) if r['detected'].lower() in('true','1') and r['quality'] in('G','g','good','0','')] or [r for r in csv.DictReader(l for l in open('as377.csv') if not l.startswith('#')) if r['detected'].lower() in('true','1')]
t=np.array([float(r['bjd']) for r in R]);t=t-2457000 if t[0]>2e6 else t;y=np.array([float(r['flux']) for r in R]);cam=np.array([r['camera']+r['band'] for r in R]);z=np.empty(len(y))
for cc in set(cam):
    k=cam==cc;oo=np.argsort(t[k]);v=y[k][oo];tt=t[k][oo];m=np.array([np.median(v[abs(tt-a)<40]) for a in tt]);q=np.empty(len(v));q[oo]=v/m;z[k]=q
x=ph(t);g=abs(z-1)<.12;print(len(t),t.min(),t.max(),'scatter',1.48*np.median(abs(z[g]-1)))
import sys;b=np.linspace(-.0505,.0505,60);tem=lambda x:np.clip(1-abs(x*24/1.22)**2.04,0,None)**1.93
rng=np.random.default_rng(0)
for lab,a,cE in(('V 2014-2018',-1000,1450),('2018-2020',1450,2100),('2020-2022',2100,2800),('2022-2026',2800,5000),('all before 2019.0',-1000,1484),('all after 2021.0',2215,5000)):
    k=g&(t>a)&(t<cE)&(abs(x)<.35);
    if k.sum()<50:print(lab,k.sum());continue
    X=np.c_[np.ones(k.sum()),x[k],x[k]**2,-tem(x[k])];f=lambda i:np.linalg.lstsq(X[i],z[k][i],rcond=None)[0][3]
    d=f(np.arange(k.sum()));B=[f(rng.integers(0,k.sum(),k.sum())) for _ in range(500)];print(lab,'n',k.sum(),'in eclipse',(abs(x[k])<.04).sum(),'mean date %.1f'%(2019+(np.median(t[k])-1484)/365.25),'depth %.4f +- %.4f'%(d,np.std(B)))
