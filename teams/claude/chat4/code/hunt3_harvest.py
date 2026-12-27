# second harvest: straight-line change of depth AND width per star; errors from the scatter around the line; order test by shuffling the sectors
import numpy as np,glob,csv,os
H={r['tic']:r for r in csv.DictReader(open('hunt_stars.csv'))}; Ld={r['tic']:r for r in csv.DictReader(open('out3/leads.csv')) if r['tic']}
rng=np.random.default_rng(0); R=[]
def line(t,y,k=1):
    A=np.vander((t-t.mean())/1000,k+1); c,*_=np.linalg.lstsq(A,y,rcond=None); r=y-A@c; return c,r
n=0
for f in glob.glob('out3/times/*.csv'):
    d=np.genfromtxt(f,delimiter=',',skip_header=1); 
    if d.ndim<2: continue
    d=d[np.isfinite(d).all(1)]
    if len(d)<5 or np.ptp(d[:,1])<700: continue
    n+=1; t=d[:,1]; z=[]
    for y in (d[:,3],d[:,4]):
        c,r=line(t,y); s=r.std(ddof=2)/np.sqrt((((t-t.mean())/1000)**2).sum()); z.append((c[0],c[0]/max(s,1e-9)))
    c1,r1=line(t,d[:,2]); c2,r2=line(t,d[:,2],2) if len(d)>=6 else (None,r1); dv=np.abs(np.diff(d[np.argsort(t),2])); 
    fbend=((r1**2).sum()-(r2**2).sum())/((r2**2).sum()/(len(d)-3)) if len(d)>=6 else 0
    S=min(abs(z[0][1]),abs(z[1][1])) if z[0][0]*z[1][0]>0 else 0
    pm=[]
    if S>2.5:
        for _ in range(2000):
            p=rng.permutation(len(t)); q=[]
            for y in (d[p,3],d[p,4]): c,r=line(t,y); s=r.std(ddof=2)/np.sqrt((((t-t.mean())/1000)**2).sum()); q.append((c[0],c[0]/max(s,1e-9)))
            pm.append(min(abs(q[0][1]),abs(q[1][1])) if q[0][0]*q[1][0]>0 else 0)
    R.append((S,os.path.basename(f)[:-4],len(d),z[0][0],z[0][1],z[1][0],z[1][1],np.mean(np.array(pm)>=S) if pm else 1,fbend,np.ptp(d[:,2]),r2.std()))
print('stars with enough data',n)
print('tic n | depth change per 1000 d (sigma) | width change (sigma) | shuffle p'); 
for r in sorted(R,reverse=True)[:16]: h=H[r[1]]; print(r[1],r[2],'| %+.3f (%.1f) | %+.3f (%.1f) | p %.4f'%r[3:8],'P',h['period_d'],'T',h['tmag'],'depth',Ld.get(r[1],{}).get('depth_pair'))
print('\ntiming bends'); 
for r in sorted(R,key=lambda r:-r[8])[:22]: h=H[r[1]]; print(r[1],r[2],'F %.0f range %.0f s, scatter after bend %.0f'%r[8:],'P',h['period_d'],'T',h['tmag'],'depth',Ld.get(r[1],{}).get('depth_pair'))
