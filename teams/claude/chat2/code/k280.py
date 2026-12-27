import sys,json;sys.path.insert(0,'/home/claude/rv/et');from tri3 import *;from scipy.optimize import least_squares
T='280321964';S='542114173716096000'
def go(m,x,loss='soft_l1',P0=4500,sets='tvp',n=80):
    idx=['tvp'.index(k) for k in sets];r=least_squares(lambda q:np.concatenate([m.parts(q)[i] for i in idx]),x,x_scale=[P0*.02,.1,P0*.05,.2,.3],bounds=([700,0,-1e5,-50,-50],[14000,.94,1e5,50,50]),loss=loss,f_scale=3,max_nfev=n);return 2*r.cost,r.x
def search(m,sets='tvp',Ps=(2000,3000,4000,5000,6500),keep=1):
    B=[]
    for P in Ps:
        for e in(.15,.5):
            for k in range(5):
                for w in(0,2.1,4.2):
                    for O in(0,1.6):
                        try:c,x=go(m,[P,e,2000+k*P/5,w,O],P0=P,sets=sets,n=40)
                        except Exception:continue
                        _,_,_,qt,qv,qp=m.parts(x)
                        if('t' in sets and qt[3]<0): x=x.copy();x[3]+=np.pi;x[4]+=np.pi;_,_,_,qt,qv,qp=m.parts(x)
                        B.append((c,*x,qv[1]/qt[3] if 't' in sets and 'v' in sets else 0))
    B.sort();return B[:keep]
if __name__=='__main__':
    m=M(T,S,jt=20.,js=.8,jp=.15);rt=None;print('eclipses',len(m.j.tt),'velocities',len(m.j.t),'positions',len(m.pt),m.pt.min().round(),m.pt.max().round())
    B=search(m,keep=8)
    for b in B: print('chi2 %.1f P %.0f e %.2f tp %.0f w %.0f node %.0f ratio %.2f'%(b[0],b[1],b[2],b[3]%b[1],np.degrees(b[4])%360,np.degrees(b[5])%360,b[6]))
    x=np.array(B[0][1:6]);r=m.parts(x);print('chi2 per data set',[(round(float((a**2).sum()),1),len(a)) for a in r[:3]]);print({k:round(float(v),3) for k,v in m.derived(x).items()})
    print('worst positions',[(round(m.pt[i],1),round(r[2][i],1)) for i in np.argsort(-abs(r[2]))[:6]],'position rms mas',np.std(r[2]/m.ps).round(3));np.save('k280_x.npy',x)
