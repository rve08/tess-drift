# Generic version of t1.Star/same.Same for any star with ms/orbits_times.json + shared/templates.csv: inner clock incl. fitted clock terms and light delay, outer shape from the eclipse times.
import sys; sys.path[:0]=['/home/claude/work/sp','/home/claude/work/ms']
from split import *; from same import rot; import tfit,json
J=json.load(open('/home/claude/work/ms/orbits_times.json')); CK={}; DEP={}
for r in csv.DictReader(open(U+'teams/claude/shared/templates.csv')):
    if r['tic'] in J: CK.setdefault(r['tic'],{})[r['type']]=(float(r['T0_btjd_tdb']),float(r['period_d'])); k=(r['tic'],r['type']); DEP[k]=min(DEP.get(k,9),float(r['relative_flux']))
def clock(tic,o=None):
    """linear terms of the timing fit at the stored orbit: offset of the primary (s), offset of the secondary (s), slope (s per 1000 d), reference time"""
    o=o or J[tic]; t,y,e,s=tfit.times(tic); T=np.median(t); w=1/np.hypot(e,5.); L=o['A']*outer(t,o['P'],o['e'],o['Tp'],np.radians(o['w']))[1]; D=np.c_[~s,s,(t-T)/1000]*1.; D=D[:,D.any(0)]; c,*_=np.linalg.lstsq(D*w[:,None],(y-L)*w,rcond=None); return c[0] if (~s).any() else 0.,c[-1],T,np.std(y-L-D@c)
GAIA={}
def gaia(tic):
    sys.path.insert(0,'/home/claude/work/ms'); import orb3d; g=orb3d.G.get('T'+tic)
    if g is None: return None
    P,_,e,_,Tp,_,w=g[:7]; Tp=orb3d.E0+Tp; r=orb3d.timing(tic,P,e,Tp,w); w=w if r[0]>0 else w+180; A=abs(r[0]); return dict(P=P,e=e,Tp=Tp,w=w,A=A,Kab=2*np.pi*C*A/(P*86400*np.sqrt(1-e*e)))
class Gen:
    def __init__(s,tic,keep=None,orbit='timing'):
        s.tic=tic; s.o=o=J[tic] if orbit=='timing' else gaia(tic); z=np.load(f'/home/claude/work/sp/spec_{tic}.npz'); M=z['M']
        if keep is None: keep=np.isfinite(M[:,0])
        s.d=Data(tic,keep); t=s.d.t; s.out,L=outer(t,o['P'],o['e'],o['Tp'],np.radians(o['w'])); c0,c1,T,rms=clock(tic,o); s.trms=rms; T0,P=CK[tic]['p']; s.P=P
        s.ph=((t-(c0+c1*(t-T)/1000+o['A']*L)/86400-T0)/P)%1; s.sn=np.sin(2*np.pi*s.ph); s.Kab=o['Kab']; s.W=np.ones(len(s.d.f)); s.S=z['S'][keep]
    def white(s,v):
        d=s.d; A=np.exp(-2j*np.pi*v[:,None]*d.f/V); w=d.w[:,None]; S=(w*np.conj(A)*d.F).sum(0)/w.sum(); R=d.F-S*A; n=(w*np.abs(R)**2).sum(0)/(2*(len(d.t)-1)); k=np.ones(31)/31; s.n=np.convolve(np.pad(n,15,mode='edge'),k,'valid'); s.W=1/s.n
if __name__=='__main__':
    for tic in J:
        try: S=Gen(tic)
        except FileNotFoundError: print(tic,'no file'); continue
        inn=[(round(float(p),3)) for p in S.ph if min(p,1-p)<.05 or abs(p-.5)<.05]
        print(tic,'P %.5f'%S.P,'depths p %.3f s %.3f'%(1-DEP[tic,'p'],1-DEP.get((tic,'s'),1)),'timing rms %.1f s'%S.trms,'visits',len(S.d.t),'near eclipse',inn,'rel noise per visit',np.round(np.percentile(S.d.sig,[0,50,100]),3),'outer shape range',S.out.min().round(2),S.out.max().round(2))
