# Extra, not in the rule: TIC 373915220's light is mostly the third star's, so Gaia's 8 velocities should follow the third star, opposite to the pair
import sys;sys.path.insert(0,'code')
from tb_pos import *
import tb_post,pandas as pd
t=373915220;r=pickle.load(open(f'out/pos_{t}_{t}.pkl','rb'));b=r['best'][0];p=b[2];S=setup(t,PR[t],'both',TBP);x=tb_post.derive(p[None],np.array([b[3]]),S.i0)
d=pd.read_csv('/mnt/user-data/uploads/tess-drift/teams/claude/rvs_all.csv');d=d[(d.tic==t)&d.valid.astype(str).str.lower().eq('true')].sort_values('t_btjd_tdb');T,v,e=d.t_btjd_tdb.values,d.rv_kms.values,d.rv_err_kms.values
P,ec,Tp,w,i=outer(p);M=2*np.pi*((T-Tp)/P%1);E=M+ec*np.sin(M)
for _ in range(50):E-=(E-ec*np.sin(E)-M)/(1-ec*np.cos(E))
nu=2*np.arctan2(np.sqrt(1+ec)*np.sin(E/2),np.sqrt(1-ec)*np.cos(E/2));f=np.cos(w+nu)+ec*np.cos(w);K3=x['K_pair_kms'][0]*(p[0]+p[1])/p[2];print('predicted speed of the third star: K %.1f km/s; pair K %.1f'%(K3,x['K_pair_kms'][0]))
for a,b_,c,q in zip(T,v,e,K3*f):print('  BTJD %.0f  v %.1f +- %.1f  predicted shape %.1f'%(a,b_,c,q))
best=None
for jit in np.linspace(0,15,61):
    W=1/np.hypot(e,jit);A=np.c_[np.ones_like(T),K3*f]*W[:,None];q=np.linalg.lstsq(A,v*W,rcond=None)[0];ch=((v*W-A@q)**2).sum();L=-.5*ch+np.log(W).sum();A0=np.ones_like(T)*W;q0=(A0*v*W).sum()/(A0**2).sum();L0=-.5*((v*W-A0*q0)**2).sum()+np.log(W).sum()
    if best is None or L>best[0]:best=(L,jit,q,np.sqrt(np.diag(np.linalg.inv(A.T@A))),ch,((v*W-A0*q0)**2).sum())
print('scale of the predicted third-star motion %.2f +- %.2f, extra scatter %.1f km/s, chi2 %.1f, without %.1f'%(best[2][1],best[3][1],best[1],best[4],best[5]))
