# V516 Cam: turning rate from the closing gap, what theory expects, the bend it would leave in the main clock, and two extra checks (raw light, place on the sky)
import sys,io,contextlib;sys.path.insert(0,'code')
with contextlib.redirect_stdout(io.StringIO()):
    from v516c import *
def gap(e,w):return ((Mconj(-np.pi/2-w,e)-Mconj(np.pi/2-w,e))/2/np.pi)%1
rate=-195.7;er=11.            # s per year: my slope; error from the sectors below
m=measure('s',TP['s'],2);x=(m[:,1]-2700)/365.25;W=1/np.hypot(m[:,3],20);A=np.c_[np.ones_like(x),x]*W[:,None];C=np.linalg.inv(A.T@A);q=C@A.T@(m[:,2]*W);r=(m[:,2]-q[0]-q[1]*x)*W;er=np.sqrt(C[1,1]*max(1,(r**2).sum()/(len(x)-2)));mp=measure('p',TP['p'],2);sp=np.polyfit((mp[:,1]-2700)/365.25,mp[:,2],1)[0];rate=q[1]-sp;print('gap closes by %.0f +- %.0f s per year'%(rate,er))
for h,sh in((.350,.013),(.34,.01),(.33,.01)):
    c=ecos(h,.6225);e=np.hypot(h,c);w=np.arctan2(h,c);d=1e-5;g=(gap(e,w+d)-gap(e,w-d))/2/d*P*86400;om=rate/g;print('e sin w %.3f: e %.3f w %.1f deg -> turning %.4f +- %.4f deg per year (%.5f deg per orbit), full turn %d years'%(h,e,np.degrees(w),np.degrees(om),abs(np.degrees(er/g)),np.degrees(om)*P/365.25,2*np.pi/om),end='')
    # bend of the main clock
    t=np.linspace(-2.27,2.27,50);T=[(P*86400/2/np.pi)*Mconj(np.pi/2-(w+om*z),e)+0*z for z in t];T=np.array(T);T-=np.polyval(np.polyfit(t,T,1),t);print('; bend left in the main clock %.1f s'%np.ptp(T))
M1,M2=1.45,1.48;a=18.12;e=.392
gr=np.degrees(6*np.pi*1.4766*(M1+M2)/(a*695700*(1-e*e)))*365.25/P;print('relativity: %.4f deg per year'%gr)
g2=(1+1.5*e*e+e**4/8)/(1-e*e)**5;f2=1/(1-e*e)**2;ps=(1+e)/(1-e)**3
for lk in(-2.3,-2.4,-2.5,-2.6):
    k=10**lk;s=0
    for r_,mr in((.110,M2/M1),(.092,M1/M2)):s+=k*r_**5*(15*mr*g2+(1+mr)*ps*f2)
    print('   tides with log k2 = %.1f: %.4f; together %.4f deg per year'%(lk,360*s*365.25/P,gr+360*s*365.25/P))
