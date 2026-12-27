import m170 as d,numpy as np,pickle,time
from concurrent.futures import ProcessPoolExecutor
from tri import *
w=[w for w in d.W if w[3]==2][0];base=dict(d.X0,mA=1.106,mB=.533,mC=.5,RA=1.118,RB=.545,lB=.0304,lC=.0106,u=.318,i1=89.18,P2=675.9,ec=-.3756,es=.053,d14=0.,d15=0.,d41=-.042,d54=-.033,d75=.416,d81=.338,d82=1.056,g=7.4,rj=11.);base['T1']=d.T1
E15=[x for x in d.W if x[0]==15 and x[3]==1]
def ev(x):
    p,q=d.pars(np.array([x[n] for n in d.NM]));l0=1+p['lB']+p['lC'];p['l4']=0;s,t,y,k=w;h=d.S[15][3];m=(light(t-h/3,p)+light(t,p)+light(t+h/3,p))/3;X=(t-t.mean())/np.ptp(t);M=np.column_stack([m,m*X]);c=np.linalg.lstsq(M,y,rcond=None)[0];return np.sum(np.minimum(((y-M@c)/.004)**2,900))
def grid(a):
    sg,sw,rev=a;d.SGN=sg;o=[]
    for RC in(.35,.42,.48,.55,.65,.8):
        for Tc in np.arange(1710.9,1713.,.05):
            for i2 in np.arange(89.4,90.61,.1):
                x=dict(base,Tc=Tc,i2=i2 if not rev else i2,RC=RC,ec=-.3756*sw,es=.053*sw,i1=89.18 if not rev else 90.82);o.append((ev(x),RC,Tc,i2))
    o.sort();return a,o[:6]
def job(a):
    sg,x=a;d.SGN=sg
    if x['i1']>90: d.HI['i1']=100;d.LO['i1']=90
    f=d.fit(x,max_nfev=60);return sg,f.cost,f.x,f.jac
if __name__=='__main__':
    t=time.time();A=[(s,w_,0) for s in(1,-1) for w_ in(1,-1)];st=[]
    with ProcessPoolExecutor(2) as ex:
        for a,o in ex.map(grid,A): print(a,[(round(q[0]),)+tuple(np.round(q[1:],2)) for q in o[:4]],round(time.time()-t),flush=True);st+=[(q[0],a,q) for q in o[:2]]
        st.sort(key=lambda s:s[0]);J=[(a[0],dict(base,Tc=q[2],i2=q[3],RC=q[1],ec=-.3756*a[1],es=.053*a[1])) for _,a,q in st[:6]];R=[]
        for r in ex.map(job,J): R.append(r);print(r[0],round(r[1],1),' '.join(f'{n}={v:.4g}' for n,v in zip(d.NM,r[2])),round(time.time()-t),flush=True);pickle.dump(R,open('m170.pkl','wb'))
    print('END')
