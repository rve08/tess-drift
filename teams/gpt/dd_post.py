from dd_models import *
from scipy.optimize import least_squares
# opaque uniform edge-on cylinder, allow a thickness gradient via projected ellipse
# horizontal chord integration via stellar area CDF (smooth y integration)
def C(v):
    u=np.clip(v,-1,1)
    return u*np.sqrt(np.maximum(0,1-u*u))+np.arcsin(u)
def area(x,a,h,off,mix):
    # integrate area by slices in x, partition central region +/- 1.15
    r=1.15
    l=np.maximum(-r,-a-x)
    u=np.minimum(r,a-x)
    span=np.maximum(0,u-l)[:,None]
    s=span*(X+1)/2+l[:,None]
    z=h*(1-mix+mix*np.sqrt(np.maximum(0,1-((x[:,None]+s)/a)**2)))
    H=np.sqrt(np.maximum(0,r*r-s*s))
    return ((span/2)*np.maximum(0,np.minimum(H,z+off[:,None])-np.maximum(-H,off[:,None]-z)))@W/(np.pi*r*r)
j=abs(d)<25
idx=k[j].astype(int)
def loss(p,mix):
    dt,dp,level,a,h=p[:5]
    off=p[5:] if len(p)>6 else np.repeat(p[5],7)
    pred=np.full(len(y),level)
    pred[j]-=area(d[j]-dt-(idx-3)*dp,a,h,off[idx],mix)
    return (pred-y)/sig
for mix in [0,.5,1]:
    for events in [1,7]:
        start=np.array([.56,-.1,1,13,.5]+[.65]*events)
        lo=[-3,-1,.95,9,.1]+[0]*events
        hi=[3,1,1.05,16,2]+[3]*events
        fs=[]
        for a in [12,14.5]:
            for h0 in [.38,.6,1,1.5]:
                start[3:5]=[a,h0]
                start[5:]=h0+.15
                fs.append(least_squares(loss,start,args=(mix,),bounds=(lo,hi),diff_step=1e-4,max_nfev=150))
        g=min(fs,key=lambda f:f.cost)
        print(mix,events,2*g.cost+len(g.x)*np.log(len(y)),g.x.round(5))
# Vary plausible line-of-sight extinction in K, assume same temperature 3500 K for both very cool giants
for ak in [0,.18,.4]:
    MK=11.584-5*np.log10(100/.483792)-ak
    print('K',ak,MK,'flux relative Sun',10**(.4*(3.28-MK)))
print('giants K',((12.6818*3.806)**2+(5.4256*3.806)**2)*np.expm1(6661/5772)/np.expm1(6661/3500))
