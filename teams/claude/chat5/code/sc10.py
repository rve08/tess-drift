# star (b): the outer orbit once more, now with Gaia's velocities of the narrow line in the fit
import sys;sys.path.insert(0,'code');sys.argv=['x','202490797']
src=open('code/sc7.py').read().split("b=K[0][1];S=[]")[0];exec(src)
import pandas as pd
best=np.load('out/sc7_202490797.npz')['best'];Q0=np.load('out/sc7_202490797.npz')['Q']
d=pd.read_csv('data/sc_1616781928241415936_EPOCH_PARAMETERS_RVS_DOUBLE.csv');tv=d.obs_time_rv.values-1802.5+d.obs_time_bary_corr.values/86400e9;vb,eb=d.radial_velocity_secondary.values,d.radial_velocity_secondary_error.values
import pickle;o=pickle.load(open('out/sc2_202490797_pdc.pkl','rb'));P1,T1=o['P'],o['T0']
def vel(q):
    P,e,Tp,w,i,a12=np.exp(q[0]),q[1],q[2]*np.exp(q[0]),q[3],q[4],q[6];zf=lambda x:(lambda XY:(np.sin(w)*XY[0]+np.cos(w)*XY[1])*np.sin(i))(ap.kep(x,P,e,Tp));return -a12*(zf(tv+.01)-zf(tv-.01))/.02*1.495978707e8/86400,zf
def rv(q,jit=2.5,scale=1.,info=False):
    V_,zf=vel(q);g=zf(t);X=np.c_[np.ones(len(t)),t-2600];c=np.linalg.lstsq(X,(ye+q[6]*g*C_)/86400,rcond=None)[0];late=c[0]+c[1]*(tv-2600)-q[6]*zf(tv)*C_/86400;x=2*np.pi*(((tv-T1-late)/P1)%1);W=1/np.hypot(eb,jit);X=np.c_[np.ones(len(tv)),np.sin(x),np.cos(x)]*W[:,None];y=(vb-scale*V_)*W;z=np.linalg.lstsq(X,y,rcond=None)[0];r=y-X@z
    return (r,z) if info else r
print('before: velocities misfit with outer motion x1: %.0f, x0: %.0f, x0.5: %.0f (27 visits)'%tuple((rv(best,scale=s)**2).sum() for s in(1,0,.5)))
f=lambda q:np.concatenate([full(q),rv(q)]);S=[]
rng=np.random.default_rng(3)
for x0 in [best]+[Q0[j] for j in rng.integers(0,len(Q0),12)]:
    r=least_squares(f,x0,bounds=([np.log(RP[0]*.8),0,-50,-20,0,0,.05,.05,.5,-20],[np.log(RP[1]),.95,50,20,np.pi,2.64,20,20,9,20]),x_scale=[.02,.05,.03,.2,.2,.05,.2,.3,.05,.5],max_nfev=80);S.append((2*r.cost,r))
S.sort(key=lambda x:x[0]);c,r=S[0];phys=lambda q:(lambda P,a,Mt:dict(P_yr=P,e=q[...,1],w=np.degrees(q[...,3])%360,i=np.degrees(q[...,4]),third_light=q[...,5]*q[...,6]/a,third=Mt*q[...,6]/a,pair=Mt*q[...,7]/a,ratio=q[...,7]/q[...,6],plx=q[...,8]))(np.exp(q[...,0])/365.25,q[...,6]+q[...,7],(q[...,6]+q[...,7])**3/(np.exp(q[...,0])/365.25)**2)
R=full(r.x,True);print('with velocities: total %.1f, eclipses %.1f pulses %.1f positions %.1f velocities %.1f'%(c,*[(x**2).sum() for x in R],(rv(r.x)**2).sum()),{k:round(float(v),3) for k,v in phys(r.x).items()},'gamma,K',rv(r.x,info=True)[1].round(1))
V_,_=vel(r.x);print('outer speed range now',V_.min().round(1),V_.max().round(1))
rr,z=rv(best,info=True);V0,_=vel(best);x=np.argsort(tv);obs=vb-(vb-V0-(rr*np.hypot(eb,2.5)))+0;
res=rr*np.hypot(eb,2.5)+V0
for k in x:print('%.0f outer speed seen %+.1f, timing+positions %+.1f, refit %+.1f'%(tv[k],res[k],V0[k],V_[k]))
