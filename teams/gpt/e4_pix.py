from e4_data import *
from scipy.spatial import cKDTree
def test(i,j,x,h):
 t,m,R,dx,dy,bg=get(i,D/f'{T[i]}_{j}.zip')
 p=pin[i];sel=abs(t-x)<h;off=(abs(t-x)>max(h*1.6,.6))&(abs(t-x)<max(6,3*p))
 if not sel.any() or sum(off)<10:return
 def phi(z):
    a=2*np.pi*z/p;return np.c_[np.sin(a),np.cos(a)]
 k=cKDTree(phi(t[off])).query(phi(t[sel]),k=min(5,max(1,int(sum(off)*.012))))[1]
 a=m[off][k]
 model=np.median(a,axis=1) if a.ndim==4 else a
 diff=model-m[sel]
 # linear interpolation for steep binary profiles
 for n,u in enumerate(t[sel]):
    phase=(t[off]-u+p/2)%p-p/2
    if np.min(phase)<0<np.max(phase):
        l=np.where(phase<0)[0];r=np.where(phase>0)[0]
        l=l[phase[l].argmax()];r=r[phase[r].argmin()]
        diff[n]=(m[off][l]*phase[r]-m[off][r]*phase[l])/(phase[r]-phase[l])-m[sel][n]
 im=np.median(diff,axis=0);w=np.maximum(im-2*mad(im[R>3]),0)*(R<2.8)
 print(i,j,x,round(float(h),2),sum(sel),np.round([im[R<1.4].sum()/np.median(m[:,R<1.4].sum(axis=1)),(dx*w).sum()/w.sum(),(dy*w).sum()/w.sum(),R.flat[im.argmax()],im.max()/mad(im[R>3]),np.median(bg[sel])-np.median(bg[off])],4))
 np.save(D/f'im{i}_{j}_{int(x)}',im)
if __name__=='__main__':
 for q in [(0,81,3525.50,.09),(1,8,1530.3,.32),(1,8,1535,.15),(1,9,1557,.12),(1,35,2260.57,.35),(1,36,2303.47,.35),(1,62,2990.7,.35),(1,63,3033.73,.35),(2,39,2372.25,.1),(2,65,3089.77,.12),(2,100,4093.4,.15),(3,88,3692.01,.22)]:test(*q)
