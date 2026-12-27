import pickle,numpy as np,csv,sys
def smeans(pts):
    o=[]
    for s in sorted({p[0] for p in pts}):
        a=np.array([p[1:] for p in pts if p[0]==s]);w=1/(a[:,2]**2+(5/86400)**2);o.append((s,a,w))
    return o
def table(r):
    """per-sector O-C (s) against one shared period, separate p/s offsets"""
    rows=[]
    for ty in 'ps':
        P=r['pri'] if ty=='p' else r['sec']
        off=r['T0']+(r['cs'] if ty=='s' else 0)
        for s,a,w in smeans(P):
            oc=(a[:,1]-off-a[:,0]*r['P'])*86400;m=(w*oc).sum()/w.sum()
            if len(oc)>3:
                k=np.abs(oc-np.median(oc))<4*1.4826*np.median(np.abs(oc-np.median(oc)))+10;a,w,oc=a[k],w[k],oc[k];m=(w*oc).sum()/w.sum()
            e=np.sqrt(1/w.sum())*86400
            if len(oc)>2:e=max(e,oc.std(ddof=1)/np.sqrt(len(oc)))
            rows.append([ty,s,(w*a[:,1]).sum()/w.sum(),(w*a[:,0]).sum()/w.sum(),m,np.hypot(e,0),len(oc)])
    # joint linear refit
    c=np.array([x[3] for x in rows]);y=np.array([x[4] for x in rows]);e=np.hypot([x[5] for x in rows],5);isS=np.array([x[0]=='s' for x in rows])
    M=np.c_[~isS,isS,c/1000.].astype(float);M=M[:,M.any(0)];b,*_=np.linalg.lstsq(M/e[:,None],y/e,rcond=None);y=y-M@b
    for x,v in zip(rows,y):x[4]=v
    return rows
def bic(M,y,e,extra=0):
    b,*_=np.linalg.lstsq(M/e[:,None],y/e,rcond=None);return (((y-M@b)/e)**2).sum()+(M.shape[1]+extra)*np.log(len(y)),b
def best(t,y,e):
    o=np.ones(len(t));x=(t-t.mean())/np.ptp(t);L,_=bic(np.c_[o,x],y,e);Q,_=bic(np.c_[o,x,x*x],y,e)
    S=(np.inf,0,0)
    if len(t)>=8:
        for f in np.linspace(.4,min(12,len(t)/1.5),240):
            B,b=bic(np.c_[o,x,np.sin(2*np.pi*f*x),np.cos(2*np.pi*f*x)],y,e,1)
            if B<S[0]:S=(B,np.ptp(t)/f,np.hypot(b[2],b[3]))
    return L,Q,S
def judge(rows):
    p=[x for x in rows if x[0]=='p'];s={x[1]:x for x in rows if x[0]=='s'}
    if len(p)<7:return None
    t,y,e=(np.array([x[i] for x in p]) for i in(2,4,5));e=np.hypot(e,5);L,Q,S=best(t,y,e);d=L-min(Q,S[0])
    pp=np.ptp(y);med=np.median(e)
    drop=min(( (lambda l,q,s:l-min(q,s[0]))(*best(np.delete(t,i),np.delete(y,i),np.delete(e,i))) for i in range(len(t))),default=0) if d>20 and len(t)>7 else 0
    c=[(x[4],s[x[1]][4]) for x in p if x[1] in s];r=np.corrcoef(np.array(c).T)[0,1] if len(c)>=7 else np.nan
    flag=bool(d>20 and pp>=5*med and drop>10)
    cls='' if not flag else('T' if r>.7 else 'A' if r<-.5 else 'U')
    return dict(n=len(p),span=np.ptp(t)/365.25,pp=pp,err=med,dBIC=d,drop=drop,model='quad' if Q<S[0] else 'sin',Psin=S[1],Asin=S[2],r=r,nps=len(c),flag=flag,cls=cls)
if __name__=='__main__':
    R=pickle.load(open(sys.argv[1],'rb'));w=csv.writer(open(sys.argv[2],'w'));w.writerow('tic type sector time_btjd cycle oc_seconds err_seconds n_eclipses'.split());J={}
    for tic,(st,r) in sorted(R.items()):
        if not r:continue
        rows=table(r)
        for x in rows:w.writerow([tic,x[0],x[1],round(x[2],6),round(x[3],2),round(x[4],2),round(x[5],2),x[6]])
        j=judge(rows)
        if j:J[tic]=dict(j,P=r['P'],dp=r['dp'],ds=r['ds'])
    import collections;print('status',collections.Counter(v[0][:12] for v in R.values()),'| judged',len(J),'flagged',collections.Counter(j['cls'] for j in J.values() if j['flag']))
    for tic,j in sorted(J.items(),key=lambda k:-k[1]['dBIC']):
        if j['flag']:print(f"{tic:>10} {j['cls']} P={j['P']:.4f} depth={j['dp']:.4f}/{j['ds']:.4f} n={j['n']} span={j['span']:.1f}y pp={j['pp']:.0f}s err={j['err']:.0f}s dBIC={j['dBIC']:.0f} drop1={j['drop']:.0f} {j['model']} Psin={j['Psin']:.0f}d A={j['Asin']:.0f}s r={j['r']:.2f}({j['nps']})")
    print('median sector error (s):',round(np.median([j['err'] for j in J.values()]),1));pickle.dump(J,open(sys.argv[2]+'.judge.pkl','wb'))
