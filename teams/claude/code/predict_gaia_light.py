# Frozen prediction of the eclipse delay of TIC 32000625 for 2014-2026 from TESS times + Gaia velocities. No Gaia brightness used.
import sys,json,csv,numpy as np;sys.path.insert(0,'claude');import joint as J
T=J.T;oc=J.oc;sec=J.sec;x0=J.tt.mean()
# reference clock behind oc_seconds: mid-eclipse(N) = T0 + N*P. The csv rounds the cycle counts, so use the full-precision fits.
import pickle,analyze;r=pickle.load(open('data/claude_raw_ext.pkl','rb'))[32000625][1];K={};tab=analyze.table(r)
for ty in 'ps':
    q=[x for x in tab if x[0]==ty];n=np.array([x[3] for x in q]);y0=np.array([x[2]-x[4]/86400 for x in q]);A=np.c_[np.ones(len(n)),n];c=np.linalg.lstsq(A,y0,rcond=None)[0];K[ty]=c;print('reference clock',ty,'T0=%.7f P=%.10f largest misfit %.4f s'%(c[0],c[1],np.abs(y0-A@c).max()*86400))
print('secondary after primary: %.7f d'%(K['s'][0]-K['p'][0]))
d=json.load(open('data/joint.json'));j=d['j'];q,chi,C,R=J.fit('joint',j,q0=d['q']);print('orbit',q,'coef',C)
def curve(q,C,g):
    P,e,Tp,w=q;E=J.kep(g,P,e,Tp);L=(np.cos(E)-e)*np.sin(w)+np.sqrt(1-e*e)*np.sin(E)*np.cos(w);a,b,s,A=C[0];return a+b*(g-x0)/1000+A*L,a+b*(g-x0)/1000
g=np.arange(-900,4301,10.);y,l=curve(q,C,g)
Lp,F=J.parts(q);mo=np.c_[np.ones_like(J.tt),(J.tt-x0)/1000,sec*1.,Lp]@C[0];mv=np.c_[np.ones_like(J.tv),F]@C[1];st=np.hypot(J.oe,np.where(sec,j[1],j[0]));sv=np.hypot(J.ve,j[2]);rng=np.random.default_rng(7);B=[]
for i in range(300):
    s=J.fit('joint',j,mo+rng.normal(size=len(st))*st,mv+rng.normal(size=len(sv))*sv,q);B.append(curve(s[0],s[2],g)[0])
B=np.std(B,0)
# rival: straight clock fitted to the same TESS times
D=np.c_[np.ones_like(J.tt),(J.tt-x0)/1000,sec*1.]/st[:,None];cl=np.linalg.lstsq(D,oc/st,rcond=None)[0];line=cl[0]+cl[1]*(g-x0)/1000
O='/mnt/user-data/outputs/tess-drift/teams/claude/prediction_32000625.csv'
w=csv.writer(open(O,'w',newline=''));w.writerow('btjd_tdb,delay_orbit_s,delay_orbit_sigma_s,delay_straight_clock_s'.split(','))
for a in zip(g,y,B,line):w.writerow([f'{a[0]:.1f}',*(f'{v:.1f}' for v in a[1:])])
print('secondary extra offset in the joint fit %.2f s'%C[0][2],'straight-clock secondary offset %.2f'%cl[2]);k=(g>-700)&(g<1300);print('2014-2020: orbit minus straight clock, min/max',(y-line)[k].min().round(),(y-line)[k].max().round(),'typical sigma',np.median(B[k]).round(1),B[k].max().round(1))
