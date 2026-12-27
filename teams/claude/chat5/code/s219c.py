import os,sys,pickle,time,json
os.chdir('/root/work');sys.path.insert(0,'code')
from s219n import *
import s219g
from multiprocessing import Pool
xb=np.array(list(json.load(open('/mnt/user-data/outputs/chat5/solve_219469945_predictions.json'))['models'][0]['parameters'].values()))
g=s219g.G_();dof=len(tB1)+len(tB2)+len(tA)-14;TT=max(1.,float((res(xb)**2).sum())/dof);PS=(g.p.n-8)/g.misfit(xb)[0]
def lpe(x):
    if (x<=lo).any() or (x>=hi).any():return -np.inf
    return -.5*(res(x)**2).sum()/TT
def lpj(x):
    a=lpe(x)
    return a if not np.isfinite(a) else a-.5*PS*g.misfit(x)[0]
def ens(f,x0,N,p,tag,seed):
    rng=np.random.default_rng(seed);J=least_squares(res,x0,x_scale=xs,max_nfev=1,diff_step=1e-6).jac;C=np.linalg.pinv(J.T@J+np.diag(1/(2*xs)**2));L=np.linalg.cholesky(C+1e-16*np.eye(15));W=64;X=np.array([np.clip(x0+.4*L@rng.normal(size=15),lo+1e-6,hi-1e-6) for _ in range(W)]);l=np.array(p.map(f,X));S=[];n=0;t0=time.time();E=[]
    for k in range(N):
        for h in(0,1):
            i=np.arange(h,W,2);o=X[1-h::2];Y=o[rng.integers(0,len(o),len(i))]
            if rng.random()<.6:z=(rng.random(len(i))+1)**2/2;Y=Y+z[:,None]*(X[i]-Y);q=14*np.log(z)
            else:a,b=o[rng.integers(0,len(o),len(i))],o[rng.integers(0,len(o),len(i))];Y=X[i]+(.6 if rng.random()<.8 else 1.)*(a-b)+1e-5*xs*rng.normal(size=X[i].shape);q=0.
            ly=np.array(p.map(f,Y,chunksize=8));ok=np.log(rng.random(len(i)))<q+ly-l[i];X[i[ok]]=Y[ok];l[i[ok]]=ly[ok];n+=ok.sum()
        if k>=N//3 and k%6==0:S.append(X.copy());E.append(l.copy())
        if k%1000==999:print(tag,k+1,round(time.time()-t0),'s accept %.2f'%(n/(k+1)/W),'lap (at one moment) %.2f %.2f %.2f'%tuple(np.exp(np.percentile(X[:,8],[16,50,84]))),flush=True);np.savez(f'out/s219c_{tag}.npz',S=np.array(S),E=np.array(E),TT=TT,PS=PS)
    np.savez(f'out/s219c_{tag}.npz',S=np.array(S),E=np.array(E),TT=TT,PS=PS)
