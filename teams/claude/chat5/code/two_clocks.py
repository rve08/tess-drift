# Two rhythms in one star: is each a steady clock with a steady shape? per sector joint fit of harmonics of both periods
import sys,glob;sys.path.insert(0,'code')
import numpy as np
from k177 import H,trend,blocks
import k177
def load(t):
    R=[]
    for f in sorted(glob.glob(f'lc4/{t}_*.npz'),key=lambda x:int(x.split('_')[-1][:-4])):
        d=np.load(f);a,y=d['t'],d['f'].astype(float);g=np.isfinite(a)&np.isfinite(y);R.append((int(d['meta'][0]),a[g],y[g]/np.median(y[g]),float(d['meta'][3])))
    return R
def go(t,P1,P2,n1=12,n2=8):
    R=load(t);o=[]
    for s,tt,y,cr in R:
        q,m,t3,yy,A,r,k,sg,C=k177.fit(tt,y,P1,P2,n1,n2);e=np.sqrt(np.diag(C));a=q[m:m+2*n1];b=q[m+2*n1:m+2*n1+2*n2];ca=a[0::2]-1j*a[1::2];cb=b[0::2]-1j*b[1::2];x=np.linspace(0,1,300);o.append((s,t3.mean(),cr,ca,cb,e[m:m+2*n1:2],e[m+2*n1:m+2*n1+2*n2:2],100*np.ptp(H(x*P1+2600,P1,n1,2600)@a),100*np.ptp(H(x*P2+2600,P2,n2,2600)@b)))
    return o
def clock(o,i,h,P):
    T=np.array([x[1] for x in o]);z=np.array([x[3+i][h-1] for x in o]);er=np.array([x[5+i][h-1] for x in o]);e=er/np.abs(z)/2/np.pi/h*P*86400
    # delay with unwrapping: search the period that gives the least scatter
    ph=np.angle(z)/2/np.pi;best=None
    for dP in np.linspace(-3e-4,3e-4,24001)*P:
        f=h*(1/(P+dP)-1/P);w=np.exp(2j*np.pi*(ph+f*(T-2600)));c=np.abs(w.mean())
        if best is None or c>best[0]:best=(c,dP)
    f=h*(1/(P+best[1])-1/P);u=np.exp(2j*np.pi*(ph+f*(T-2600)));r=(np.angle(u/u.mean())/2/np.pi)/h*P*86400;q=np.polyfit(T-2600,r,1);r-=np.polyval(q,T-2600);return P+best[1]-q[0]*P/86400*-1*0,r*1,e,np.abs(z)
if __name__=='__main__':
    t,P1,P2=int(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3])
    for it in range(2):
        o=go(t,P1,P2);a=clock(o,0,2,P1);b=clock(o,1,2,P2);P1,P2=a[0],b[0]
    print('TIC',t,'periods %.7f %.7f'%(P1,P2),len(o),'sectors',[x[0] for x in o]);T=np.array([x[1] for x in o])
    for n,i,P in(('pair 1',0,P1),('pair 2',1,P2)):
        for h in(1,2):
            c=clock(o,i,h,P);print(n,'harmonic',h,'period %.7f'%c[0],'phase-delay (s)',c[1].round().astype(int),'err',c[2].round(1),'scatter %.4f turn'%(c[1].std()/86400/P),'size %',(100*c[3]).round(3))
    print('top to bottom %: pair 1',[round(x[7],2) for x in o],'pair 2',[round(x[8],2) for x in o]);print('BTJD',T.round())
