import sys,csv,json,os,numpy as np;sys.path.insert(0,'/home/claude/rv/et')
U='/mnt/user-data/uploads/tess-drift/teams/claude/';tic,sid=sys.argv[1:3];jt,js,jp,P0,e0,tp0,w3,n=[float(x) for x in sys.argv[3:11]]
o=[dict(t=float(r['time_btjd']),oc=float(r['oc_seconds']),err=float(r['err_seconds'])/86400,type=2 if r['type']=='s' else 1,sector=int(r['sector']),E=0) for f in('times.csv','times_extended.csv') for r in csv.DictReader(open(U+f)) if r['tic']==tic];json.dump(o,open(f'{tic}.json','w'))
with open(f'/home/claude/rv/pub/ep/{tic}.csv','w') as f:
    f.write('obs_time_rv,radial_velocity,radial_velocity_error,rv_validity_flag\n')
    for r in csv.DictReader(open(U+'rvs_all.csv')):
        if r['tic']==tic: f.write(f"{float(r['t_btjd_tdb'])+1802.5},{r['rv_kms']},{r['rv_err_kms']},{r['valid']}\n")
from tri3 import *;from scipy.optimize import minimize
from scipy.optimize import least_squares
m=M(tic,sid,jt=jt,js=js,jp=jp);best=None
class B: pass
def go(x,loss='soft_l1'):
    r=least_squares(lambda q:np.concatenate(m.parts(q)[:3]),x,x_scale=[P0*.02,.1,P0*.05,.2,.3],bounds=([P0*.8,0,-1e5,-50,-50],[P0*1.25,.94,1e5,50,50]),loss=loss,f_scale=3,max_nfev=80);b=B();b.x=r.x;b.fun=2*r.cost;return b
for wo in(0,.4,-.4):
    for O in range(0,180,45):
        r=go([P0,e0,tp0,np.radians(w3)+wo,np.radians(O)]);_,_,_,qt,qv,qp=m.parts(r.x)
        if qt[3]>0 and qv[1]>0 and(best is None or r.fun<best.fun): best=r
rt,rv,rp,*_=m.parts(best.x);print(tic,'chi2 times %.1f/%d velocities %.1f/%d positions %.1f/%d'%((rt**2).sum(),len(rt),(rv**2).sum(),len(rv),(np.clip(rp,-6,6)**2).sum(),len(rp)),'worst position',np.sort(abs(rp))[-3:].round(1));print({k:round(float(v),3) for k,v in m.derived(best.x).items()})
k=abs(rp)<5
if (~k).any():
    for a in('pt','psi','pf','pw','ps','s','c'): setattr(m,a,getattr(m,a)[k])
    m.B=m.B[k]
best=go(best.x,'linear');rt,rv,rp,*_=m.parts(best.x);print('final chi2 times %.1f/%d velocities %.1f/%d positions %.1f/%d'%((rt**2).sum(),len(rt),(rv**2).sum(),len(rv),(rp**2).sum(),len(rp)))
H=[]
for s in range(2):
    ch,a=mcmc(m,best.x,int(n),s,st=(P0*.004,.02,P0*.005,.05,.02));H.append(ch);print('chain',s,'accept %.2f'%a,np.median(ch[:,0]).round(1),flush=True)
H=np.concatenate(H)[::20];D=[m.derived(h[:5]) for h in H]
for kk in D[0]:
    v=np.percentile([d[kk] for d in D],[2.5,16,50,84,97.5]);print('%-11s %9.3f  68%% %.3f .. %.3f   95%% %.3f .. %.3f'%(kk,v[2],v[1],v[3],v[0],v[4]))
json.dump({kk:np.percentile([d[kk] for d in D],[2.5,16,50,84,97.5]).tolist() for kk in D[0]},open(f'tri3_{tic}.json','w'))
