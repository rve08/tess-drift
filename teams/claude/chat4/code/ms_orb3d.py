# Gaia DR4 outer orbits (nss_two_body_orbit) against the eclipse times: does the light delay follow Gaia's orbit, and how large is it?
import numpy as np,json,sys; sys.path.insert(0,'/home/claude/work/sp'); import tfit; from split import outer
G=dict(  # P,eP,e,ee,Tp(J2017.5 days),eTp,w,ew,i,ei,a0,ea0,plx,eplx
 T264508409=(547.6549735,.4057,.246118,.0081,-254.816,2.853,18.616,2.179,155.0929,1.3412,1.08988,.00833,1.14688,.0060),
 T142148228=(1833.137,20.86,.50919,.00566,185.405,1.759,93.340,.385,76.011,.142,11.0453,.1234,6.52554,.0123),
 T164557531=(1176.2175,3.17,.088153,.0102,66.991,22.46,95.977,6.87,112.640,.347,1.50649,.0084,2.14151,.0060),
 T427240420=(322.7055,.3077,.279486,.0187,-142.818,3.348,194.357,3.92,89.174,.503,2.08986,.0206,21.52833,.0157),
 T164784457=(106.74358,.125,.212617,.0782,-41.511,6.55,210.944,22.7,80.056,2.09,.18887,.00738,1.263657,.0061))
E0=2457936.875-2457000
def timing(tic,P,e,Tp,w,fl=5.):
    t,y,er,s=tfit.times(tic); T=np.median(t); W=1/np.hypot(er,fl); L=outer(t,P,e,Tp,np.radians(w))[1]; D=np.c_[~s,s,(t-T)/1000,L]*1.; D=D[:,D.any(0)]; c,*_=np.linalg.lstsq(D*W[:,None],y*W,rcond=None); r=(y-D@c)*W; r0=(y-D[:,:-1]@np.linalg.lstsq(D[:,:-1]*W[:,None],y*W,rcond=None)[0])*W; C=np.linalg.inv((D*W[:,None]).T@(D*W[:,None])); return c[-1],C[-1,-1]**.5,(r**2).sum(),(r0**2).sum(),len(t)
if __name__=='__main__':
    J=json.load(open('orbits_times.json')); rng=np.random.default_rng(1)
    for k,g in G.items():
        tic=k[1:]; P,eP,e,ee,Tp,eTp,w,ew=g[:8]; o=J[tic]
        for lab,dw in (('w as Gaia',0),('w+180',180)):
            A,sA,x,x0,n=timing(tic,P,e,E0+Tp,w+dw); print(tic,lab,'delay size %.0f +- %.0f s, chi2 %.1f (no orbit %.1f, own best %.1f) n %d'%(A,sA,x,x0,o['chi2'],n))
        a=[]
        for _ in range(4000):
            q=(P+eP*rng.normal(),np.clip(e+ee*rng.normal(),0,.95),E0+Tp+eTp*rng.normal(),w+ew*rng.normal()); a.append(timing(tic,*q)[:3:2])
        a=np.array(a); b=a[:,1].min(); ww=np.exp(-.5*(a[:,1]-b)/max(1,b/(n-5))); m=np.sum(ww*a[:,0])/ww.sum(); print('   inside Gaia errors: best chi2 %.1f, delay size %.0f +- %.0f, effective samples %.0f'%(b,m,np.sqrt(np.sum(ww*(a[:,0]-m)**2)/ww.sum()),ww.sum()**2/(ww**2).sum()),flush=True)
