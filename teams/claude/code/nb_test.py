# TIC 358018610: do ASAS-SN and Gaia see the eclipses at the times TESS predicts? Nothing is fitted here except the mean brightness.
import csv,json,numpy as np
d=json.load(open('data/nb358018610.json'));P,T,sec=d['P'],d['T0'],d['sec'];print('clock from TESS alone: P=%.6f T0=%.4f secondary at %.4f'%(P,T,sec))
def rows(f):
    L=[l for l in open(f) if not l.startswith('#')];return list(csv.DictReader(L))
A=rows('asassn/nb.csv');print('ASAS-SN columns',list(A[0])[:20]);G=rows('asassn/nb_gaia.csv');print('Gaia columns',list(G[0])[:24])
json.dump([list(A[0]),list(G[0])],open('/tmp/cols.json','w'));print(A[0]);print(G[0])
print('-----')
def ph(t,c):return ((((t-T)/P-c)+.5)%1-.5)*P*24      # hours from the middle of an eclipse
g=[(float(r['bjd_tdb_g'])-2457000,float(r['g_mag']),float(r['g_mag_err']),int(r['q_g'] or 0)) for r in G if r['g_mag']];g=np.array(g);m=np.median(g[:,1]);print('Gaia visits',len(g),'from BTJD %.0f to %.0f, typical G %.3f, scatter outside eclipse %.4f mag'%(g[0,0],g[-1,0],m,np.std(g[(np.abs(ph(g[:,0],0))>3)&(np.abs(ph(g[:,0],sec))>3),1])))
for nm,c in(('primary',0),('secondary',sec)):
    x=ph(g[:,0],c);k=np.where(np.abs(x)<3)[0]
    for i in k[np.argsort(x[k])]:print('   %s eclipse: %.2f h from the predicted middle, %.3f mag fainter (+-%.3f), BTJD %.2f'%(nm,x[i],g[i,1]-m,g[i,2],g[i,0]))
print('faintest five Gaia visits:',[(round(float(ph(g[i,0],0)),2),round(float(ph(g[i,0],sec)),2),round(float(g[i,1]-m),3)) for i in np.argsort(-g[:,1])[:5]])
a=[(float(r['bjd'])-2457000,float(r['flux']),float(r['flux_err']),r['band'],r['camera'],r['quality']) for r in A if r['flux'] and r['flux_err'] and float(r['flux_err'])>0];t=np.array([x[0] for x in a]);f=np.array([x[1] for x in a]);e=np.array([x[2] for x in a]);cam=np.array([x[3]+x[4] for x in a]);z=np.full(len(f),np.nan)
for c in set(cam):
    k=cam==c
    if k.sum()>50:z[k]=f[k]/np.median(f[k])
ok=np.isfinite(z)&(np.abs(z-1)<1.5);t,z,e=t[ok],z[ok],e[ok];s=1.48*np.median(np.abs(z-1));print('ASAS-SN points',len(t),'BTJD %.0f to %.0f'%(t.min(),t.max()),'scatter %.3f'%s)
rng=np.random.default_rng(0)
for nm,c in(('primary',0),('secondary',sec)):
    x=ph(t,c);i=np.abs(x)<1.0;o=np.abs(x)>4;dep=np.median(z[o])-np.median(z[i]);R=[]
    for _ in range(3000):
        x=ph(t,rng.uniform(.03,.45)+(0 if rng.random()<.5 else .5));j=np.abs(x)<1.0
        if j.sum()>5:R.append(np.median(z[o])-np.median(z[j]))
    print('ASAS-SN %s: light lost %.3f from %d points; at random phases %.3f +- %.3f, chance %.4f'%(nm,dep,i.sum(),np.mean(R),np.std(R),np.mean(np.array(R)>=dep)))
