# Planted signals in the control stars: same relabelling of times in TESS and Gaia, then the full judgement
import sys,time;sys.path.insert(0,'code')
from judge import *
from multiprocessing import Pool
def orb(P,e,Tp,w,K):
    def f(t):
        M=2*np.pi*((np.asarray(t,float)-Tp)/P%1);E=M+e*np.sin(M)
        for _ in range(40):E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
        return K*(np.sqrt(1-e*e)*np.sin(E)*np.cos(w)+(np.cos(E)-e)*np.sin(w))
    return f
def job(a):
    t,kind,K,sd=a;rng=np.random.default_rng([int(t),sd,{'none':0,'wave':1,'drift':2,'late':3}[kind]])
    P,e,w=float(np.exp(rng.uniform(np.log(300),np.log(3000)))),float(rng.uniform(0,.6)),float(rng.uniform(0,2*np.pi));Tp=float(rng.uniform(0,P))
    W=orb(P,e,Tp,w,K);d=TM[(TM.tic==t)&(TM.type=='p')];tm=d.time_btjd.mean();c=K/(np.ptp(d.time_btjd)/2)**2*2*rng.choice([-1,1])
    f={'none':lambda t:np.zeros(len(np.atleast_1d(t))),'wave':W,'drift':lambda t:c*(np.asarray(t)-tm)**2,'late':lambda t:np.where(np.asarray(t)>T_LAUNCH,W(t),W(np.array([T_LAUNCH]))[0])}[kind]
    use='ps' if (TM[(TM.tic==t)].type=='s').sum()>=7 else 'p'
    r,_,_=judge(t,use,f,seeds=(1,));r.update(kind=kind,K=K,P=round(P),e=round(e,2));return r
if __name__=='__main__':
    C=pd.read_csv('data/controls.csv');J=[(int(t),'none',0.,0) for t in C.tic]+[(int(t),k,K,0) for K in(100.,300.) for k in('wave','drift','late') for t in C.tic];t0=time.time()
    with Pool(2) as p:R=list(p.imap_unordered(job,J,chunksize=1))
    R=pd.DataFrame(R);R.to_csv('out/plant.csv',index=False);print(round(time.time()-t0),'s');print(R.groupby(['kind','K']).cls.value_counts().unstack(fill_value=0).to_string())
