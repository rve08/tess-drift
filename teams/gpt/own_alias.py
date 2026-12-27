"""Follow-up only. Test orbital window aliases at original 120 s timestamps."""
from own_run import *
from scipy.optimize import minimize_scalar
def fit(tic,h0,f0):
    t0,P,sec,w1,w2=params(tic)
    data=[]
    with np.load('cache/clean/'+tic+'.npz') as raw:
        for a in raw.files:
            t,y,_=raw[a]
            if measure(tic,raw[a]) is None:continue
            u=(t-t0)/P%1
            keep=(np.minimum(u,1-u)>max(.055,3*w1))&(abs((u-sec+.5)%1-.5)>max(.055,3*w2))
            # Remove sector-specific orbital phase curve. 256 narrow phase cells.
            g=(256*u[keep]).astype(int)
            y=(y[keep]-1)*1e6
            count=np.bincount(g)
            y-=np.bincount(g,y)[g]/count[g]
            data.append((t[keep]-t0,y,g,count))
    data.sort(key=lambda d:d[0][0])
    def regress(f,idx=None):
        mat=0;rhs=0
        for t,y,g,count in data if idx is None else idx:
            phase=(2*np.pi*t[:,None])*np.atleast_1d(f)
            A=np.column_stack([np.cos(phase),np.sin(phase)])
            for j in range(A.shape[1]):A[:,j]-=np.bincount(g,A[:,j])[g]/count[g]
            mat+=A.T@A
            rhs+=A.T@y
        b=np.linalg.solve(mat,rhs)
        a,c=np.split(b,2)
        return a+1j*c,b@rhs,np.linalg.cond(mat)
    p=minimize_scalar(lambda f:-regress(f)[1],bounds=(f0-.00013,f0+.00013),method='bounded',options={'xatol':1e-9})
    f=p.x
    print(tic,'dominant check',f,'harmonic',f*P,'expected',h0/P,'phase slip',round((f-h0/P)*(data[-1][0][-1]-data[0][0][0]),2))
    print('split phase, amp')
    for s in [data[:len(data)//2],data[len(data)//2:]]:
        z=regress(f,s)[0];print(np.angle(z,deg=True),abs(z))
    for delta in [0,f-h0/P]:
        ff=(h0+np.array([-2,0,2]))/P+delta
        z,_,cond=regress(ff)
        print('frequencies',ff,'single',np.round([abs(regress(x)[0][0]) for x in ff],1),'joint',np.round(abs(z),1),'cond',round(cond,1))
    # Fit the exact and shifted triplets simultaneously.
    z,_,cond=regress(np.r_[(h0+np.array([-2,0,2]))/P,ff])
    print('combined',np.round(abs(z),1),'cond',round(cond,1))
for tic,h,f in [('220430912',6.5,3.202741),('141622065',7.5,2.567369),('299091036',7.5,7.71557)]:fit(tic,h,f)
