import sys,json;sys.path.insert(0,'/home/claude/rv/et');from v548 import *
F=json.load(open('v548_freq.json'))['F'];nm=int(sys.argv[2]) if len(sys.argv)>2 else 30;F=np.array(F[:nm]);col=sys.argv[1] if len(sys.argv)>1 else 'SAP_FLUX'
tag=sys.argv[3] if len(sys.argv)>3 else 'SPOC';L=[l for l in load(col,tag) if tag=='SPOC' or l[0]>50];S=[s for s,_,_ in L];O={s:solve(t,y,F) for s,t,y in L};T={s:t.mean() for s,t,_ in L}
# pulse phases and errors per sector (red-noise factor from the spectrum near each rhythm)
ph=np.zeros((len(F),len(S)));er=ph.copy();am=ph.copy()
for i,(s,t,y) in enumerate(L):
    o=O[s];r=o['r'].copy();r[~o['k']]=0;fr=np.arange(3,45,.01);sp=amp(t,r,fr)
    for k,f in enumerate(F):
        a,b=o['qp'][2*k:2*k+2];A=np.hypot(a,b);m=(abs(fr-f)<1.5);n=np.sqrt((sp[m]**2).mean()/2);ph[k,i]=np.arctan2(-b,a);er[k,i]=n/A;am[k,i]=A
tm=np.array([T[s] for s in S])
# eclipse delay per sector: shift of the sector's own smooth pair curve against the average curve
def ecl_delay():
    g=np.linspace(0,P0,2000,endpoint=False);H=len(O[S[0]]['qb'])//2;B={s:binb(g,H=H)@O[s]['qb'] for s in S};wt=np.ones(len(g));d={s:0. for s in S}
    for it in range(5):
        M=np.mean([np.interp((g+d[s])%P0,g,B[s],period=P0) for s in S],0);dM=np.gradient(M,g)
        for s in S:
            for _ in range(4):
                y=np.interp((g+d[s])%P0,g,B[s],period=P0);X=np.c_[dM,M,np.ones_like(M)];q=np.linalg.lstsq(X,y,rcond=None)[0];d[s]-=q[0]/q[1]
    # error: block scatter: repeat on halves of each sector
    return d
D=ecl_delay();Dv=np.array([D[s] for s in S])*86400
def half_err():
    e=[]
    for s,t,y in L:
        z=[]
        m=np.median(t)
        for k in(t<m,t>=m):
            o=solve(t[k],y[k],F[:14],H=50);z.append(o['qb'])
        g=np.linspace(0,P0,2000,endpoint=False);a,b=[binb(g,H=50)@q for q in z];X=np.c_[np.gradient(b,g),b,np.ones_like(b)];q=np.linalg.lstsq(X,a,rcond=None)[0];e.append(abs(q[0]/q[1])*86400/2)
    return np.array(e)
De=np.maximum(half_err(),3.)
print('eclipse delay (s, own zero and period):',dict(zip(S,Dv.round(1))),'err',De.round(1))
# unwrap each rhythm across the years: free frequency and phase, delay = R*eclipse delay
def chi(R,E=Dv,ret=False):
    tot=0;W=[]
    for k,f in enumerate(F):
        w=1/np.hypot(er[k],2*np.pi*f*abs(R)*De/86400);w=1/np.hypot(1/w,.01);p=ph[k]+2*np.pi*(f*0)+2*np.pi*f*R*E/86400  # remove predicted delay: phase of cos(2pi f (t-tau)) = -2pi f tau
        best=None
        for df in np.arange(-.0016,.0016,.00002):
            z=p-2*np.pi*df*(tm-2800);c0=np.angle((w**2*np.exp(1j*z)).sum());r=np.angle(np.exp(1j*(z-c0)));c=((r*w)**2).sum()
            if best is None or c<best[0]:best=(c,df)
        c=best;z=p-2*np.pi*best[1]*(tm-2800);c0=np.angle((w**2*np.exp(1j*z)).sum());r=np.angle(np.exp(1j*(z-c0)));X=np.c_[np.ones(len(tm)),(tm-2800)/1000];q=np.linalg.lstsq(X*w[:,None],r*w,rcond=None)[0];r=r-X@q;W.append((((r*w)**2).sum(),best[1]+q[1]/1000/2/np.pi,r,w));tot+=W[-1][0]
    return (tot,W) if ret else tot
Rs=np.arange(-4,4.01,.25);c=np.array([chi(R) for R in Rs]);i=c.argmin();r2=np.arange(Rs[i]-.3,Rs[i]+.31,.03);c2=np.array([chi(R) for R in r2]);R=r2[c2.argmin()];tot,W=chi(R,ret=True)
dof=len(F)*(len(S)-2)-1;sc=max(1,c2.min()/dof);p=np.polyfit(r2-R,c2,2);print(col,'rhythms',len(F),'slope %.3f +- %.3f chi2 %.0f for %d | slope 0: %.0f | slope +1: %.0f | slope -1: %.0f | slope -1.96: %.0f'%(R-p[1]/2/p[0],np.sqrt(sc/p[0]),c2.min(),dof,chi(0.),chi(1.),chi(-1.),chi(-1.96)))
print('scan',[(round(a,2),round(b)) for a,b in zip(Rs,c)])
# common pulse delay per sector (free), given linear phase per rhythm
Fb=F+np.array([w[1] for w in W]);A=[];b=[]
for k,f in enumerate(F):
    r,w=W[k][2],W[k][3]
    for j in range(len(S)):
        row=np.zeros(len(S)+2*len(F));row[j]=-2*np.pi*f/86400;row[len(S)+2*k]=1;row[len(S)+2*k+1]=(tm[j]-2800)/1000;A.append(row*w[j]);b.append((r[j]-2*np.pi*f*R*Dv[j]/86400)*w[j])
A=np.array(A);b=np.array(b);X=np.r_[A,1e-4*np.eye(A.shape[1])];q=np.linalg.lstsq(X,np.r_[b,np.zeros(A.shape[1])],rcond=None)[0];C=np.linalg.inv(X.T@X)
Z=np.c_[np.ones(len(S)),tm-2800];pr=lambda v:v-Z@np.linalg.lstsq(Z,v,rcond=None)[0]
print('pulse delay per sector minus straight line',dict(zip(S,pr(q[:len(S)]).round(0))));print('eclipse delay minus straight line    ',dict(zip(S,pr(Dv).round(0))))
print('slope per rhythm:')
for k,f in enumerate(F):
    cc=[];w=1/np.hypot(er[k],.01);y=ph[k]-2*np.pi*(Fb[k]-f)*(tm-2800)+2*np.pi*f*R*Dv/86400;y=np.angle(np.exp(1j*(y-np.angle((w**2*np.exp(1j*y)).sum()))));y=y-2*np.pi*f*R*Dv/86400
    X=np.c_[np.ones(len(tm)),(tm-2800)/1000,-2*np.pi*f*Dv/86400];q_=np.linalg.lstsq(X*w[:,None],y*w,rcond=None)[0];Ci=np.linalg.inv((X*w[:,None]).T@(X*w[:,None]));ch=(((y-X@q_)*w)**2).sum();print('  %.5f amp %.0f ppm slope %.2f +- %.2f chi2 %.0f/8'%(Fb[k],am[k].mean()*1e6,q_[2],np.sqrt(Ci[2,2]*max(1,ch/8)),ch))
np.savez(f'v548_{col}_{tag}.npz',S=S,tm=tm,D=Dv,De=De,F=Fb,ph=ph,er=er,am=am,R=R,pd=q[:len(S)],pe=np.sqrt(np.diag(C))[:len(S)]*np.sqrt(sc))
