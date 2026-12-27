import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('/home/claude/rv/et/a329.py').read().split("if __name__=='__main__':")[0])
# times of both pairs in half sectors, from the tilt model with free shifts
H=[]
for i,z in enumerate(Z):
    t=z['t'];mid=np.median(t);Q=z['Q'];F=z['y']
    full=lambda dA,dB:(lambda v:v-Q@(Q.T@v))(-z['c']*sum(np.array(lost((t-T-d)/P,p[o+i],p[a]/(1+p[2+3*a]),p[a]-p[a]/(1+p[2+3*a]),P)).T@np.array([p[3+3*a],p[4+3*a]]) for a,o,P,T,d in((0,8,PA,TA,dA),(1,8+n,PB,TB,dB))))
    for hh in(0,1):
        k=(t<mid) if hh==0 else (t>=mid);g=lambda q:((F-full(*q))/z['sd'])[k];b=None
        for st in((z['dA'],z['dB']),):
            r=least_squares(g,st,x_scale=.003,diff_step=1e-2);J=np.linalg.inv(r.jac.T@r.jac);sc=1.8;H.append((t[k].mean(),r.x[0]*1440,J[0,0]**.5*1440*sc,r.x[1]*1440,J[1,1]**.5*1440*sc))
H=np.array(H);print('half-sector clocks (min):');print(H.round(2))
tt,a,ea,b,eb=H.T;ea=np.hypot(ea,.4);eb=np.hypot(eb,.4)
def lin(q,out=False):
    P_,e,tp,w=q;s,c=f(tt,P_,e,tp,0.),f(tt,P_,e,tp,np.pi/2);v=np.cos(w)*s+np.sin(w)*c;R=[];Kk=[]
    for y,er_ in((a,ea),(b,eb)): X=np.c_[np.ones(len(tt)),(tt-2800)/1000,v]/er_[:,None];k=np.linalg.lstsq(X,y/er_,rcond=None)[0];R.append(y/er_-X@k);Kk.append(k)
    return (R,Kk) if out else np.concatenate(R)
def chi0(): 
    s=0
    for y,er_ in((a,ea),(b,eb)): X=np.c_[np.ones(len(tt)),(tt-2800)/1000]/er_[:,None];k=np.linalg.lstsq(X,y/er_,rcond=None)[0];s+=((y/er_-X@k)**2).sum()
    return s
print('straight clocks chi2 %.0f for %d times'%(chi0(),2*len(tt)))
# free search over lap period, no Gaia input
B=[]
for P_ in np.geomspace(120,900,160):
    best=None
    for e in(.1,.45,.7):
        for k in range(5):
            for w in(0,1.6):
                r=least_squares(lambda q:lin((P_*(1+.004*np.tanh(q[3])),q[0],q[1],q[2])),[e,2800+k*P_/5,w,0.],bounds=([0,-1e4,-20,-9],[.9,1e4,20,9]),x_scale=[.1,P_*.05,.3,.5],max_nfev=25)
                if best is None or r.cost<best[0]: best=(r.cost,P_*(1+.004*np.tanh(r.x[3])),*r.x[:3])
    B.append((2*best[0],*best[1:]))
B.sort();seen=[]
for q in B:
    if all(abs(q[1]/s-1)>.015 for s in seen):
        seen.append(q[1]);R,Kk=lin(q[1:],True);print('  lap %.1f d chi2 %.1f e %.2f | delay size A %.1f B %.1f min -> mass ratio B/A %.2f'%(q[1],q[0],q[2],Kk[0][2],Kk[1][2],-Kk[0][2]/Kk[1][2]))
    if len(seen)>7: break
np.save('b329_times.npy',H)
