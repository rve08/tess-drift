# Test 3: Gaia velocities of TIC 141685465 against the pair's orbit plus s times the predicted speed of the pair's centre
import sys;sys.path.insert(0,'code')
import numpy as np,pandas as pd,tb_post,ap,pickle
from tb_mc import CK
t=141685465;d=pd.read_csv('/mnt/user-data/uploads/tess-drift/teams/claude/rvs_all.csv');d=d[(d.tic==t)&d.valid.astype(str).str.lower().eq('true')].sort_values('t_btjd_tdb');T,v,e=d.t_btjd_tdb.values,d.rv_kms.values,d.rv_err_kms.values
print(len(T),'velocities, errors',np.percentile(e,[0,50,100]).round(2),'outlier prob max',d.rv_outlier_probability.max())
ck=CK[t]['ck'];T0,P=ck['p'][0],ck['p'][1]
def outer_v(x,j,T):
    """speed of the pair's centre along the line of sight (away = plus), km/s, from the outer orbit of the third star relative to the pair"""
    Po,ec,w,Tp,i=x['P'][j],x['e'][j],np.radians(x['w_deg'][j]),x['Tp'][j],np.radians(x['i_deg'][j]);M=((T-Tp)/Po%1)*2*np.pi;E=M+ec*np.sin(M)
    for _ in range(50):E-=(E-ec*np.sin(E)-M)/(1-ec*np.cos(E))
    nu=2*np.arctan2(np.sqrt(1+ec)*np.sin(E/2),np.sqrt(1-ec)*np.cos(E/2));return -x['K_pair_kms'][j]*(np.cos(w+nu)+ec*np.cos(w))
def fit(T,v,s,vo,free=True):
    # primary is behind at main eclipse (phase 0): its speed is K1*sin(2 pi phase)*(-1)? sign left free, small eccentricity by first harmonics
    ph=2*np.pi*(T-T0)/P;X=[np.ones_like(T),np.sin(ph),np.cos(ph)]+([vo] if free else []);X=np.array(X).T/s[:,None];q,*_=np.linalg.lstsq(X,v/s,rcond=None);C=np.linalg.inv(X.T@X);return q,np.sqrt(np.diag(C)),((v/s-X@q)**2).sum()
for lab,f in (('same direction','out/mc_141685465_both_pro_1.pkl'),('opposite','out/mc_141685465_both_retro_2.pkl')):
    D,PP,L,I,B,N=tb_post.load(f,n=600,seed=3);x=tb_post.derive(PP,I,D['i0']);R=[]
    # light travel moves the pair's own clock: phase corrected with the same outer orbit
    for j in range(len(PP)):
        vo=outer_v(x,j,T);jit=.0
        for _ in range(30):
            s=np.hypot(e,jit);q,sq,c=fit(T,v,s,vo);r=c/(len(T)-4)
            if abs(r-1)<.01 or (jit==0 and r<1):break
            jit=max(0,np.sqrt(max(0,jit**2+(r-1)*np.median(s)**2*.8)))
        q0,s0,c0=fit(T,v,s,vo,False);R.append((q[3],sq[3],q[1],q[2],q[0],jit,c,c0))
    R=np.array(R);w=np.exp(-.5*(R[:,6]-R[:,6].min()));print(lab,'s = %.2f +- %.2f (fit error) , spread over draws %s'%(np.median(R[:,0]),np.median(R[:,1]),np.percentile(R[:,0],[2.5,16,84,97.5]).round(2)),'K1 %.1f'%np.hypot(np.median(R[:,2]),np.median(R[:,3])),'phase terms %.1f %.1f'%(np.median(R[:,2]),np.median(R[:,3])),'extra scatter %.1f'%np.median(R[:,5]),'chi2 with %.1f without third star %.1f'%(np.median(R[:,6]),np.median(R[:,7])))
