from wob import *
import pickle,sys,csv as _c
from concurrent.futures import ProcessPoolExecutor
T,clock=pickle.load(open('prep.pkl','rb'))
def sample():
    A=[];B=[]
    for tic,v in T.items():
        if tic in flag:continue
        n=[int((v[k]['typ']==0).sum()) for k in('claude','gpt')]
        if min(n)<12:continue
        e=np.mean([np.median(v[k]['e'][v[k]['typ']==0]) for k in('claude','gpt')])
        if e<10:A.append(tic)
        elif e<20:B.append(tic)
    return A,B
def agree(v1,c1,v0,half=.5,sig=2.):
    d=v1-v0;return bool(np.hypot(*d)<half*np.hypot(*v0) or d@np.linalg.pinv(c1)@d<sig**2*1.55)      # 2 sigma in two dimensions ~ chi2 6.2
def tests(tic,Tk,z,f,S,D,thr02,add=None):
    """checks b,c,d,e"""
    j=jitter(S[:,0],S[:,1],S[:,2]);v0,c0=vec(S[:,0],S[:,1],np.hypot(S[:,2],j),f);A0=np.hypot(*v0);o={};amp={}
    ok=True
    for k in TEAMS:
        m=merge(Tk,(k,),add);Sk,_=channels(m)
        if len(Sk)<8:continue
        jk=jitter(Sk[:,0],Sk[:,1],Sk[:,2]);vk,ck=vec(Sk[:,0],Sk[:,1],np.hypot(Sk[:,2],jk),f);amp[k]=float(np.hypot(*vk));sens=np.sqrt(np.trace(ck)/2)
        if k=='grok' and A0<3*sens:continue
        ok&=agree(vk,ck,v0)
    o['b']=bool(ok);o['amp']=amp
    m=merge(Tk,TEAMS,add);o['c']=None
    if 1 in m and len(m[1][0])>=7 and 0 in m and len(m[0][0])>=7:
        w=[]
        for q in(0,1):
            _,t,y,e=m[q];jq=jitter(t,y,e);w.append(vec(t,y,np.hypot(e,jq),f))
        d=w[0][0]-w[1][0];x=d@np.linalg.pinv(w[0][1]+w[1][1])@d;o['c']=bool(x<9.2 and w[0][0]@w[1][0]>0 and np.hypot(*d)/2<A0);o['ps']=[float(np.hypot(*w[0][0])),float(np.hypot(*w[1][0])),float(x)]
    worst=9e9;bad=0
    for i in range(len(S)):
        k=np.arange(len(S))!=i;z1,f1,_,_,_=Tab(S[k,0]).run(S[k,1],S[k,2]);
        if z1<thr02:bad+=1
        worst=min(worst,z1)
    o['d']=bad==0;o['zmin']=worst
    z3,f3,_,_,_=Tab(S[:,0]).run(S[:,1],S[:,2],np_=3);o['zpar']=z3;o['fpar']=f3;o['e']=bool(z3>thr02 and abs(f3-f)<1/np.ptp(S[:,0]));o['K']=float(A0);o['Kerr']=float(np.sqrt(np.trace(c0)/2));o['jit']=j
    return o
def one(tic,nperm=5000):
    m=merge(T[tic]);S,D=channels(m);tb=Tab(S[:,0]);z,f,zp,al,j=tb.run(S[:,1],S[:,2],nperm,seed=int(tic)%100003+1);p=(1+np.sum(zp>=z))/(1+nperm)
    r=dict(tic=tic,n=len(S),P=1/f,z=z,p=p,thr002=float(np.quantile(zp,.998)),thr02=float(np.quantile(zp,.98)),jit=j,med_err=float(np.median(S[:,2])),rms=float(np.std(S[:,1])),nsec=len(m[1][0]) if 1 in m else 0)
    if len(D)>=10:
        zd,fd,zq,_,_=Tab(D[:,0]).run(D[:,1],D[:,2],nperm,seed=int(tic)%99991+7);r.update(Dn=len(D),Dp=(1+np.sum(zq>=zd))/(1+nperm),DP=1/fd)
    if p<.01:r.update(tests(tic,T[tic],z,f,S,D,r['thr02']))
    return r
if __name__=='__main__':
    A,B=sample();print('main sample',len(A),'less precise sample',len(B),flush=True)
    with ProcessPoolExecutor(2) as ex:R=list(ex.map(one,A+B,chunksize=2))
    for r in R:r['main']=r['tic'] in set(A)
    pickle.dump(R,open('search.pkl','wb'))
    for main in(True,False):
        Q=[r for r in R if r['main']==main];pv=np.array([r['p'] for r in Q]);dp=np.array([r['Dp'] for r in Q if 'Dp' in r])
        print('main' if main else 'less precise',len(Q),'stars; p<.05: %d, <.01: %d, <.002: %d'%((pv<.05).sum(),(pv<.01).sum(),(pv<.002).sum()),'| D channel',len(dp),'stars; <.05: %d, <.01: %d, <.002: %d'%((dp<.05).sum(),(dp<.01).sum(),(dp<.002).sum()))
    for r in sorted(R,key=lambda r:r['p']):
        if r['p']<.01:print(r['tic'],'main' if r['main'] else 'less','n%d P %.0f d K %.1f+-%.1f s p %.4f | b %s c %s d %s e %s | teams %s ps %s | jit %.1f err %.1f Dp %s'%(r['n'],r['P'],r['K'],r['Kerr'],r['p'],r['b'],r['c'],r['d'],r['e'],{k:round(v,1) for k,v in r['amp'].items()},np.round(r.get('ps',[]),1).tolist(),r['jit'],r['med_err'],round(r['Dp'],4) if 'Dp' in r else '-'))
