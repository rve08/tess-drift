# TIC 255921197: eclipse times, depth and half width per sector with own code (one shared trapezoid-like template, SAP and PDCSAP), then Gaia's published orbit against the delays
import sys; sys.path[:0]=['/home/claude/work/sp','/home/claude/work/ms']; import numpy as np,glob,re,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from scipy.optimize import least_squares; from split import outer
P=.8892865; TIC=255921197
def sh(x,d,w,g): return 1-d*(np.exp(-np.abs(x/w)**g))  # flexible bell: depth, half width, squareness
def load(col):
    o=[]
    for f in sorted(glob.glob(f'lc/{TIC}_*.fits'),key=lambda x:int(re.search(r'_(\d+)\.f',x)[1])):
        h=fits.open(f); d=h[1].data; q=(d['QUALITY']==0)&np.isfinite(d[col])&np.isfinite(d['TIME']); o.append((int(re.search(r'_(\d+)\.f',f)[1]),d['TIME'][q].astype(float),d[col][q].astype(float)/np.nanmedian(d[col][q]),h[1].header.get('CROWDSAP')))
    return o
def ecl(L,T0,g=None):
    R=[]
    for s,t,y,cr in L:
        n=np.round((t-T0)/P); E=[]
        for k in np.unique(n):
            x=t-T0-k*P; m=(n==k)&(np.abs(x)<.16)
            if m.sum()<150 or (np.abs(x[m])<.03).sum()<30 or (x[m]<-.11).sum()<20 or (x[m]>.11).sum()<20: continue
            def r(p): z=sh(x[m]-p[0],p[1],p[2],G); A=np.vander(x[m],3)*z[:,None]; c,*_=np.linalg.lstsq(A,y[m],rcond=None); return (y[m]-A@c)*1e3
            q=least_squares(r,[0,.037,.045],loss='soft_l1',x_scale=[.002,.003,.003]).x; E.append((k,*q))
        E=np.array(E); 
        if len(E)<4: continue
        md=lambda a:(np.median(a),1.4826*np.median(np.abs(a-np.median(a)))*1.25/np.sqrt(len(a))); R.append((s,T0+np.median(E[:,0])*P,*md(E[:,1]*86400),*md(E[:,2]*100),*md(E[:,3]*24),len(E),cr))
    return np.array(R,float)
if __name__=='__main__':
    G=3.; L=load('PDCSAP_FLUX'); s,t,y,_=L[0]; b=((t/P)%1*400).astype(int); T0=(np.argmin([np.median(y[b==k]) for k in range(400)])+.5)/400*P; T0+=np.round(1900/P)*P
    # squareness from the stacked shape
    best=[]
    for G in (2,2.5,3,3.5,4,5): x=((t-T0+P/2)%P)-P/2; m=np.abs(x)<.16; rr=least_squares(lambda p:(y[m]-p[4]*sh(x[m]-p[0],p[1],p[2],G)-p[3]*x[m]**2)*1e3,[0,.037,.045,0,1]); best.append((rr.cost,G))
    G=min(best)[1]; print('squareness',G)
    for col in ('PDCSAP_FLUX','SAP_FLUX'):
        R=ecl(load(col),T0); np.save(f'tip_{col[:3]}.npy',R); print(col); print('sector btjd late(s) err depth% err halfwidth(h) err n crowd\n',np.array2string(R,precision=4,suppress_small=True,max_line_width=160))
        x=(R[:,1]-2750)/365.25
        for nm,i in (('depth %',4),('half width h',6)):
            w=1/np.hypot(R[:,i+1],R[:,i]*(.004 if i==4 else .0015)); A=np.c_[np.ones(len(x)),x]; c,*_=np.linalg.lstsq(A*w[:,None],R[:,i]*w,rcond=None); C=np.linalg.inv((A*w[:,None]).T@(A*w[:,None])); r=(R[:,i]-A@c)*w; k=max(1,(r@r)/(len(x)-2)); print('  ',nm,'at 2750: %.4f, per year %+.4f +- %.4f (%.1f sigma), chi2 %.1f/%d; per cent per year %+.2f'%(c[0],c[1],np.sqrt(C[1,1]*k),c[1]/np.sqrt(C[1,1]*k),r@r,len(x)-2,100*c[1]/c[0]))
    R=np.load('tip_PDC.npy'); t,y,e=R[:,1],R[:,2],np.hypot(R[:,3],5); 
    def chi(q,full=False):
        L_=outer(t,*q)[1]; A=np.c_[np.ones(len(t)),(t-2750)/1000,L_]; c,*_=np.linalg.lstsq(A/e[:,None],y/e,rcond=None); r=(y-A@c)/e; return (r,c,np.linalg.inv((A/e[:,None]).T@(A/e[:,None]))) if full else r
    E0=936.875; g=(1047.0026,.37704,E0-312.947,np.radians(265.077)); 
    A=np.c_[np.ones(len(t)),(t-2750)/1000]; c=np.linalg.lstsq(A/e[:,None],y/e,rcond=None)[0]; print('no orbit chi2 %.0f (%d points)'%((((y-A@c)/e)**2).sum(),len(t)))
    for lab,dw in (('Gaia orbit',0),('Gaia orbit, w+180',np.pi)): r,c,C=chi((*g[:3],g[3]+dw),True); print(lab,'chi2 %.1f, delay size %.0f +- %.0f s'%(r@r,c[2],C[2,2]**.5))
    B=[]
    for P0 in range(500,2600,50):
        for tp in np.linspace(0,.875,8):
            for w0 in (0,1.5,3,4.6): z=least_squares(lambda q:chi((q[0],np.clip(q[1],0,.9),q[2],q[3])),[P0,.3,2300+tp*P0,w0],x_scale=[30,.1,50,.3],bounds=([400,0,-9e3,-20],[4000,.9,9e3,20]),max_nfev=60); B.append((2*z.cost,*z.x))
    B=np.array(sorted(B,key=lambda b:b[0])); print('eclipse times alone, best orbits (chi2 P e Tp w):\n',np.round(B[:1],3)); 
    for lo,hi in ((400,900),(900,1000),(1000,1100),(1100,1300),(1300,4000)): m=(B[:,1]>=lo)&(B[:,1]<hi); print('   period',lo,hi,'best chi2 %.1f at %.0f e %.2f'%tuple(B[m][0][:3]) if m.any() else '')
