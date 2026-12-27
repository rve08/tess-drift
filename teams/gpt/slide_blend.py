from slide_test import *
def blend(s):
    # dynamic two-source null: angular separation varying with relative PM and parallax
    a,b,ls=data(s)
    r=json.loads((R/(s+'.json')).read_text())
    a=clean(a);t,y,err,th,pl,g,col,flag,cf=a
    sn,cs=np.sin(th),np.cos(th);x=(t-2600)/1000
    d=light(g);W=1/np.hypot(err,.075)
    X=np.c_[sn,cs,sn*x,cs*x,pl]
    q=ls[r['which']]['q']
    joint=json.loads((R/('joint_'+s+'.json')).read_text())
    def fn(q,extra=False):
        U,V,_=shape(t,*q)
        E=np.c_[U*sn,U*cs,V*sn,V*cs]
        A=np.c_[X,E]
        if extra:
            A=np.c_[A,np.nan_to_num(col-np.nanmedian(col)),np.nan_to_num(cf),np.sin(3*th),np.cos(3*th),sn*x**2,cs*x**2]
        def fit(M):
            H=M*W[:,None];z=y*W
            beta=np.linalg.lstsq(H,z,rcond=None)[0];res=z-H@beta
            return res@res,np.std(res/W),beta
        stat=fit(np.c_[A,X*d[:,None]])
        orbit=fit(np.c_[A,E*d[:,None]])
        both=fit(np.c_[A,X*d[:,None],E*d[:,None]])
        return (stat[0]-both[0])/max(1,both[0]/(len(t)-len(both[2]))),stat[0]-orbit[0],stat[1],orbit[1],stat[2][-1]
    obs=fn(q);z=fn(joint['q']);test=fn(q,True)
    # additional brightness-null residual shuffle retaining fixed blend, differential motion and parallax
    U,V,_=shape(t,*q)
    E=np.c_[U*sn,U*cs,V*sn,V*cs]
    A=np.c_[X,E,X*d[:,None]]*W[:,None]
    Q=np.linalg.qr(A)[0]
    B=E*(W*d)[:,None];B-=Q@(Q.T@B);B=np.linalg.qr(B)[0]
    res=y*W-Q@(Q.T@(y*W))
    power=np.sum((res@B)**2)
    rng=np.random.default_rng(int(s)%2**32)
    # signs shared within a day preserve correlated Gaia visits
    day=np.unique(np.floor(t),return_inverse=True)[1]
    sim=rng.choice([-1,1],(1999,day.max()+1))[:,day]*res
    h=np.sum((sim@B)**2,axis=1)
    return dict(tic=r['tic'],source=s,blend_gain=obs[0],advantage=obs[1],blend_rms=obs[2],orbit_rms=obs[3],delta_plx=obs[4],joint_gain=z[0],extra_gain=test[0],wild=int(sum(h>=power)))
if __name__=='__main__':
    rows=[]
    for r in csv.DictReader(open('slide_results.csv')):
        if (R/('joint_'+r['source']+'.json')).exists():
            v=blend(r['source']);rows.append(v)
            print(v['tic'],np.round([v[k] for k in ['blend_gain','advantage','joint_gain','extra_gain','wild']],2))
    with open('slide_blend.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
