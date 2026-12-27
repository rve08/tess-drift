# Gaia's double-line velocities per visit against three stars: two in the pair, one outside
import sys;sys.path.insert(0,'code')
import numpy as np,pandas as pd,pickle,ap
from scipy.optimize import least_squares
TIC=sys.argv[1];SID={'255921197':'2274766275128228352','202490797':'1616781928241415936'}[TIC]
d=pd.read_csv(f'data/sc_{SID}_EPOCH_PARAMETERS_RVS_DOUBLE.csv');t=d.obs_time_rv.values-1802.5+d.obs_time_bary_corr.values/86400e9
va,ea,vb,eb=d.radial_velocity_primary.values,d.radial_velocity_primary_error.values,d.radial_velocity_secondary.values,d.radial_velocity_secondary_error.values
o=pickle.load(open(f'out/sc2_{TIC}_pdc.pkl','rb'));P,T0=o['P'],o['T0'];q=np.load(f'out/sc7_{TIC}.npz')['best'];Po,e,Tp,w,i,rho,a12,a3=np.exp(q[0]),q[1],q[2]*np.exp(q[0]),q[3],q[4],q[5],q[6],q[7]
h=.01;zf=lambda x:(lambda XY:(np.sin(w)*XY[0]+np.cos(w)*XY[1])*np.sin(i))(ap.kep(x,Po,e,Tp))
dz=(zf(t+h)-zf(t-h))/2/h*1.495978707e8/86400;Vp,V3=-a12*dz,a3*dz      # km/s, positive = away
# the eclipse clock: linear part of the delays belongs to P and T0; light travel time of the pair
T=np.array([r[1].mean() for r in o['R']]);D=np.load(f'out/sc6_{TIC}.npz');g=zf(D['T']);X=np.c_[np.ones(len(T)),D['T']-2600];c=np.linalg.lstsq(X,(D['e']+a12*g*499.0048)/86400,rcond=None)[0];late=lambda x:c[0]+c[1]*(x-2600)-a12*zf(x)*499.0048/86400
ph1=((t-T0-late(t))/P);ph=(ph1/2)%1   # turns of 2P
print(TIC,'visits',len(t));print('outer velocities: pair %.1f to %.1f, third %.1f to %.1f km/s'%(Vp.min(),Vp.max(),V3.min(),V3.max()))
for k in np.argsort(ph):print('  BTJD %.2f phase(2P) %.3f broad %+.1f+-%.1f narrow %+.1f+-%.1f | pair %+.1f third %+.1f'%(t[k],ph[k],va[k],ea[k],vb[k],eb[k],Vp[k],V3[k]))
from numpy.linalg import lstsq,inv
G=1.0361e-7
def wls(X,y,s0,names,clip=4.5):
    s=s0.copy();k=np.ones(len(y),bool);j=1.
    for it in range(80):
        W=1/np.hypot(s,j);z=lstsq((X*W[:,None])[k],(y*W)[k],rcond=None)[0];r=(y-X@z)*W;c=(r[k]**2).sum()/(k.sum()-X.shape[1]);j*=np.sqrt(c);j=max(j,1e-3)
    C=inv((X*W[:,None])[k].T@(X*W[:,None])[k]);print('   ',', '.join(f'{n} {a:.2f}+-{b:.2f}' for n,a,b in zip(names,z,np.sqrt(np.diag(C)))),'| extra scatter %.1f km/s, %d visits'%(j,k.sum()));return z,np.sqrt(np.diag(C)),j
if TIC[0]=='2' and TIC[1]=='5':
    x=2*np.pi*ph;s=np.sin(x);k=abs(s)>.7;print('near greatest speed:',k.sum())
    # the narrow line is one of two near-equal stars; which one is decided by the sign (far from ambiguous here)
    vm=np.median(vb[k]);sg=np.where((vb+20-Vp)>0,1,-1.);one=np.ones(len(t))
    z,e_,j=wls(np.c_[one,Vp,sg*abs(s)][k],vb[k],eb[k],['system','outer motion of pair (1 expected)','K'])
    st=sg*np.sign(s)      # +1: star 1, -1: star 2
    z,e_,j=wls(np.c_[one,Vp,sg*abs(s)*(st>0),sg*abs(s)*(st<0)][k],vb[k],eb[k],['system','outer motion','K star 1','K star 2'])
    for nm,PP,K in(('two equal eclipses per turn, 1.7785 d',2*P,z[2]+z[3]),):print('   pair mass x sin3(i): %.2f Suns'%(G*K**3*PP),nm,'| error %.2f'%(3*G*K**2*PP*np.hypot(e_[2],e_[3])))
    print('   sides seen: star1/star2',(st[k]>0).sum(),(st[k]<0).sum(),'phases of star1',ph[k][st[k]>0].round(2),'star2',ph[k][st[k]<0].round(2))
    # control: random outer phases
    best=z
else:
    x=2*np.pi*(ph1%1);one=np.ones(len(t));print('narrow line, period of the pair 1.696 d');z,e_,j=wls(np.c_[one,Vp,-np.sin(x),np.cos(x)],vb,eb,['system','outer motion of pair (1 expected)','K (- sine)','cosine'])
    orb=z[2]*-np.sin(x)+z[3]*np.cos(x);K=np.hypot(z[2],z[3]);f=G*K**3*P;print('   mass function %.4f'%f)
    for M1 in(1.2,1.5,1.8,2.1):
        m=.3
        for _ in range(99):m=(f*(M1+m)**2)**(1/3)
        print('   star of %.1f Suns has a companion of %.2f'%(M1,m),end=';')
    print();print('broad line');wls(np.c_[one,V3,orb],va,ea,['system','outer motion of third star (1 expected)','share of the narrow orbit'])
    x2=2*np.pi*ph;print('narrow line if the period is 3.39 d');wls(np.c_[one,Vp,np.sin(x2),np.cos(x2)],vb,eb,['system','outer','sin','cos'])
