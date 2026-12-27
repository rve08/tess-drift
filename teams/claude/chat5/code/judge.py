import sys;sys.path.insert(0,'code')
from glight import *
NP,SW=6000,6
def judge(tic,use,shift=None,band='g',seeds=(1,2),np_=NP,sw=SW,keep=False):
    o=star(tic,use,band,shift);T=tess(tic,use,shift);r=dict(tic=tic,use=use,nt=len(T[0]))
    if o is None or len(T[0])<7:r['cls']='no data';return r,None,None
    e=o['t']<T_LAUNCH;m,g=slopes(o,0);r.update(n=o['n'],rej=round(o['rej'],3),jit=round(o['jit'],5),n_pre=int(((np.abs(o['x'][:,0])<o['tp']['p'].hw)&e&(o['ty']==1)).sum()+(((np.abs(o['x'][:,1])<o['tp']['s'].hw)&e&(o['ty']==2)).sum() if 's' in use and 's' in o['tp'] else 0)))
    Z={};res={}
    for k in 'SRDW':
        z=[smc(T,o,k,np_=np_,sw=sw,seed=s) for s in seeds];a=np.array([q['Z'][2] for q in z]);Z[k]=float(np.log(np.mean(np.exp(a-a.max())))+a.max());r['Z_'+k]=round(Z[k],2);r['sd_'+k]=round(float(a.std()),2);res[k]=z[0]
    b=max(Z.values());alive=''.join(k for k in 'SRDW' if b-Z[k]<=5);r['alive']=alive
    r['cls']=('gaia unreliable' if r['rej']>.15 else 'no early eclipses' if r['n_pre']<2 else 'wave' if alive in('W',) else 'drift' if alive=='D' else 'wave or drift' if set(alive)=={'D','W'} else 'straight' if 'S' in alive and not set(alive)&set('DW') else 'no pattern' if alive=='R' else 'open')
    return r,o,res if keep else None
