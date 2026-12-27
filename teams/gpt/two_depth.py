from two_clock import *
def process(a,row,raw=False,width=1.):
    s=int(row['s'])
    tic=ids[a]
    with np.load(root/f'clean_{tic}_{s}_{int(raw)}.npz') as data:
        t=data['t']; y=data['y']-1; c=float(data['c'])
    P=Ps[a]
    phi=(t-T0[a]-row['pdelay']/D)/P
    dp=abs(phi-np.round(phi))
    ds=abs((phi-[.5,.503][a]+.5)%1-.5)
    w=[.021,.030][a]*width
    p=dp<w
    q=ds<w
    out=(dp>2.2*w)&(ds>2.2*w)
    wing=~(p|q|out)
    X,r,ok=base(t,y+1,P,c)
    # same binary projection for every response including the injections
    F=np.array(F0[a]+[13.31])
    n=len(F)
    A=waves(t-2600,F)
    main=np.array([0,2,n-1] if a==0 else [0,3,5,6,7,8,n-1])
    B=A[:,np.r_[main,main+n]]
    u=t-t.mean()
    Z=np.c_[A,u[:,None]*A,B*p[:,None],B*q[:,None],B*wing[:,None]]
    R=Z-X@fit(X,Z)
    Famp=[.003,.00065][a]
    plant=Famp*np.cos(2*np.pi*F[-1]*(t-2600-row['pdelay']/D))
    Y=np.c_[y,y+plant,y+plant*(1-.65*p-.65*q)]
    b=fit(R,Y)
    h=len(main)
    z=b[:n]+1j*b[n:2*n]
    bp=b[4*n:4*n+h]+1j*b[4*n+h:4*n+2*h]
    bs=b[4*n+2*h:4*n+3*h]+1j*b[4*n+3*h:4*n+4*h]
    no=fit(R[:,:4*n],Y)
    inj=no[n-1,1]+1j*no[2*n-1,1]
    result=dict(tic=tic,s=s,cad=c*D,plant=np.angle(inj)/(2*np.pi),recover=abs(inj)/Famp,lp=(1+y[p].mean())/(1+y[out].mean()),ls=(1+y[q].mean())/(1+y[out].mean()))
    for flag,beta in zip('ps',[bp,bs]):
        for i,k in enumerate(main[:-1]):
            ratio=1+beta[i,0]/z[k,0]
            result[flag+'r'+str(k)]=ratio.real
            result[flag+'i'+str(k)]=ratio.imag
            result['out'+str(k)]=np.angle(z[k,0])/(2*np.pi)
        for group,ii in [('all',range(h-1)),('hf',range(int(a),h-1))]:
            ref=z[main[list(ii)],0]
            dz=beta[list(ii),0]
            result[flag+group]=1+(np.vdot(ref,dz)/np.vdot(ref,ref)).real
        for j in (1,2):
            result[flag+'inj'+str(j)]=(1+beta[-1,j]/z[-1,j]).real
    return result
def analyze(a,raw=False,width=1.):
    z=get(a,raw)
    tag=ids[a]+('_raw' if raw else '')+('_wide' if width!=1 else '')
    out=[]
    for row in z:out.append(process(a,row,raw,width))
    save('two_strength_'+tag+'.csv',out)
    arr=np.genfromtxt('two_strength_'+tag+'.csv',names=True,delimiter=',')
    for k in arr.dtype.names:
        if k.startswith(('pr','pi','sr','si','lp','ls','recover','phf','shf','pall','sall')):
            x=arr[k]
            print(k,np.round([x.mean(),x.std(ddof=1)/np.sqrt(len(x)),np.median(x)],4))
    brief(solve(a,z,0,ph=arr['plant'],freq=13.31)[0])
    brief(solve(a,z,0,ph=arr['out0'])[0])
    brief(solve(a,z,0)[0])
if __name__=='__main__':
    for a in range(2):
        print(ids[a],flush=True);analyze(a,'raw' in sys.argv,1.35 if 'wide' in sys.argv else 1.)
