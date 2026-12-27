import sys,json,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt;sys.path.insert(0,'claude');import ltte as L
from scipy.optimize import least_squares,brentq
yr=lambda t:2019+(np.asarray(t)-1484.5)/365.25;fig,ax=plt.subplots(1,2,figsize=(14,5.4))
PR=json.load(open('data/predictions.json'))
for a,(tic,P0) in zip(ax,((32000625,747.),(396486931,582.))):
    t,y,e,s=L.load(tic,'ps','claude/times_extended.csv');n0=len(t);N=json.load(open(f'ffi/{tic}_new.json'));t=np.r_[t,[q[2] for q in N]];y=np.r_[y,[q[3] for q in N]];e=np.r_[e,[q[4] for q in N]];s=np.r_[s,[q[0]=='s' for q in N]];new=np.arange(len(t))>=n0
    def fit(P,j,lo=.9,hi=1.1):
        w=1/np.sqrt(e**2+25+np.where(s,j[1],j[0])**2);b=None
        for e0 in(.1,.4,.7):
            for ph in np.arange(0,1,.2):
                r=least_squares(lambda p:L.sol(t,y,w,s,*p)[0],[P,e0,t[0]+ph*P],bounds=([P*lo,0,-1e5],[P*hi,.9,1e5]),x_scale=[P*.01,.05,P*.05])
                if b is None or r.cost<b.cost:b=r
        return b,w
    b,w=fit(P0,(0,0));print(tic,'n',len(t),'new',new.sum(),'chi2 raw %.0f dof %d'%(2*b.cost,len(t)-8))
    # extra scatter so that chi2 ~ dof, primary and secondary separately
    j=[0,0]
    for _ in range(6):
        b,w=fit(b.x[0],j);r=L.sol(t,y,w,s,*b.x)[0]/w
        for k,m in((0,~s),(1,s)):j[k]=np.sqrt(max(0,np.mean(r[m]**2)*len(t)/(len(t)-8)-np.mean(e[m]**2+25)))
    rr,K,B=L.sol(t,y,w,s,*b.x);C=np.sqrt(np.diag(np.linalg.inv(b.jac.T@b.jac)));f=(K*.00200399)**3/(b.x[0]/365.25)**2
    rng=np.random.default_rng(3);m=y-rr/w;Q=[]
    for _ in range(200):
        yy=m+rng.normal(size=len(t))/w;q=least_squares(lambda p:L.sol(t,yy,w,s,*p)[0],b.x,bounds=([P0*.9,0,-1e5],[P0*1.1,.9,1e5]),x_scale=[P0*.01,.05,P0*.05]).x;Q.append((*q,L.sol(t,yy,w,s,*q)[1]))
    Q=np.array(Q).std(0)
    print('  P=%.1f+-%.1f d e=%.2f+-%.2f K=%.0f+-%.0f lt-s extra scatter %.0f/%.0f s f(m)=%.4f'%(b.x[0],Q[0],b.x[1],Q[1],K,Q[3],*j,f),'min m3 for M_AB 1.0/1.5/2.0:',[round(brentq(lambda z:z**3/(M+z)**2-f,.001,20),2) for M in(1,1.5,2)])
    # best rival anywhere
    R=[]
    for P in np.geomspace(60,6000,140):
        g=min((least_squares(lambda p:L.sol(t,y,w,s,*p)[0],[P,e0,t[0]+ph*P],bounds=([P*.97,0,-1e6],[P*1.03,.9,1e6]),x_scale=[P*.01,.05,P*.05],max_nfev=25) for e0 in(.3,.8) for ph in(0,.33,.66)),key=lambda r:r.cost);R.append((2*g.cost,g.x[0]))
    bc=2*b.cost;print('  best chi2 %.0f; best rivals (>15%% away):'%bc,[(round(c),round(p)) for c,p in sorted(R) if abs(p/b.x[0]-1)>.15][:3])
    g=np.linspace(t.min()-50,t.max()+50,2000);q=L.base(g,*b.x);a.plot(yr(g),q[0]*B[-2]+q[1]*B[-1],c='#64748b',lw=1.2,label=f'orbit, {b.x[0]:.0f} days');lin=np.where(s,B[2],B[0])+B[1]*(t-t.mean())/1000
    for k,c,mk,l in((~new&~s,'#2563eb','o','data used to predict'),(new&~s,'#dc2626','D','new data, measured afterwards')):a.errorbar(yr(t[k]),(y-lin)[k],e[k],fmt=mk,ms=6,c=c,capsize=2,label=l)
    a.set_title(f'TIC {tic}');a.set_ylabel('Eclipse late (+) / early (−), seconds');a.grid(alpha=.2);a.legend(frameon=False,loc='upper center',bbox_to_anchor=(.5,-.09),ncol=3)
fig.tight_layout();fig.savefig('/mnt/user-data/outputs/predictions_confirmed.png',dpi=80)
