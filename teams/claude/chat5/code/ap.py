# Gaia DR4 positions per visit against outer orbits from the gravity models. Rule: RULE_tilted_orbits.md
import csv,sys;sys.path.insert(0,'code')
import numpy as np
csv.field_size_limit(10**9)
def arr(s):return [x.strip() for x in s.strip().strip('()[]{}"').split(',')]
def load(sid):
    """one mean along-scan position per visit: t (BTJD), sin psi, cos psi, parallax factor, w (mas), error of the mean, flags"""
    V=[]
    for r in csv.DictReader(open(f'/root/work/astro/{sid}.csv')):
        if not r['parallax_factor_al'].strip():continue
        t,psi,w,e,u=(arr(r[k]) for k in('obs_time_tcb','scan_pos_angle','centroid_pos_al','centroid_pos_error_al','used_by_agis_al'))
        k=[i for i in range(1,len(t)) if u[i].lower()=='true' and w[i].lower() not in('nan','null','') and e[i].lower() not in('nan','null','')]
        if len(k)<3:continue
        x=np.array([float(w[i]) for i in k]);m=np.median(x);g=abs(x-m)<5*max(.05,1.4826*np.median(abs(x-m)));n=g.sum()
        a=np.radians(np.mean([float(psi[i]) for i in k]));V.append((np.mean([int(t[i]) for i in k])/86400e9-1802.5+float(r['obs_time_bary_corr'])/86400e9,np.sin(a),np.cos(a),float(r['parallax_factor_al']),x[g].mean(),max(x[g].std(ddof=1)/np.sqrt(n),.02) if n>2 else .2,r['multipeak'].lower()[:1]=='t',r['blended'].lower()[:1]=='t'))
    V=np.array(sorted(V),float);return V
def kep(t,P,e,Tp):
    M=((t-Tp)/P)%1*2*np.pi;E=M+e*np.sin(M)
    for _ in range(60):
        d=(E-e*np.sin(E)-M)/(1-e*np.cos(E));E-=d
        if np.max(np.abs(d))<1e-11:break
    return np.cos(E)-e,np.sqrt(1-e*e)*np.sin(E)
class Pos:
    def __init__(s,V,floor=None,deg=5):
        s.V=V;s.t,s.s,s.c,s.pf,s.w,s.e=V[:,:6].T;s.yr=(s.t-900)/365.25;s.keep=np.ones(len(V),bool);s.base=np.c_[s.s,s.c,s.pf,s.yr*s.s,s.yr*s.c]
        F=np.c_[s.base,*[s.yr**k*f for k in range(2,deg+1) for f in(s.s,s.c)]]
        # noise floor and 5-sigma clip from a flexible smooth path (polynomial of degree 5), so no orbit is assumed
        for it in range(6):
            k=s.keep;fl=0. if floor is None else floor
            if floor is None:
                lo,hi=0.,5.
                for _ in range(50):
                    fl=(lo+hi)/2;W=1/np.hypot(s.e,fl);q=np.linalg.lstsq(F[k]*W[k,None],s.w[k]*W[k],rcond=None)[0];c=((s.w[k]-F[k]@q)*W[k]);x=(c**2).sum()/(k.sum()-F.shape[1])
                    if x>1:lo=fl
                    else:hi=fl
            W=1/np.hypot(s.e,fl);q=np.linalg.lstsq(F[k]*W[k,None],s.w[k]*W[k],rcond=None)[0];z=(s.w-F@q)*W;new=abs(z)<5
            if (new==k).all():break
            s.keep=new
        s.floor=fl;s.W=W*s.keep;s.chi_poly=(z[s.keep]**2).sum();s.npoly=F.shape[1];s.Q=np.linalg.qr(s.base*s.W[:,None])[0];y=s.w*s.W;s.y=y-s.Q@(s.Q.T@y);s.chi_line=(s.y**2).sum();s.n=int(s.keep.sum())
    def pr(s,H):
        H=H*s.W[:,None];return H-s.Q@(s.Q.T@H)
    def poly(s,deg):
        H=s.pr(np.c_[tuple(s.yr**k*f for k in range(2,deg+1) for f in(s.s,s.c))]);q=np.linalg.lstsq(H,s.y,rcond=None)[0];return ((s.y-H@q)**2).sum()
    def free(s,P,e,Tp):
        """shape and timing given, any angle and size: 4 free numbers"""
        X,Y=kep(s.t,P,e,Tp);H=s.pr(np.c_[X*s.c,X*s.s,Y*s.c,Y*s.s]);q=np.linalg.lstsq(H,s.y,rcond=None)[0];return ((s.y-H@q)**2).sum(),q
    def tied(s,P,e,Tp,w,i):
        """angle w and tilt i given as well: only size and direction on the sky are free. w, i may be arrays: returns chi2 and size for each"""
        X,Y=kep(s.t,P,e,Tp);H=s.pr(np.c_[X*s.c,X*s.s,Y*s.c,Y*s.s]);G=H.T@H;b=H.T@s.y;w=np.atleast_1d(w);i=np.atleast_1d(i);cw,sw,ci=np.cos(w),np.sin(w),np.cos(i)
        # north = a cosO*(X cw - Y sw) - a sinO*ci*(X sw + Y cw); east = a sinO*(X cw - Y sw) + a cosO*ci*(X sw + Y cw)
        u=np.stack([cw,ci*sw,-sw,ci*cw],1);v=np.stack([-ci*sw,cw,-ci*cw,-sw],1)
        A=np.einsum('ij,jk,ik->i',u,G,u);B=np.einsum('ij,jk,ik->i',u,G,v);D=np.einsum('ij,jk,ik->i',v,G,v);p=u@b;r=v@b;det=A*D-B*B;x=(D*p-B*r)/det;y=(A*r-B*p)/det;return s.chi_line-(x*p+y*r),np.hypot(x,y),np.degrees(np.arctan2(y,x))
    def plx(s,P,e,Tp,w,i):
        X,Y=kep(s.t,P,e,Tp);cw,sw,ci=np.cos(w),np.sin(w),np.cos(i);u=X*cw-Y*sw;v=ci*(X*sw+Y*cw);M=np.c_[s.base,u*s.c+v*s.s,-v*s.c+u*s.s]*s.W[:,None];q,*_=np.linalg.lstsq(M,s.w*s.W,rcond=None);C=np.linalg.inv(M.T@M);return q,np.sqrt(np.diag(C))
def TI(q):
    A,B,F,G=q;p=(A*A+B*B+F*F+G*G)/2;d=A*G-B*F;a=np.sqrt(p+np.sqrt(max(0,(p-d)*(p+d))));wp,wm=np.arctan2(B-F,A+G),np.arctan2(-B-F,A-G);return a,np.degrees(np.arccos(np.clip(d/a**2,-1,1))),np.degrees((wp+wm)/2)%180,np.degrees((wp-wm)/2)%180
if __name__=='__main__':
    import glob
    # check of the geometry with a made-up orbit, then the noise in quiet stars
    rng=np.random.default_rng(0)
    for f in sorted(glob.glob('/root/work/astro/*.csv')):
        sid=f.split('/')[-1][:-4]
        if sid in('5482799600458794624','5265856885329446400','4658630187093313664'):continue
        V=load(sid);p=Pos(V);print(sid,'visits',len(V),'kept',p.n,'span %.0f-%.0f'%(p.t.min(),p.t.max()),'median err %.3f floor %.3f mas'%(np.median(p.e),p.floor),'line chi2 %.0f for %d'%(p.chi_line,p.n-5),'degree 3 %.0f'%p.poly(3),'multipeak %d blended %d'%(V[:,6].sum(),V[:,7].sum()),end=' | ')
        P,e,Tp,w,i,a,O=2650.,.15,1500.,2.0,1.4,1.0,.7;X,Y=kep(p.t,P,e,Tp);u=a*(X*np.cos(w)-Y*np.sin(w));v=a*np.cos(i)*(X*np.sin(w)+Y*np.cos(w));No=u*np.cos(O)-v*np.sin(O);Ea=u*np.sin(O)+v*np.cos(O);V2=V.copy();V2[:,4]+=No*p.c+Ea*p.s;q=Pos(V2);c,qq=q.free(P,e,Tp);ct,aa,OO=q.tied(P,e,Tp,w,i);print('planted a 1.0 i 80.2 w 114.6 O 40.1 ->',np.round(TI(qq),2),'tied chi2-free %.1f a %.2f O %.1f'%(ct[0]-c,aa[0],OO[0]))
