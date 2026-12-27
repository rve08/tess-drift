from four_data import *
from scipy.interpolate import PchipInterpolator
period=3.72044
epochs=[1603.37,1601.51]
def curves():
    folder=Path('cache/tri')/tic
    if (folder/'obs.json').exists():
        paths=list(products(tic))
    else:paths=[((tic,int(f.name.split('_s00')[1][:2]),'qlp'),f,None) for f in folder.glob('*llc.fits')]
    for sec in sorted(set(k[1] for k,_,_ in paths)):
        for tag in ['spoc','ffi','qlp']:
            matches=[file for k,file,_ in paths if k[1:]==(sec,tag) and file.exists()]
            if matches:break
        else:continue
        d=fits.getdata(matches[0],1);t=d.TIME.astype(float)
        if tag=='qlp' and sec in [99,100,101]:
            from repair_qlp import corrected
            t=corrected(matches[0],sec,d)
        for ap,col in [('raw','SAP_FLUX'),('det',next(k for k in ['PDCSAP_FLUX','DET_FLUX','KSPSAP_FLUX'] if k in d.names))]:
            y=d[col].astype(float);ok=np.isfinite(t+y)&(d.QUALITY==0)&(y>0)
            yield sec,ap,t[ok],y[ok]/np.median(y[ok]),np.median(np.diff(t[ok]))
def func(x,w,h):
    return np.exp(-np.log(2)*abs(2*x/w)**h)
def fit(t,y,c,ep,j,template=None):
    k=abs(t-ep)<.56
    if sum(k)<24 or min(sum(k&(t<ep-.32)),sum(k&(t>ep+.32)))<3:return
    t=t[k]-ep;y=y[k]
    if min(sum(abs(t-q)<.055) for q in [.15,-.15])<2:return
    y/=np.median(y[abs(t)>.32])
    sig=max(.00025,mad(np.diff(y))*.707)
    tt=t[:,None]+c*np.linspace(-.45,.45,10)
    def res(q):
        z,w,h,d,a,b,m=q
        v=func(tt-z,w,h) if template is None else template((tt-z)*.30/w)*(1+h*((tt-z)/.3)**2)
        return a+b*t+m*t*t-d*v.mean(axis=1)-y
    start=[0,.30,2 if template is None else 0,.54 if not j else .04,1,0,0]
    f=least_squares(res,start,bounds=([-.10,.12,1.3 if template is None else -.4,.002,.7,-.3,-.6],[.10,.5,6 if template is None else .4,.85,1.3,.3,.6]),loss='soft_l1',f_scale=sig*2,x_scale='jac')
    if not f.success or f.active_mask[0]:return False
    z,w,h,d,a,b,m=f.x
    rr=f.fun;J=f.jac
    v=(J@np.linalg.pinv(J.T@J)[:,0])*rr*(1+(rr/(sig*2))**2)**.25
    g=np.floor((t+.6)/.04).astype(int)
    se=np.hypot(np.linalg.norm(np.bincount(g,weights=v)),sig*np.sqrt(np.linalg.pinv(J.T@J)[0,0]))
    return [z*1440,se*1440,w,h,d,mad(rr)],np.c_[t-z,(a+b*t+m*t*t-y)/d]
def main():
    rows=[];allpoints=[]
    for sec,ap,t,y,c in curves():
        for j,ep in enumerate(epochs):
            for n in np.unique(np.rint((t-ep)/period)):
                center=ep+n*period
                a=fit(t,y,c,center,j)
                if a is False:
                    with open('failed.csv','a',newline='') as h:csv.writer(h).writerow([tic,'',sec,'four TESS',f'{ap} {j} {n} boundary or fit failure'])
                if not a:continue
                val,pts=a
                rows.append([sec,ap,j,n,center,*val])
                if ap=='raw' and not j and c<.009:allpoints.extend(pts)
        with open('four_events.csv','w',newline='') as h:
            w=csv.writer(h);w.writerow('sec ap j n t oc se width h d noise'.split());w.writerows(rows)
    a=np.genfromtxt('four_events.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
    for sec in np.unique(a['sec']):
        for j in [0,1]:
            v=a[(a['sec']==sec)&(a['j']==j)&(a['ap']=='raw')]
            if len(v):print(sec,j,len(v),np.round([np.mean(v['t']),np.median(v['oc']),mad(v['oc']),*[np.median(v[k]) for k in ['se','width','h','d','noise']]],5),flush=True)
    if allpoints:
        t,y=np.array(allpoints).T;z=np.arange(0,.381,.004)
        f=np.array([np.median(y[abs(abs(t)-x)<.003]) for x in z])
        f/=np.median(f[:4]);f[z>.31]=0
        np.savetxt('four_template.csv',np.c_[z,f],delimiter=',')
if __name__=='__main__':main()
