from laps_num import *
import sys
def describe(u,x,flip,steps):
    arr=u.pred(x,flip,steps,True)[u.index]
    r=u.pred(x,flip,steps)
    q=u.config(x,flip)
    return dict(tic=u.tic,pair=u.a.pair,flip=flip,steps=steps,chi=np.sum((r/u.a.e)**2),rms=np.mean(r*r)**.5,maxt=max(abs(r)),A=499.004784*(q[11]*(q[6]/365.25)**2)**(1/3)*np.sin(q[10])*q[12],minb=arr[:,2].min(),maxb=arr[:,2].max(),Pout=q[6],tp=q[8],eout=q[7],om=q[9],**{'x'+str(i):z for i,z in enumerate(x)})
def extract(r):
    return np.array([float(r['x'+str(i)]) for i in range(12) if 'x'+str(i) in r])
def big():
    a=get(ids[0],'B')
    u=Triple(a)
    out=[]
    for E in (.20,.30,.38,.45,.51854):
        for f in (.30,.5,.65):
            for flip in [0,1]:
                for sign in [1,-1]:
                    x=np.r_[.012,0.,.025,.045,np.pi/2,0 if sign==1 else np.pi,f,0.,0.,4.,E,u.pi[3]]
                    for _ in range(3):
                        r=u.pred(x,flip,64)
                        if not np.all(np.isfinite(r)) or max(abs(r))>2e6:break
                        x[:2]-=u.inv@r/D
                    if not np.all(np.isfinite(r)) or max(abs(r))>2e6:continue
                    c,x=u.fit(x,flip,(0,1,2,3,6,7,8),steps=64,maxeval=85)
                    z=describe(u,x,flip,64)
                    out.append(z)
                    print(E,f,flip,sign,round(c),np.round(x[[2,3,6,7,8]],3),round(z['maxb'],4),flush=True)
    save('laps_big.csv',out)
def small():
    for tic in ids:
        out=[]
        for pair in 'AB':
            if tic==ids[0] and pair=='B':continue
            u=Triple(get(tic,pair))
            for flip in (0,1):
                for node in (0,np.pi):
                    x=u.guess(f=.5,node=node,flip=flip,steps=48,h=.0)
                    c,x=u.fit(x,flip,(0,1,2,3,6,7,8),48,40,penalty=True)
                    z=describe(u,x,flip,48)
                    out.append(z)
                    print(tic,pair,flip,node,round(c,2),np.round(x,4),flush=True)
        save('laps_small_'+tic+'.csv',out)
if __name__=='__main__':globals()[sys.argv[1]]()

