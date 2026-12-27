import sys;sys.path.insert(0,'/home/claude/rv/tri');import future as F,lc,numpy as np,json
ch=np.load('mc_0.npy');print('steps',len(ch));X=ch[len(ch)//3:];h=len(X)//2
for k in range(25):
    a,b=X[:h,k+1],X[h:,k+1];print('%-5s %.4f +- %.4f  halves differ by %.2f sigma'%(lc.N[k],np.median(X[:,k+1]),X[:,k+1].std(),abs(a.mean()-b.mean())/X[:,k+1].std()),end=' ;' if k%2==0 else '\n')
rng=np.random.default_rng(0);S=X[rng.choice(len(X),60,replace=False)][:,1:];D=[]
cosmut=lambda p:np.degrees(np.arccos(np.cos(p[7])*np.cos(p[12])+np.sin(p[7])*np.sin(p[12])*np.cos(p[13])));m=[cosmut(p) for p in X[::20,1:]];print('\nmutual tilt',np.percentile(m,[2.5,16,50,84,97.5]).round(2),'e2',np.percentile(np.hypot(X[:,11],X[:,12]),[16,50,84]).round(3),'e1',np.percentile(np.hypot(X[:,6],X[:,7]),[16,50,84]).round(4))
on=[];off=[];tot=[];ev={}
for p in S:
    e=F.eclipses(p,-1800,11000,3);r=e[:,1]/(p[14]+p[15]);v=np.where(r<1)[0];on.append(F.yr(e[v[0],0]));off.append(F.yr(e[v[-1],0]));tt=np.where(e[:,1]<p[14]-p[15])[0];tot.append((F.yr(e[tt[0],0]),F.yr(e[tt[-1],0])))
    for c in F.cross(p,4000,5400): ev.setdefault((round(c[0]/30),c[1],c[2]),[]).append((c[0],c[3]))
print('on',np.percentile(on,[2.5,16,50,84,97.5]).round(2),'off',np.percentile(off,[2.5,16,50,84,97.5]).round(2),'total',np.median(tot,0).round(2),np.std(tot,0).round(2))
for k,v in sorted(ev.items()): v=np.array(v);print(k,len(v),'of 60','BTJD %.3f +- %.3f closeness %.2f +- %.2f'%(np.median(v[:,0]),v[:,0].std(),np.median(v[:,1]),v[:,1].std()))
