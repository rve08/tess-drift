from v548 import *
F=np.array([7.594,6.808,6.520,7.930,15.604,12.122,14.154,9.078,16.46,11.728,6.946,15.190,13.,3.492,2.092,8.734])
def get(s,sap=False):
    t,y,phi,scale,X,r=clean(s,sap)
    u=t-t.mean()
    # Partial out the binary and trend from every sine and cosine too.
    def project(z):return z-X@fit(X,z)
    A=waves(t-2700,F)
    n=len(F)
    Z=np.column_stack([A,A[:,:4]*u[:,None],A[:,n:n+4]*u[:,None]])
    R=project(Z)
    coef=fit(R,y)
    z=coef[:n]+1j*coef[n:2*n]
    dz=coef[2*n:2*n+4]+1j*coef[2*n+4:]
    residual=project(y)-R@coef
    # Block sandwich for the phases (scores summed by binary revolution)
    blocks=np.round((t-t0)/P).astype(int)
    scores=np.array([R[blocks==b].T@residual[blocks==b] for b in np.unique(blocks)])
    cov=np.linalg.solve(R.T@R,scores.T)
    err=np.sqrt(np.sum(np.imag((cov[:n]+1j*cov[n:2*n])/z[:,None])**2,axis=1))/(2*np.pi)*D/F
    out=dict(sector=s,t=t.mean(),scale=scale,ecl=float(rows[s]['oc_seconds']),ee=float(rows[s]['err_seconds']))
    for i,f in enumerate(F):
        out['a'+str(i)]=abs(z[i])*1e6
        out['p'+str(i)]=np.angle(z[i])/(2*np.pi)
        out['err'+str(i)]=err[i]
        if i<4: out['df'+str(i)]=-np.imag(dz[i]/z[i])/(2*np.pi)
    # Allow separate amplitudes in the middle, shoulders and remaining light.
    mid=abs(phi)<.035
    outer=(abs(phi)>.14)&(abs(phi)<.36)
    out['light']=(1+y[mid].mean())/(1+y[outer].mean())
    # compare the same sector before and after injection by differencing linear fits
    inj=0.0014*np.cos(2*np.pi*F[-1]*(t-2700-out['ecl']/D))
    Y=np.column_stack([y,y+inj,y+inj*np.where(mid,out['light'],1)])
    k=np.r_[0:4,n-1,n:n+4,2*n-1]
    H=np.column_stack([Z,A[:,k]*mid[:,None],A[:,k]*(~(mid|outer))[:,None]])
    B=np.column_stack([R,project(H[:,Z.shape[1]:])])
    C=fit(B,Y)
    co=C[:n]+1j*C[n:2*n]
    d=C[-20:-15]+1j*C[-15:-10]
    for i in range(4):
        ratio=1+d[i,0]/co[i,0]
        out['re'+str(i)],out['im'+str(i)]=ratio.real,ratio.imag
        out['outside'+str(i)]=np.angle(co[i,0])/(2*np.pi)
    for j in (1,2):
        out['recover'+str(j)]=abs(1+(d[-1,j]-d[-1,0])/(co[-1,j]-co[-1,0]))
    # raw recovery including pre-existing sky noise
    c=fit(R,Y[:,1])
    out['plantphase']=np.angle(c[n-1]+1j*c[2*n-1])/(2*np.pi)
    out['plantamp']=np.hypot(c[n-1],c[2*n-1])*1e6
    out['rawratio']=abs(1+d[-1,1]/co[-1,1])
    out['rawdim']=abs(1+d[-1,2]/co[-1,2])
    out['harmonic']=np.linalg.norm(project(waves(phi,[14])))/np.sqrt(len(t))
    # test apparent side peaks after removing the fitted modes
    for i,f in enumerate([7.538,7.652,6.866,6.75]):
        out['side'+str(i)]=np.linalg.norm(fit(waves(t,[f]),residual))*1e6
    return out
if __name__=='__main__':
    for sap in (False,True):
        with open('v548_'+('sap' if sap else 'pdc')+'.csv','w',newline='') as h:
            for s in rows:
                a=get(s,sap)
                if s==14:
                    w=csv.DictWriter(h,fieldnames=a)
                    w.writeheader()
                w.writerow(a)
                print(s,*['%.5f'%a[k] for k in ('p0','df0','err0','re0','im0','plantamp','rawratio','rawdim')],flush=True)
