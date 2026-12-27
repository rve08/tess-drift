import sys,ctypes as C;sys.path.insert(0,'/home/claude/rv/tri');import numpy as np,json
import lc,tri
L3=C.CDLL('/home/claude/rv/tri/nb3.so')
for n in('setup','events','rvs','positions','flux'): getattr(L3,n).argtypes=getattr(lc.L,n).argtypes
tri.L=L3;lc.L=L3
def yr(b): return 2014.94+b/365.25
def eclipses(p,a,b,step=1):
    lc.setup(p[:14],tmin=-1830,tmax=b+50,h=.4);n=np.arange(int((a-p[4])/p[3]),int((b-p[4])/p[3]),step);t=p[4]+n*p[3];return lc.events([0]*len(t),[1]*len(t),t,[2.5]*len(t),[1]*len(t))
def cross(p,a,b):
    # conjunctions of the third star with star A and B: minimum sky distance, each outer half orbit
    lc.setup(p[:14],tmin=-1830,tmax=b+50,h=.4);out=[];t=np.arange(a,b,.05);x=lc.positions(t)
    for s,nm,R in((0,'A',p[14]),(3,'B',p[15])):
        d=np.hypot(x[:,6]-x[:,s],x[:,7]-x[:,s+1]);k=np.where((d[1:-1]<d[:-2])&(d[1:-1]<=d[2:])&(d[1:-1]<R+p[16]))[0]+1
        for i in k: 
            g=np.arange(t[i]-1.2,t[i]+1.2,.01);out.append((t[i],nm,'in front' if x[i,8]>x[i,s+2] else 'behind',d[i]/(R+p[16])))
    return sorted(out)
if __name__=='__main__':
    A=np.load('lc_0.npy');A=A[np.argsort(A[:,0])];p=A[0][2:]
    e=eclipses(p,-1800,26000,3);b=e[:,1]/(p[14]+p[15]);vis=b<1;ch=np.where(np.diff(vis.astype(int))!=0)[0];print('eclipses switch at',[(round(yr(e[i,0]),1),'on' if vis[i+1] else 'off') for i in ch]);tot=e[:,1]<p[14]-p[15];ch=np.where(np.diff(tot.astype(int))!=0)[0];print('total/annular switch',[(round(yr(e[i,0]),1),'on' if tot[i+1] else 'off') for i in ch])
    print('impact in units RA+RB by year',[(round(yr(x[0])),round(x[1]/(p[14]+p[15]),2)) for x in e[::120]])
    for x in cross(p,-1830,6500): print('BTJD %.2f (%.2f) third star %s star %s, closeness %.2f'%(x[0],yr(x[0]),x[2],x[1],x[3]))
