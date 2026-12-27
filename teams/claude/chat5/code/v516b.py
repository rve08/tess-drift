import sys;sys.path.insert(0,'code')
from v516 import *
from scipy.optimize import least_squares
T0=5.010303667;KIND=sys.argv[1] if len(sys.argv)>1 else 'f'
R=load(KIND);HW={'p':.024,'s':.0235};C0={'p':0.,'s':.6225};WIN={'p':.05,'s':.05}
def seg(t,y,ty):
    x=((t-T0)/P-C0[ty]+.5)%1-.5;k=np.abs(x)<WIN[ty];return x[k]*P*24,y[k],np.round((t[k]-T0)/P-C0[ty]).astype(int)      # hours from the nominal middle
def template(ty,D):
    """average shape (smooth, 5-minute bins) with every sector shifted by its own delay D (hours)"""
    X,Y=[],[]
    for s,t,y,c in R:
        x,v,n=seg(t,y,ty)
        for e in np.unique(n):
            k=n==e;o=k&(np.abs(x)>HW[ty]*P*24*1.05)
            if (k&(np.abs(x)<HW[ty]*P*24)).sum()<90 or o.sum()<60:continue
            q=np.polyfit(x[o],v[o],2);X.append(x[k]-D.get(s,0));Y.append(v[k]/np.polyval(q,x[k])-1)
    x,z=np.concatenate(X),np.concatenate(Y);b=np.arange(-WIN[ty]*P*24,WIN[ty]*P*24+.05,.1);i=np.digitize(x,b);g=np.array([np.median(z[i==j]) if (i==j).sum()>5 else 0. for j in range(1,len(b))]);c=(b[1:]+b[:-1])/2;g[np.abs(c)>HW[ty]*P*24*1.12]=0;return c,g
def measure(ty,tp,deg,part=None,per='sector'):
    c,g=tp;out=[]
    for s,t,y,cr in R:
        x,v,n=seg(t,y,ty);groups=[(s,np.unique(n))] if per=='sector' else [(e,[e]) for e in np.unique(n)]
        for lab,es in groups:
            xs,vs,bs=[],[],[]
            for e in es:
                k=n==e
                if (k&(np.abs(x)<HW[ty]*P*24)).sum()<90 or (k&(np.abs(x)>HW[ty]*P*24*1.05)).sum()<60:continue
                xs.append(x[k]);vs.append(v[k])
            if not xs:continue
            def res(q,full=False):
                r=[]
                for xx,vv in zip(xs,vs):
                    m=1+q[1]*np.interp(xx-q[0],c,g);A=np.stack([m*(xx/6)**j for j in range(deg+1)],1);z=np.linalg.lstsq(A,vv,rcond=None)[0];d=vv-A@z
                    if part is not None:d=d[(xx<0) if part=='in' else (xx>=0)]
                    r.append(d)
                return np.concatenate(r)
            sg=1.4826*np.median(np.abs(res([0,1.])));f=least_squares(lambda q:res(q)/sg,[0.,1.],loss='soft_l1');J=f.jac;Cv=np.linalg.inv(J.T@J);tm=np.concatenate([t[(np.round((t-T0)/P-C0[ty]).astype(int)==e)&(np.abs(((t-T0)/P-C0[ty]+.5)%1-.5)<.02)] for e in es]).mean();out.append((lab,tm,f.x[0]*3600,np.sqrt(Cv[0,0])*3600,f.x[1],np.sqrt(Cv[1,1])))
    return np.array(out)
if __name__=='__main__':
    res={}
    for ty in 'ps':
        D={}
        for it in range(4):tp=template(ty,D);m=measure(ty,tp,2);D={int(a[0]):a[2]/3600 for a in m}
        res[ty]=tp
        print({'p':'MAIN','s':'SECOND'}[ty],'eclipse; sector, date, late by (s) with flat / straight / curved baseline, depth against average')
        M=[measure(ty,tp,d) for d in(0,1,2)];tr=[np.polyfit((a[:,1]-2700)/365.25,a[:,2],1,w=1/np.hypot(a[:,3],2)) for a in M]
        for r0,r1,r2 in zip(*M):print('  s%d %.0f  %7.1f %7.1f %7.1f +- %.1f   depth %.3f +- %.3f'%(r0[0],r0[1],r0[2],r1[2],r2[2],r2[3],r2[4],r2[5]))
        print('   slope (s per year): flat %.1f, straight %.1f, curved %.1f; scatter around the line (curved) %.1f s'%(tr[0][0],tr[1][0],tr[2][0],np.std(M[2][:,2]-np.polyval(tr[2],(M[2][:,1]-2700)/365.25),ddof=2)))
        I,E=measure(ty,tp,2,'in'),measure(ty,tp,2,'out');ti,te=[np.polyfit((a[:,1]-2700)/365.25,a[:,2],1,w=1/np.hypot(a[:,3],5)) for a in(I,E)];print('   first half',I[:,2].round(0),'slope %.1f'%ti[0]);print('   second half',E[:,2].round(0),'slope %.1f'%te[0])
    np.savez('out/v516_tpl.npz',pc=res['p'][0],pg=res['p'][1],sc=res['s'][0],sg=res['s'][1])
