import sys,pickle,ctypes as C;sys.path.insert(0,'/home/claude/rv/et');from w329 import *
L=C.CDLL('/home/claude/rv/et/pairlc.so');dp=C.POINTER(C.c_double);L.lost.argtypes=[C.c_int,dp]+[C.c_double]*5+[C.c_int,C.c_double,dp,dp];pp=lambda a:a.ctypes.data_as(dp)
def lost(x,ci,r1,r2,P): x=np.ascontiguousarray(x,float);a=np.zeros(len(x));b=a.copy();L.lost(len(x),pp(x),ci,r1,r2,.25,.25,7,30/1440/P,pp(a),pp(b));return a,b
Z=[]
for s,src in S:
    t,y,p,ex,k,solve=one(s,src);c=raw(s,src)[2];X=base(t[k],ex);Q=np.linalg.qr(X)[0];R,_,_=solve(p,ex,k,True);sd=np.std(R[k])*1.6;Z.append(dict(s=s,t=t[k],y=y[k]-Q@(Q.T@y[k]),Q=Q,sd=sd,c=c,dA=p[2],dB=p[3]))
pickle.dump(Z,open('t329.pkl','wb'))
# parameters: A: ratio k, light l1,l2 ; B same; per sector ci_A, ci_B ; radius sums fixed per run
def model(q,z,i,rsA,rsB):
    kA,a1,a2,kB,b1,b2=q[:6];ca,cb=q[6+i],q[6+len(Z)+i];r1=rsA/(1+kA);A1,A2=lost((z['t']-TA-z['dA'])/PA,ca,r1,rsA-r1,PA);r1=rsB/(1+kB);B1,B2=lost((z['t']-TB-z['dB'])/PB,cb,r1,rsB-r1,PB)
    m=-z['c']*(a1*A1+a2*A2+b1*B1+b2*B2);return m-z['Q']@(z['Q'].T@m)
def res(q,rsA,rsB): return np.concatenate([(z['y']-model(q,z,i,rsA,rsB))/z['sd'] for i,z in enumerate(Z)]+[np.array([(q[0]-.92)/.12,(q[3]-.85)/.15,(sum(q[1:3])+sum(q[4:6])-1)/.05])])
if __name__=='__main__':
    n=len(Z);YR=np.array([2014.94+z['t'].mean()/365.25 for z in Z]);out=[]
    for rsA in(.26,.30,.34,.38):
        for rsB in(.26,.30,.34):
            q0=np.r_[.92,.25,.2,.85,.3,.25,np.linspace(rsA*.93,rsA*.88,n),np.linspace(rsB*.86,rsB*.80,n)]
            r=least_squares(res,q0,args=(rsA,rsB),x_scale=np.r_[.1,.05,.05,.1,.05,.05,np.full(2*n,.01)],bounds=(np.r_[.5,.02,.02,.4,.02,.02,np.zeros(2*n)],np.r_[1.3,.7,.7,1.3,.7,.7,np.full(2*n,.5)]),max_nfev=40)
            q=r.x;J=np.linalg.pinv(r.jac.T@r.jac);iA=np.degrees(np.arccos(q[6:6+n]));iB=np.degrees(np.arccos(q[6+n:]));fA=np.polyfit(YR-2022,iA,1);fB=np.polyfit(YR-2022,iB,1)
            out.append((2*r.cost,rsA,rsB,q,iA,iB));print('rA+rB: A %.2f B %.2f chi2 %.0f (n %d) | k %.2f l %.2f %.2f | k %.2f l %.2f %.2f sum %.2f | tilt A %s %.3f deg/yr | tilt B %s %.3f deg/yr'%(rsA,rsB,2*r.cost,len(r.fun),*q[:6],q[1]+q[2]+q[4]+q[5],iA.round(2)[[0,2,3,5,7]],fA[0],iB.round(2)[[0,2,3,5,7]],fB[0]),flush=True)
    pickle.dump((YR,out),open('t329_out.pkl','wb'))
