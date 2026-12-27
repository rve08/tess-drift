"""Analytic derivative of the independently reproduced timing model. Irwin et al. 2018 Table 3."""
from r3_fit import *
RV=np.array([[6560.6761,33.524,-124.200,-9.361],[6573.7180,-40.958,94.424,-14.312],[6574.7155,22.625,-87.527,-14.641],[6575.7592,25.449,-90.200,-14.774],[6576.7053,-43.197,103.919,-15.159],[6578.6669,35.967,-121.785,-16.004],[7583.9030,38.591,-119.870,-22.153]])
t=RV[:,0]-7000
m=.5818
ab=RV[:,1:3]@np.array([.430,.1518])/m
c=RV[:,3]
sa=np.hypot(.43*1.6,.1518*2.5)/m
sc=1.6
def test(p,e,tp,K,w):
    def pred(t):
        E=kepler(TAU*(t-tp)/p,e)
        return K*299792.458/86400*TAU/p*(np.sqrt(1-e*e)*np.cos(w)*np.cos(E)-np.sin(w)*np.sin(E))/(1-e*np.cos(E))
    def ctr(x):return x-x.mean(axis=-1,keepdims=True)
    for offsets in [np.arange(0,p,2),np.linspace(0,p,30000,endpoint=False)]:
        v=ctr(pred(t+offsets[:,None]))
        ratio=-(v@ctr(c))/(v*v).sum(axis=1)
        qa=np.sum(((ctr(ab)-v)/sa)**2,axis=1)
        qc=np.sum(((ctr(c)+ratio[:,None]*v)/sc)**2,axis=1)
        score=qa+qc
        print('phase',np.mean((ratio>0)&(score<=score[0])))
    f=(K/499.004784)**3/(p/365.25)**2
    print('const',sum((ctr(ab)/sa)**2),sum((ctr(c)/sc)**2),'fit',qa[0],qc[0],'ratio',ratio[0],sc/np.linalg.norm(v[0]),'M',m/ratio[0],brentq(lambda z:z**3/(m+z)**2-f,0,10))
    print('gamma AB,C',np.mean(ab-pred(t)),np.mean(c+ratio[0]*pred(t)))
if __name__=='__main__':
    r=next(r for r in read('r3_checks.csv') if r['model']=='free')
    test(*[float(r[k]) for k in ('P','e','tp','K')],np.deg2rad(float(r['omega'])))
    test(322.41,.320,2391.53,98.70,np.deg2rad(176.46))
    test(322.70551,.279486,794.057,95.77,np.deg2rad(194.357))
