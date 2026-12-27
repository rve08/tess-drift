import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
df=pd.read_csv('teams/deepseek2/tess_oc_with_pred.csv')
t=df.time_btjd.to_numpy(); y=df.oc_seconds.to_numpy(); sig=df.err_seconds.to_numpy(); typ=df.type.to_numpy()
z=df.pred_own_epoch_astrometry.to_numpy()
X=np.c_[np.ones(len(t)),t-t.mean(),z]; W=1/sig
q,*_=np.linalg.lstsq(X*W[:,None],y*W,rcond=None)
grid=np.linspace(t.min(),t.max(),600) if False else np.linspace(t.min(),t.max(),600)
# model in phase: use z evaluated at grid from saved? recompute simple with formula via oc_fit
import sys; sys.path.insert(0,'teams/deepseek2')
import oc_fit as of
o=of.ORBITS['own_epoch_astrometry']
zg=of.simple_kepler_model(grid,o['P'],o['e'],o['tp'],o['omega'],o['i'],o['a0'],o['plx'])
yg=q[0]+q[1]*(grid-t.mean())+q[2]*zg
plt.figure(figsize=(7,4.2))
for ty,c,lab in [('p','tab:blue','primary'),('s','tab:orange','secondary')]:
    m=typ==ty
    plt.errorbar(t[m],y[m],yerr=sig[m],fmt='o',color=c,ms=4,capsize=2,label=lab)
plt.plot(grid,yg,'k-',lw=1,label='light-time model (scale %.2f)'%q[2])
plt.axhline(0,color='grey',lw=.5)
plt.xlabel('BTJD'); plt.ylabel('O-C (s)'); plt.legend(fontsize=8)
plt.title('TIC 158631654: TESS eclipse O-C vs Gaia astrometric orbit')
plt.tight_layout(); plt.savefig('teams/deepseek2/heavy_dark_oc.png',dpi=150)
print('saved')
