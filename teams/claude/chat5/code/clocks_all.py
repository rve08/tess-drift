# Reference clock and average eclipse shape for every star, with claude1's unchanged recipe (pipeline.py + shared.py), from my own download
import sys,os,re,glob,pickle,time,warnings;warnings.filterwarnings('ignore');sys.path[:0]=['code','claude']
from common import *
import pipeline as p,analyze as a
from multiprocessing import Pool
OUT='/root/work/tesslc2/';os.makedirs(OUT,exist_ok=True);p.OUT=OUT
src=open('claude/shared.py').read();i0=src.index('def clock');i1=src.index("if __name__=='__main__'")
R={};ns=dict(np=np,p=p,a=a,R=R);exec(src[i0:i1].replace('/home/claude/tess/lc/',OUT),ns);clock,star=ns['clock'],ns['star']
E={int(r.tic):r for r in EL.itertuples()}
def gather(t):
    fn=f'{OUT}{t}.npz'
    F=sorted(glob.glob(f'lc4/{t}_*.npz'),key=lambda f:int(f.split('_')[-1][:-4]))
    F=[f for f in F if not f.endswith('.tmp.npz')]
    if not F:return False
    T,Y,S=[],[],[]
    for f in F:
        z=np.load(f);
        if len(z['t'])<=2000:continue
        y=z['f'].astype(float);T.append(z['t']);Y.append(y/np.median(y));S.append(np.full(len(y),int(z['meta'][0])))
    if not T:return False
    np.savez(fn,t=np.concatenate(T),f=np.concatenate(Y),s=np.concatenate(S));return True
def job(t):
    try:
        if not gather(t):return t,'no data',None,None
        r=E[t];_,st,q=p.process(dict(tic=t,period_d=r.period_d,t0_btjd=r.t0_btjd));R[t]=(st,q)
        if not q:return t,st,None,None
        _,ck=clock(t);x=star(str(t));os.remove(f'{OUT}{t}.npz');return t,st,{k:(float(v[0]),float(v[1]),{int(s):float(o) for s,o in v[2].items()},{int(s):float(o) for s,o in v[3].items()}) for k,v in ck.items()},(x[1],q['hw'],q['cs'])
    except Exception as e:return t,'ERR '+repr(e)[:100],None,None
if __name__=='__main__':
    T=[int(x) for x in sys.argv[1:]] or [int(x) for x in EL.tic];t0=time.time();O={}
    with Pool(2) as q:
        for i,(t,st,ck,x) in enumerate(q.imap_unordered(job,T,chunksize=2)):
            O[t]=dict(st=st,ck=ck,x=x)
            if i%25==0 or st!='ok':print(i,t,st,round(time.time()-t0),'s',flush=True)
    pickle.dump(O,open('data/clocks.pkl' if not sys.argv[1:] else 'data/clocks_test.pkl','wb'));print('DONE',len(O),round(time.time()-t0),'s')
