import pickle,sys,numpy as np
from kfit import good
import os
def go(t,T0off=None):
    d=pickle.load(open(f'/home/claude/work/sc/res/{t}.pkl','rb'));R=pickle.load(open(f'/home/claude/work/sc/res/{t}.res','rb'));P=d['P'];K,sn=good(d);p={int(r[0]):r for r in d['p']};s2={int(r[0]):r for r in d['s']} if 's' in d else {}
    F=np.array(d['F']);X={'main':[], 'second':[]};res={}
    for lab,ref in(('main',p),('second',s2)):
        num=den=0;N=0;v=[]
        for s,t_,y,w in R:
            if s not in ref:continue
            # mid eclipse of this type: mytime row = [sector, mean time, delay, ...] relative to its own ephemeris; find from fold instead
            pass
    return d,R
def run(t,hw,Tm):
    """Tm: mid-eclipse time (BTJD) of main and second eclipse, hw half width (d) of inner part"""
    d=pickle.load(open(f'/home/claude/work/sc/res/{t}.pkl','rb'));R=pickle.load(open(f'/home/claude/work/sc/res/{t}.res','rb'));P=d['P'];oc=d['oc'];K,sn=good(d);F=np.array(d['F'])[:]
    from sc import amp
    for lab,T0 in Tm:
        a,b=[],[]
        for s,tt,y,w in R:
            if s not in oc:continue
            w1=np.isfinite(y).astype(float);x=((tt-T0-oc[s]/86400)/P+.5)%1*P-.5*P;ina=abs(x)<hw;wo=w*(abs(x)>2.2*hw)
            z,e,_,tm=amp(tt,y,wo,F);m=np.real(np.exp(2j*np.pi*np.outer(tt-tm,F))@z);q=ina&(abs(y)<8*np.std(y[w>0]))
            if q.sum()<50:continue
            B=np.c_[m[q],np.ones(q.sum())];c=np.linalg.lstsq(B,y[q],rcond=None)[0];a.append(c[0]);b.append(np.sum((m[q]-m[q].mean())**2))
        a,b=np.array(a),np.array(b);mu=(a*b).sum()/b.sum();print(t,lab,'pulse strength in eclipse / outside: %.3f +- %.3f (%d sectors)'%(mu,np.sqrt(((a-mu)**2*b).sum()/b.sum()/(len(a)-1)),len(a)))
