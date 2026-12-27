from lens_vet import *
from scipy.ndimage import gaussian_filter1d
def empir(r,ap,sec,j,Z,item):
    tic=r['tic'];s=r['source_id']
    p,ep,w=props(s)
    zz=next((v for v in Z if int(v['ap'])==ap and int(v['sec'])==sec and int(v['dip'])==j),None)
    if zz is None:return
    q=next((v for v in curves(source(item),sec,item[2],True) if v[0]==ap),None)
    if q is None:return
    _,_,t,y,c=q
    t0=ep[j]+float(zz['dt'])/1440
    x=((t-t0+p/2)%p)-p/2
    W=float(zz['width'])/1440
    # local linear continuum per eclipse using both shoulders
    u=x/W;v=np.rint((t-t0)/p);xx=[];yy=[]
    for n in np.unique(v):
        a=(v==n)&(abs(u)<min(1.7,.215*p/W))
        k=a&(abs(u)>1.05)
        if sum(k&(u>0))<2 or sum(k&(u<0))<2:continue
        slope,base=np.polyfit(u[k],y[k],1)
        xx.extend(u[a]);yy.extend(1-y[a]/(base+slope*u[a]))
    xx=np.array(xx);yy=np.array(yy)
    if not len(xx):return
    dep=np.median(yy[abs(xx)<.08])
    cross=[]
    for sign in [-1,1]:
        k=abs(xx*sign-.5)<.115
        if sum(k)<3:return
        m,b=np.polyfit(sign*xx[k],yy[k],1)
        if m>=0:return
        cross.append((dep/2-b)/m)
    return sum(cross)*W*1440
rows=[]
for r in csv.DictReader(open(L/'observed.csv')):
    if r['tic'] not in ['303874203','227590969','11470093']:continue
    Z=list(csv.DictReader(open(V/(r['tic']+'.csv'))))
    for item in options(r):
        for ap in [0,1]:
            for j in [0,1]:
                v=empir(r,ap,item[1],j,Z,item)
                if v:rows.append(dict(tic=r['tic'],ap=ap,dip=j,sec=item[1],width=v))
    for ap in [0,1]:
        for j in [0,1]:
            sel=[a for a in rows if a['tic']==r['tic'] and a['ap']==ap and a['dip']==j]
            print(r['tic'],ap,j,[(a['sec'],round(a['width'],1)) for a in sel],flush=True)
save('length_crossings.csv',rows)
