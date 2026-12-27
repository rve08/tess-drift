"""weights again: speeds + positions + one clock of Gaia, TESS and ASAS-SN (or ASAS-3 for 263306118), pair's own lap may change steadily"""
import sys;sys.path.insert(0,'/home/claude/rv/w2');sys.path.insert(0,'/home/claude/rv/nh')
import t6,t5;from t5 import *
from bend import clocksets
import json
W2='/home/claude/rv/w2/';U=json.load(open(W2+'allclocks.json'));ST={s['tic']:s for s in json.load(open(W2+'stars.json'))}
PB=json.load(open('/home/claude/rv/w2/plxbias.json'));BIAS=[0.]
class S3(sl.S):
    """Gaia's parallaxes are a little too small: the correction per star goes in where the clock's path is turned into an angle"""
    @property
    def plx0(s): return s._p0
    @plx0.setter
    def plx0(s,v): s._p0=v-BIAS[0]
def combined(t):
    if t=='122501841':
        J=json.load(open(W2+'fix122.json'));S_=[[np.array(x) for x in q] for q in J['sets']];c=J['fit']['coef'];off=c[3]
    else:
        S_,nm,_=clocksets(t,U,old=(t=='263306118'));m=U[t]['modern'][3] if t!='263306118' else U[t]['all'][3];off=m['coef'][3] if len(m['coef'])==5 else 0.
        se=json.load(open(W2+'orbits.json'))[t].get('se',0.);S_=[list(s) for s in S_];S_[0][2]=np.sqrt(np.maximum(S_[0][2]**2-se**2,20.**2))
        if t=='263306118': off=json.load(open(W2+'four.json'))['all']['fits']['b']['c'][2]
    T,y,e,f=[np.concatenate(x) for x in zip(*S_)];y=y-off*f;i=np.argsort(T);return dict(t=T[i],y=y[i]-np.median(y),e=e[i],n=np.ones(len(T)),P=ST[t]['P'],H=4,depth=0,N=len(T),band='all',tess=f[i])
def go(t):
    try:
        s=ST[t];n='nh'+s['gaia'];c=combined(t);BIAS[0]=PB.get(s['gaia'],0.);sl.S=S3;sl.clock=lambda tic,H=None,chunk=None,pre=None,P0=None:{k:(v.copy() if isinstance(v,np.ndarray) else v) for k,v in c.items()}
        # start from the clock's own orbit too
        f=sl.G+f'cache/slide/{n}.npz';o,S_=sl.whole(n,say=False);return t,o
    except Exception as e:
        import traceback;return t,dict(fail=traceback.format_exc()[-500:])
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor,as_completed
    out={};T=[t for t in ST if ST[t]['role']=='target' and t not in('51172131','278520683','419472072','210037094','429045307','422252417','243569925')]
    with ProcessPoolExecutor(1) as ex:
        for t,o in ex.map(go,T):
            out[t]=o;json.dump(out,open(W2+'weigh3b.json','w'))
            if 'Z_m3' in o:
                z='Z_' if o['blend_need']<20 else 'T_';print(t,z,'lap %.0f (%.0f-%.0f) e %.2f'%(*o[z+'P'],o[z+'e'][0]),'m3 %.2f (%.2f-%.2f)'%tuple(o[z+'m3']),'pair %.2f (%.2f-%.2f)'%tuple(o[z+'mpair']),'light3 %.2f'%o[z+'light3'][0],'tilt %.0f'%o[z+'tilt'][0],'size misfit %.1f blend %.1f'%(o['tie_cost'],o['blend_need']),'sec %.0f'%o['sec'],flush=True)
            else: print(t,o.get('fail') or o.get('cerr'),flush=True)
