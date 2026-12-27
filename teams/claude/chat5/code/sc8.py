# star (b) and (a): is the slide of the light centre real brightness, or luck? shuffle the brightness values between visits, joint fit, other branch of the light share
import sys;sys.path.insert(0,'code')
import numpy as np
src=open('code/sc7.py').read().split("b=K[0][1];S=[]")[0];exec(src)
best=np.load(f'out/sc7_{TIC}.npz')['best']
def two(F_):
    global F;F=F_;c=[]
    for rh in((best[5]-1),-(best[5]-1)):
        x=best.copy();x[5]=1+rh
        if rh<0:x[9]+=np.pi
        c.append(min(2*least_squares(full,y,x_scale=[.02,.05,.03,.2,.2,.05,.2,.3,.05,.5],max_nfev=40).cost for y in(x,)))
    return c
F0=F.copy();c=two(F0);print('third star bright %.1f, third star faint %.1f'%tuple(c));k=np.where(m.k)[0];rng=np.random.default_rng(4);G=[];ff=np.ones(len(F0));cf=two(ff);print('constant brightness: %.1f %.1f'%tuple(cf))
f3=np.sort(F0[k]);print('faintest visits',f3[:8].round(4),'scatter %.4f'%(1.48*np.median(abs(f3-np.median(f3)))))
for j in range(100):
    x=F0.copy();x[k]=F0[rng.permutation(k)];z=two(x);G.append(z)
G=np.array(G);print('difference faint minus bright: real %.1f; shuffled median %.1f, range %.1f to %.1f; |shuffled|>=|real| %d of 100'%(c[1]-c[0],np.median(G[:,1]-G[:,0]),(G[:,1]-G[:,0]).min(),(G[:,1]-G[:,0]).max(),(abs(G[:,1]-G[:,0])>=abs(c[1]-c[0])).sum()))
