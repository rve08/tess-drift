import sys,pickle;sys.path.insert(0,'/home/claude/rv/et')
import io,contextlib
src=open('/home/claude/rv/et/t329.py').read();src=src.split("Z=[]\nfor s,src in S:")[0]+"Z=pickle.load(open('/home/claude/rv/et/t329.pkl','rb'))\n"+src.split("pickle.dump(Z,open('t329.pkl','wb'))")[1].split("if __name__=='__main__':")[0];exec(src)
n=len(Z);YR=np.array([2014.94+z['t'].mean()/365.25 for z in Z])
def res2(p):  # p: rsA rsB + q ; light adds up to 1 within 3%
    r=np.concatenate([(z['y']-model(p[2:],z,i,p[0],p[1]))/z['sd'] for i,z in enumerate(Z)]);q=p[2:];return np.r_[r,(q[0]-.92)/.12,(q[3]-.92)/.12,(q[1]+q[2]+q[4]+q[5]-1)/.03]
def fit(p0):
    return least_squares(res2,p0,x_scale=np.r_[.02,.02,.1,.05,.05,.1,.05,.05,np.full(2*n,.01)],bounds=(np.r_[.15,.15,.5,.02,.02,.4,.02,.02,np.zeros(2*n)],np.r_[.5,.5,1.3,.7,.7,1.3,.7,.7,np.full(2*n,.5)]),max_nfev=60)
if __name__=='__main__':
    _,o=pickle.load(open('t329_out.pkl','rb'));b=min((x for x in o if x[1]==.30 and x[2]==.26),key=lambda x:x[0]);r=fit(np.r_[.30,.26,b[3]]);p=r.x;Cv=np.linalg.pinv(r.jac.T@r.jac);chi=2*r.cost/len(r.fun);print('chi2 %.0f for %d'%(2*r.cost,len(r.fun)))
    # noise is correlated: errors from leaving out / re-weighting whole days
    rng=np.random.default_rng(0);BS=[]
    for _ in range(24):
        w=[]
        for z in Z: d=np.floor(z['t']).astype(int);u=np.unique(d);c=rng.exponential(1,len(u));w.append(np.sqrt(c[np.searchsorted(u,d)]))
        w=np.r_[np.concatenate(w),1,1,1];BS.append(least_squares(lambda q:res2(q)*w,p,x_scale=np.r_[.02,.02,.1,.05,.05,.1,.05,.05,np.full(2*n,.01)],bounds=(np.r_[.15,.15,.5,.02,.02,.4,.02,.02,np.zeros(2*n)],np.r_[.5,.5,1.3,.7,.7,1.3,.7,.7,np.full(2*n,.5)]),max_nfev=12).x)
    BS=np.array(BS);e=BS.std(0);print('rA+rB: A %.3f+-%.3f B %.3f+-%.3f | A k %.2f light %.2f %.2f | B k %.2f light %.2f %.2f'%(p[0],e[0],p[1],e[1],*p[2:8]));print(' errors',e[2:8].round(3))
    out=dict(p=p.tolist(),BS=BS.tolist(),YR=YR.tolist());pickle.dump(out,open('t329b.pkl','wb'))
    for nme,o,rs in(('A',8,0),('B',8+n,1)):
        i=np.degrees(np.arccos(p[o:o+n]));I=np.degrees(np.arccos(BS[:,o:o+n]));print(nme,'tilt per sector',i.round(2),'+-',I.std(0).round(2));f=np.array([np.polyfit(YR-2022,x,1) for x in I]);ff=np.polyfit(YR-2022,i,1);rr=i-np.polyval(ff,YR-2022);d=(I-I.mean(0));print('   speed %.3f +- %.3f deg/yr; residuals from a straight line'%(ff[0],f[:,0].std()),rr.round(2),'; steps relative to 2019: ',(i-i[:2].mean()).round(2),'+-',(I-I[:,:2].mean(1)[:,None]).std(0).round(3))
        con=np.degrees(np.arccos(p[rs]));print('   eclipses exist above %.2f deg; reached (straight line) in %.1f'%(con,2022+(con-ff[1])/ff[0]))
    # one factor (foreign light) instead of tilt
    def res3(q): # same tilt always, factor per sector common to both pairs
        s=0;o=[]
        for i,z in enumerate(Z): m=model(np.r_[q[2:8],np.full(n,q[8]),np.full(n,q[9])],z,i,q[0],q[1]);o.append((z['y']-q[10+i]*m)/z['sd'])
        return np.concatenate(o)
    r3=least_squares(res3,np.r_[p[:8],p[8+4],p[8+n+4],np.ones(n)],x_scale=np.r_[.02,.02,.1,.05,.05,.1,.05,.05,.01,.01,np.full(n,.1)],bounds=(np.r_[.15,.15,.5,.02,.02,.4,.02,.02,0,0,np.zeros(n)],np.r_[.5,.5,1.3,.7,.7,1.3,.7,.7,.5,.5,np.full(n,5)]),max_nfev=60);print('no tilt, only a foreign-light factor per sector: chi2 %.0f'%(2*r3.cost),r3.x[10:].round(2))
