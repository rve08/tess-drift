"""Small Roche-lobe/overcontact binary light-curve model written for 66-ds2-a.

Not a black-box fit: equipotential shape of two synchronous Roche lobes or a
single connected overcontact envelope, gravity darkening, linear limb darkening.
Coordinates: separation a=1; M1=1 at x=0, M2=q at x=1.
Potential: Omega = 1/r1 + q/r2 + 0.5*((x-xcm)^2 + y^2), xcm=q/(1+q).
"""
from __future__ import annotations
import numpy as np
from scipy.optimize import brentq

def potential(pos, q):
    x, y, z = pos[...,0], pos[...,1], pos[...,2]
    xcm = q/(1+q)
    r1 = np.sqrt(x*x+y*y+z*z)
    r2 = np.sqrt((x-1)**2+y*y+z*z)
    return 1/np.maximum(r1,1e-12) + q/np.maximum(r2,1e-12) + 0.5*((x-xcm)**2+y*y)

def gravity_vector(pos, q):
    x, y, z = pos[...,0], pos[...,1], pos[...,2]
    xcm = q/(1+q)
    r1 = np.sqrt(x*x+y*y+z*z); r2 = np.sqrt((x-1)**2+y*y+z*z)
    gx = -x/r1**3 - q*(x-1)/r2**3 + (x-xcm)
    gy = -y/r1**3 - q*y/r2**3 + y
    gz = -z/r1**3 - q*z/r2**3
    return np.stack([gx,gy,gz],axis=-1)

def gravity(pos, q):
    g=gravity_vector(pos,q)
    return np.linalg.norm(g,axis=-1)

def critical(q):
    def domega(x):
        return -1/x**2 + q/(1-x)**2 + (x-q/(1+q))
    # L1 is the root between the two stars
    xs = np.linspace(0.02,0.98,900)
    vals = domega(xs)
    inds=np.where(np.sign(vals[:-1])!=np.sign(vals[1:]))[0]
    # choose the root nearest the mass ratio expectation
    x0=float(xs[inds[0]])
    x1=float(xs[inds[0]+1])
    xL=brentq(domega,x0,x1)
    return float(potential(np.array([xL,0.,0.]),q)), xL

def _surface_common(q, Omega, nt=26, np_=48, rmax=2.2):
    """Outer connected equipotential (Omega below critical), star-shaped from CM."""
    xcm=q/(1+q)
    th=(np.arange(1,nt))*np.pi/nt
    ph=(np.arange(np_)+0.25)*2*np.pi/np_  # avoid exactly grazing the x-axis at phi=0
    TH,PH=np.meshgrid(th,ph,indexing='ij')
    nx=np.sin(TH)*np.cos(PH); ny=np.sin(TH)*np.sin(PH); nz=np.cos(TH)
    nd=np.stack([nx.ravel(),ny.ravel(),nz.ravel()],axis=1)
    # Include both poles as individual points
    dirs=np.vstack([[0,0,1.],nd,[0,0,-1.]])
    N=len(dirs)
    r=np.linspace(0,rmax,700)
    pos=np.empty((N,len(r),3))
    pos[:,:,0]=xcm+r[None,:]*dirs[:,0,None]
    pos[:,:,1]=r[None,:]*dirs[:,1,None]
    pos[:,:,2]=r[None,:]*dirs[:,2,None]
    val=potential(pos,q)
    # find first transition from >Omega to <=Omega
    below=val<=Omega
    # at r=0 should be above Omega
    idx=np.argmax(below,axis=1)  # 0 if never below; detect
    if np.any(~below.any(axis=1)):
        raise ValueError('common envelope: no inward crossing')
    # previous grid point must be >; if below already at first radius handle start
    idx=np.where(idx>0,idx,1)
    lo=r[idx-1]; hi=r[idx]
    for _ in range(42):
        mid=0.5*(lo+hi)
        p=pos[:,idx,:] # not relevant
        p=np.empty((N,3))
        p[:,0]=xcm+mid*dirs[:,0]; p[:,1]=mid*dirs[:,1]; p[:,2]=mid*dirs[:,2]
        vv=potential(p,q)
        # binary solve
        mask=vv>Omega
        lo=np.where(mask,mid,lo); hi=np.where(mask,hi,mid)
    rr=0.5*(lo+hi)
    verts=np.empty((N,3))
    verts[:,0]=xcm+rr*dirs[:,0]; verts[:,1]=rr*dirs[:,1]; verts[:,2]=rr*dirs[:,2]
    # ring vertices are flattened row-major; pole indices 0 and N-1
    faces=[]
    def vid(j,k): return 1+j*np_+(k%np_)
    for k in range(np_):
        faces.append((0,vid(0,k),vid(0,k+1)))
    for j in range(nt-2):
        for k in range(np_):
            a=vid(j,k); b=vid(j,k+1); c=vid(j+1,k); d=vid(j+1,k+1)
            faces.append((a,c,b)); faces.append((b,c,d))
    for k in range(np_):
        faces.append((N-1,vid(nt-2,k+1),vid(nt-2,k)))
    return verts,np.asarray(faces,int)

def _surface_lobe(q, Omega, star=1, nt=24, np_=44, rmax=1.3):
    O=np.array([0.,0.,0.]) if star==1 else np.array([1.,0.,0.])
    th=(np.arange(1,nt))*np.pi/nt
    ph=(np.arange(np_)+0.37)*2*np.pi/np_
    TH,PH=np.meshgrid(th,ph,indexing='ij')
    dirs=np.vstack([[0,0,1.],np.stack([np.sin(TH)*np.cos(PH),np.sin(TH)*np.sin(PH),np.cos(TH)],axis=2).reshape(-1,3),[0,0,-1.]])
    N=len(dirs)
    r=np.linspace(0.001,rmax,1200)
    pos=O[None,None,:]+r[None,:,None]*dirs[:,None,:]
    val=potential(pos,q)
    below=val<=Omega
    if np.any(~below.any(axis=1)):
        raise ValueError(f'no crossing lobe q={q} Omega={Omega}')
    idx=np.argmax(below,axis=1)
    idx=np.where(idx>0,idx,1)
    lo=r[idx-1]; hi=r[idx]
    for _ in range(40):
        mid=0.5*(lo+hi)
        vv=potential(O+mid[:,None]*dirs,q)
        mask=vv>Omega
        lo=np.where(mask,mid,lo); hi=np.where(mask,hi,mid)
    rr=0.5*(lo+hi)
    verts=O+rr[:,None]*dirs
    faces=[]
    def vid(j,k): return 1+j*np_+(k%np_)
    for k in range(np_): faces.append((0,vid(0,k),vid(0,k+1)))
    for j in range(nt-2):
        for k in range(np_):
            a=vid(j,k); b=vid(j,k+1); c=vid(j+1,k); d=vid(j+1,k+1)
            faces.append((a,c,b)); faces.append((b,c,d))
    for k in range(np_): faces.append((N-1,vid(nt-2,k+1),vid(nt-2,k)))
    return verts,np.asarray(faces,int)

def make_mesh(q, delta, nt=26, np_=48):
    """delta=Omega_critical-Omega. >0 overcontact, <0 detached inside Roche lobes."""
    oc,xL=critical(q)
    if delta>0.001:
        # The connected envelope is star-shaped from the primary's centre even
        # though it is not star-shaped from the barycentre. Trace rays outward
        # from star 1 until the first crossing of Omega=Omega_critical-delta.
        v,f=_surface_lobe(q,oc-delta,1,nt,np_,rmax=2.0)
        return v,f,oc,xL,True
    v1,f1=_surface_lobe(q,oc-delta,1,nt,max(24,int(np_*0.9)))
    v2,f2=_surface_lobe(q,oc-delta,2,nt,max(24,int(np_*0.9)))
    f2=f2+len(v1)
    return np.vstack([v1,v2]),np.vstack([f1,f2]),oc,xL,False

def face_props(verts, faces, q, beta_gd=0.08):
    p0=verts[faces[:,0]]; p1=verts[faces[:,1]]; p2=verts[faces[:,2]]
    n=np.cross(p1-p0,p2-p0)
    area=0.5*np.linalg.norm(n,axis=1)
    cent=(p0+p1+p2)/3
    # continuous outward normal
    ga=-gravity_vector(cent,q)
    # check orientation; reverse if needed
    good=np.sum(n*ga,axis=1)>=0
    n=np.where(good[:,None],n,-n)
    norm=np.linalg.norm(n,axis=1)
    unit=n/np.maximum(norm[:,None],1e-30)
    g=gravity(cent,q)
    # gravity darkening: local flux proportional g^(4 beta), area included
    w=area*(g/np.median(g))**(4*beta_gd)
    return cent,unit,w,g,area

def curve_mesh(verts, faces, q, incl_deg, phases=None, u_ld=0.55, beta_gd=0.08, return_info=False, delta=0.0):
    cent,unit,w,g,area=face_props(verts,faces,q,beta_gd)
    if phases is None:
        phases=np.linspace(0,1,257)
    sin_i=np.sin(np.radians(incl_deg)); cos_i=np.cos(np.radians(incl_deg))
    flux=np.empty(len(phases))
    # For detached Roche lobes, approximate each star by the bounding triaxial
    # ellipsoid of its surface vertices and remove rays blocked by the partner.
    det=(delta<=0.001 and len(verts)%2==0)
    if det:
        n1=len(verts)//2
        v1=verts[:n1]; v2=verts[n1:]
        star=np.where(faces[:,0]<n1,0,1)
        ell=[]
        for vv,ss in ((v1,0),(v2,1)):
            lo=vv.min(0); hi=vv.max(0); cen=0.5*(lo+hi); ax=np.maximum(0.5*(hi-lo),1e-4)
            ell.append((cen,1/ax**2))
    for j,phi in enumerate(phases):
        a=2*np.pi*phi
        obs=np.array([sin_i*np.cos(a),sin_i*np.sin(a),cos_i])
        mu=unit@obs
        vis=mu>0
        if det:
            blocked=np.zeros(len(cent),bool)
            for ss in (0,1):
                # rays from this star see the other ellipsoid
                cen,invax2=ell[1-ss]
                use=vis & (star==ss)
                if not np.any(use): continue
                pr=cent[use]-cen
                aa=np.sum(invax2*obs*obs)
                bb=np.sum(invax2*pr*obs,axis=1)
                cc=np.sum(invax2*pr*pr,axis=1)-1
                disc=bb*bb-aa*cc
                texit=(-bb+np.sqrt(np.maximum(disc,0)))/aa
                blocked[use]=(disc>0)&(texit>1e-5)
            vis &= ~blocked
        m=np.maximum(mu[vis],0)
        flux[j]=np.sum(w[vis]*(1-u_ld*(1-m))*m)
    # account full phase average if subset not full
    # evenly sampled one-cycle grid including both endpoints
    uniform=(len(phases)>=65 and abs(phases[0])<1e-12 and abs(phases[-1]-1)<1e-12 and
             np.allclose(np.diff(phases),phases[1]-phases[0]))
    if uniform:
        mean=flux[:-1].mean()
    else:
        fs=[]
        for phi in allf[:-1]:
            a=2*np.pi*phi; obs=np.array([sin_i*np.cos(a),sin_i*np.sin(a),cos_i])
            mu=unit@obs; vis=mu>0
            if det:
                blocked=np.zeros(len(cent),bool)
                for ss in (0,1):
                    cen,invax2=ell[1-ss]
                    use=vis & (star==ss)
                    if not np.any(use): continue
                    pr=cent[use]-cen
                    aa=np.sum(invax2*obs*obs); bb=np.sum(invax2*pr*obs,axis=1); cc=np.sum(invax2*pr*pr,axis=1)-1
                    disc=bb*bb-aa*cc; texit=(-bb+np.sqrt(np.maximum(disc,0)))/aa
                    blocked[use]=(disc>0)&(texit>1e-5)
                vis &= ~blocked
            m=np.maximum(mu[vis],0)
            fs.append(np.sum(w[vis]*(1-u_ld*(1-m))*m))
        mean=np.mean(fs)
    S=flux/mean
    if return_info:
        return S,dict(nfaces=len(faces),g_min=float(g.min()),g_max=float(g.max()),area=float(area.sum()))
    return S

if __name__=='__main__':
    for q in [0.3,0.5,0.7,0.85,1.0]:
        oc,xl=critical(q)
        print('q',q,'OmegaL1',oc,'xL1',xl)
        for delta in [-0.05,0.001,0.03,0.08]:
            v,f,oc,xl,com=make_mesh(q,delta,nt=24,np_=40)
            S,inf=curve_mesh(v,f,q,60,return_info=True)
            print(' delta',delta,'common',com,'faces',len(f),'ptp%',round(100*(S.max()-S.min()),2),'min',round(S.min(),4),'max',round(S.max(),4),'area',round(inf['area'],3))
        for inc in [40,58,70,80,90]:
            S=curve_mesh(v,f,q,inc)
            print('   inc',inc,'ptp%',round(100*(S.max()-S.min()),2))
