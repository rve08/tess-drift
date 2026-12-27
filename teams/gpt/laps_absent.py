from laps_early import *
from laps_time import shape
def search(t,y,mid,w,g,c):
    use=abs(t-mid)<.21
    z=(t[use]-mid)/w
    if sum(abs(z)<.8)<.65*w/c or min(sum((z*q>1.5)&(z*q<3.6)) for q in (-1,1))<.5*w/c:return None
    h=shape(z,g)
    X=np.c_[np.ones(len(z)),z,z*z,-h]
    A=np.linalg.pinv(X)
    b=A@(y[use]-1)
    r=(y[use]-1)-X@b
    u=A[-1]*r
    j=np.floor(z*w/.02).astype(int)
    se=max(np.linalg.norm(np.bincount(j-j.min(),weights=u)),np.linalg.norm(A[-1])*mad(r))
    return b[-1],se
def run():
    tic=ids[1]
    result=[]
    for key in pick(tic):
        if key[1]<65:continue
        for raw in (False,True):
            t,y,c=curve(key,raw)
            for pair in 'AB':
                a=get(tic,pair)
                p=a.period+a.coef[-1]/D
                ep=a.t.mean()+a.coef[:2]/D
                w=.04 if pair=='A' else .05
                depth=[]
                for b in ep:
                    for n in range(round((t.min()-b)/p),1+round((t.max()-b)/p)):
                        mid=b+n*p
                        item=search(t,y,mid,w,2.1,c)
                        if item:
                            depth.append(item)
                            result.append(dict(tic=tic,pair=pair,sector=key[1],raw=raw,btjd=mid,depth=item[0],error=item[1]))
                if depth:
                    h,s=np.array(depth).T
                    print(key[1],pair,raw,len(h),np.round([np.mean(h)*1000,max(h)*1000,np.median(s)*1000,np.max(h+3*s)*1000],3))
            if not raw:
                hits=[search(t,y,b,.045,2.1,c) for b in np.arange(t.min(),t.max(),.012)]
                print('blind max depth',np.max([a[0] for a in hits if a]))
    save('laps_missing.csv',result)
if __name__=='__main__':run()
