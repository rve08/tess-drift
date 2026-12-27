from search import *
def par(t,y,e):
    """curvature (s per (1000 d)^2) with error, gain in chi2, in units of remaining scatter"""
    x=(t-2700)/1000;w=1/e;A=np.vander(x,3);B=A*w[:,None];c=np.linalg.lstsq(B,y*w,rcond=None)[0];r=(y-A@c)*w;c2=r@r;V=np.linalg.inv(B.T@B)*max(1,c2/(len(t)-3))
    B1=B[:,1:];q=(y*w)-B1@np.linalg.lstsq(B1,y*w,rcond=None)[0];return c[0],np.sqrt(V[0,0]),(q@q-c2)/(c2/(len(t)-3)),c
def perm(t,y,e,n,seed):
    rng=np.random.default_rng(seed);z0=par(t,y,e)[2];zz=np.empty(n)
    for i in range(n):p=rng.permutation(len(t));zz[i]=par(t,y[p],e[p])[2]
    return z0,zz
def bend(tic,nperm=5000,Tk=None):
    Tk=Tk or T[tic];m=merge(Tk);S,D=channels(m);j=jitter(S[:,0],S[:,1],S[:,2],3);e=np.hypot(S[:,2],j);z,zz=perm(S[:,0],S[:,1],e,nperm,int(tic)%9973)
    a,ea,_,c=par(S[:,0],S[:,1],e);x=(S[:,0]-2700)/1000;cc=np.polyfit(x,np.polyval(c,x),1);amp=np.ptp(np.polyval(c,x)-np.polyval(cc,x))/2
    r=dict(tic=tic,n=len(S),a=a,ea=ea,p=(1+np.sum(zz>=z))/(1+nperm),z=z,amp=amp,j=j,thr002=np.quantile(zz,.998),thr02=np.quantile(zz,.98),err=np.median(S[:,2]))
    if len(D)>=10:
        jd=jitter(D[:,0],D[:,1],D[:,2],3);zd,zq=perm(D[:,0],D[:,1],np.hypot(D[:,2],jd),nperm,int(tic)%997+1);r['Dp']=(1+np.sum(zq>=zd))/(1+nperm);r['rmsD']=np.std(D[:,1]);
    r['rmsS']=np.std(S[:,1]);b=True;tm_={}
    for k in TEAMS:
        q,_=channels(merge(Tk,(k,)))
        if len(q)<8:continue
        jk=jitter(q[:,0],q[:,1],q[:,2],3);ak,ek,_,_=par(q[:,0],q[:,1],np.hypot(q[:,2],jk));tm_[k]=(round(ak,1),round(ek,1))
        if k=='grok' and abs(a)<3*ek:continue
        b&=abs(ak-a)<max(.5*abs(a),2*ek)
    r['b']=bool(b);r['teams']=tm_;r['c']=None
    if all(q in m and len(m[q][0])>=7 for q in(0,1)):
        v=[]
        for q in(0,1):_,t,y,er=m[q];jq=jitter(t,y,er,3);v.append(par(t,y,np.hypot(er,jq))[:2])
        P_=dict(zip(m[0][0],m[0][2]));Q_=dict(zip(m[1][0],m[1][2]));q=sorted(set(P_)&set(Q_));cor=np.corrcoef([P_[i] for i in q],[Q_[i] for i in q])[0,1] if len(q)>3 else np.nan
        r['ps']=[tuple(np.round(i,1)) for i in v];r['cor']=cor;r['c']=bool(v[0][0]*v[1][0]>0 and abs(v[0][0]-v[1][0])<2.5*np.hypot(v[0][1],v[1][1]) and cor>0 and r.get('rmsD',0)<r['rmsS'])
    lo=min(par(np.delete(S[:,0],i),np.delete(S[:,1],i),np.delete(e,i))[2] for i in range(len(S)));sea=np.r_[0,np.cumsum(np.diff(S[:,0])>200)];sg=[np.sign(par(S[sea!=g,0],S[sea!=g,1],e[sea!=g])[0])==np.sign(a) for g in set(sea) if (sea!=g).sum()>5]
    r['d']=bool(lo>r['thr02'] and all(sg));r['e']=bool(amp>=3);return r
if __name__=='__main__':
    A,B=sample()
    with ProcessPoolExecutor(2) as ex:R=list(ex.map(bend,A+B))
    pickle.dump(R,open('bend.pkl','wb'));M=set(A)
    for g,n in((A,'main'),(B,'less precise')):
        q=[r for r in R if r['tic'] in set(g)];pv=np.array([r['p'] for r in q]);dp=np.array([r['Dp'] for r in q if 'Dp' in r]);print(n,len(q),'S: p<.05 %d, <.01 %d, <.002 %d'%tuple((pv<x).sum() for x in(.05,.01,.002)),'| D of %d: <.05 %d, <.01 %d, <.002 %d'%(len(dp),*((dp<x).sum() for x in(.05,.01,.002))))
    for r in sorted(R,key=lambda r:r['p']):
        if r['p']<.02:print(r['tic'],'n%d bend %.1f+-%.1f s/(1000 d)^2, half swing %.1f s, p %.4f | b %s c %s d %s e %s | teams %s ps %s cor %.2f rmsS %.1f rmsD %.1f Dp %s'%(r['n'],r['a'],r['ea'],r['amp'],r['p'],r['b'],r['c'],r['d'],r['e'],r['teams'],r.get('ps'),r.get('cor',np.nan),r['rmsS'],r.get('rmsD',np.nan),round(r['Dp'],4) if 'Dp' in r else '-'))
    q=[r for r in R if r['ea']<6];print('bends of all precise stars (value, error):',sorted([(round(r['a'],1),round(r['ea'],1),r['tic']) for r in q]));w=np.array([1/(r['ea']**2+4) for r in q]);print('weighted mean bend of %d stars %.2f +- %.2f'%(len(q),np.sum(w*[r['a'] for r in q])/w.sum(),w.sum()**-.5),'median %.2f'%np.median([r['a'] for r in q]))
