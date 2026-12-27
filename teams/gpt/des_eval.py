from des_times import *
def allrows():
    a=rows()
    for r in csv.DictReader(open(D/'second.csv')):
        for k in list(r):
            if k.endswith('2') and k[:-1] in r:r[k[:-1]]=r[k]
        a.append(dict(r,table='multiple2'))
    return a
def unique(a):
    return list({r['source_id']:r for r in sorted(a,key=lambda r:(r['table']=='two_body_orbit',num(r,'significance')))}.values())
short=sorted(pick(),key=lambda r:r['source_id'])
def write(f,a):
    with open(f,'w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(dict.fromkeys(k for r in a for k in r)))
        w.writeheader();w.writerows(a)
def getphot(s):
    file=loc(s,kinds[1])
    if not file.exists():return None
    a=[(num(r,'g_obs_time'),num(r,'g_mag'),num(r,'g_flux_over_error')) for r in csv.DictReader(open(file)) if num(r,'g_obs_time') and num(r,'g_mag') and num(r,'g_n_obs')>=5 and num(r,'g_flux_over_error')>30]
    if len(a)<20:return None
    t,y,sn=np.array(a).T
    t=Time(2455197.5+t,format='jd',scale='tcb').tdb.jd-2457000
    return t,y,sn
def scan(s,o):
    file=loc(s,kinds[0])
    if not file.exists():return {}
    t=[];ang=[]
    for r in csv.DictReader(open(file)):
        if not r['obs_time_bary_corr']:continue
        def value(k):
            a=[float(v) for v in r[k].strip('()').split(',') if v.strip() not in ['','null']]
            return np.median(a) if a else np.nan
        x=(value('obs_time_tcb')+float(r['obs_time_bary_corr']))/86400e9
        y=value('scan_pos_angle')
        if np.isfinite(x+y):t.append(x-1802.5);ang.append(y)
    if len(t)<10:return {}
    t=np.array(t);ang=np.deg2rad(ang)
    # alias at fundamental or first harmonic of each borrowed period
    x=TAU*t/o[:,0,None]
    W=np.maximum(abs(np.exp(1j*x).mean(axis=1)),abs(np.exp(2j*x).mean(axis=1)))
    beam=np.c_[np.sin(2*ang),np.cos(2*ang),np.sin(4*ang),np.cos(4*ang)]
    H=beam-beam.mean(axis=0);q=np.linalg.qr(H)[0]
    def power(x):
        z=x-x.mean(axis=1,keepdims=True)
        return np.linalg.norm(z@q,axis=1)/np.linalg.norm(z,axis=1)
    model=template(t,o)
    v=power(model)
    return dict(n_scan=len(t),window=W[0],window_p=np.mean(W>=W[0]),scan_corr=v[0],scan_p=np.mean(v>=v[0]))
def gaussian(r,o):
    s=r['source_id'];a=getphot(s)
    if a is None:return {}
    t,y,sn=a;y=y-np.median(y)
    f=num(r,'inner_freq')*(1+1.55052e-8)
    h=min(5,max(2,len(t)//16))
    A=X(t,f,h);w=1/np.hypot(.005,1.086/sn)
    for k in range(3):
        b=ls(A*w[:,None],y*w)
        resid=y-A@b
        w=1/np.hypot(.005,1.086/sn)/np.maximum(1,abs(resid)/max(.015,3*mad(resid)))
    v=-(X(t+.0001,f,h)-X(t-.0001,f,h))@b/(.0002*86400)
    Z=np.c_[A,(t-t.mean())*v]
    q=np.linalg.qr(Z*w[:,None])[0]
    def project(a):return a-(a@q)@q.T
    z=project(y*w);F=project(template(t,o)*w*v)
    den=(F*F).sum(axis=1)
    co=(F@z)/den
    sig=np.sqrt(np.maximum(1,((z-F*co[:,None])**2).sum(axis=1)/(len(t)-Z.shape[1]-1))/den)
    stat=co/sig
    # Compare fast Fourier variance to slow eclipses with two free phase boxes
    slow=X(t,1/o[0,0],h)
    null=np.sum(((y-np.average(y,weights=w*w))*w)**2)
    slowR=1-np.sum(((slow@ls(slow*w[:,None],y*w)-y)*w)**2)/null
    fastR=1-np.sum((resid*w)**2)/null
    from astropy.timeseries import BoxLeastSquares
    box=BoxLeastSquares(t,-y,dy=1/w).power([o[0,0]],np.array([.015,.035,.075])*o[0,0])
    P=o[0,0];L=abs((t-box.transit_time[0]+P/2)%P-P/2)<box.duration[0]/2
    nr=len(np.unique(np.rint((t[L]-box.transit_time[0])/P)))
    rb=2*box.power[0]/null
    gaia_angle=np.floor(4*((t-o[0,2])/o[0,0]%1))
    yearly=[]
    for year in np.unique(np.floor(t/365.25)):
        choose=np.floor(t/365.25)!=year
        if sum(choose)<2*Z.shape[1]:continue
        B=np.c_[Z,v*template(t,o[:1])[0]]
        yearly.append(ls(B[choose]*w[choose,None],y[choose]*w[choose])[-1])
    return dict(nG=len(t),zG=stat[0],fitG_s=co[0],errG_s=sig[0],pG=np.mean(abs(stat)>=abs(stat[0])-1.e-9),fastR=fastR,slowR=slowR,boxR=rb,box_cycles=nr,
         gaia_stable=int(len(yearly)>=3 and min(np.sign(co[0])*np.array(yearly))>0 and len(set(gaia_angle))>=3 and fastR>.55),
         own=int((slowR>fastR+.15 and slowR>.5 or (rb>fastR+.2 and rb>.5 and nr>=3)) and fastR<.5))
def ttest(s,o,info):
    f=D/(s+'.times')
    if not f.exists():return {}
    a=np.loadtxt(f,ndmin=2)
    if len(a)<6:return {}
    t,k,dt,e,dt4,e4=a.T
    sec=np.unique(k)
    F=template(t,o)
    # Account for sector-wide common timing errors. Residual excess inflates errors again.
    def fit(y,err):
        jitter=max(10.,mad(np.diff(y))/np.sqrt(2))
        C=np.diag(err**2+jitter**2)+max(12.,.5*jitter)**2*(k[:,None]==k[None,:])
        W=np.linalg.inv(np.linalg.cholesky(C))
        A=np.c_[np.ones(len(t)),t-t.mean()]
        q=np.linalg.qr(W@A)[0]
        H=W-q@(q.T@W)
        z=H@y;G=F@H.T;den=(G*G).sum(axis=1)
        co=G@z/den
        err=np.sqrt(np.maximum(1,((z-co[:,None]*G)**2).sum(axis=1)/(len(t)-3))/den)
        return co,err,H,G,z,jitter
    b,se,H,G,z,jitter=fit(dt,e)
    c,sc,*_=fit(dt4,e4)
    stat=b/se
    ph=((t[None,:]-o[:,2,None])/o[:,0,None])%1
    quadrants=np.sum([np.any(np.floor(4*ph)==i,axis=1) for i in range(4)],axis=0)
    l=[]
    for u in sec:
        m=k!=u
        if sum(m)<5:continue
        A=np.c_[np.ones(sum(m)),t[m]-t.mean()]
        R=dt[m]-A@ls(A,dt[m])
        l.append(F[:,m]@R)
    # unmatched null and true-signal injection into permuted residuals, keeping sector offsets
    rng=np.random.default_rng(int(s));R=dt-b[0]*F[0]
    A=np.c_[np.ones(len(t)),t-t.mean()]
    R-=A@ls(A,R)
    mean=np.array([np.mean(R[k==q]) for q in sec])
    j=sec.searchsorted(k)
    fake=rng.permuted(np.tile(R-mean[j],(300,1)),axis=1)+rng.permuted(np.tile(mean,(300,1)),axis=1)[:,j]
    trial=(fake+F[0]*o[0,4])@H.T
    norm=(G*G).sum(axis=1)
    bb=trial@G.T/norm
    strength=bb*np.sqrt(norm)
    variance=np.maximum(1,((trial*trial).sum(axis=1)[:,None]-strength**2)/(len(t)-3))
    zz=strength/np.sqrt(variance)
    recover=(zz[:,0]>=4)&(zz[:,0]>=np.max(abs(zz[:,1:]),axis=1))&(bb[:,0]>o[0,4]/3)&(bb[:,0]<3*o[0,4])
    ratio=b[0]/max(o[0,4],.01)
    p=np.mean(abs(stat)>=abs(stat[0])-1.e-8)
    valid=(len(l)>=3)&(quadrants>=3)&(info.get('phase_mad',9999)<800)
    stable=valid.copy()
    if len(l)>=3:stable=valid&np.all(np.sign(b)*np.array(l)>0,axis=0)
    plausible=(abs(b)>o[:,4]/3)&(abs(b)<3*o[:,4])&(abs(b-c)<3*np.hypot(se,sc))
    matched=stable&(abs(stat)>=4)&plausible
    strong=matched[0] and p<=.01
    winner=matched&(abs(stat)>=np.max(abs(stat))-1.e-8)
    return dict(quadrants=quadrants[0],fitT_s=b[0],errT_s=se[0],fit4_s=c[0],err4_s=sc[0],zT=stat[0],pT=p,scaleT=ratio,jitter_s=jitter,stable=int(stable[0]),eligible=int(valid[0]),injection=float(np.mean(recover)) if valid[0] else 0,strong=int(strong),swap4=np.mean(abs(stat[1:])>=4),swap_strong=np.mean(winner[1:]),swap_match=np.mean(matched[1:]),match=int(matched[0]))
def run():
    tess=json.loads((D/'tess.json').read_text())
    out=[]
    for r in short:
        s=r['source_id'];o=np.array([orbit(r)]+[orbit(x) for x in short if x!=r])
        row=dict(tic=data[s]['tic'],source_id=s,kind=r['solution_type'],G=r['gmag'],pin=1/num(r,'inner_freq'),P=o[0,0],Perr=num(r,'period_error'),K_s=o[0,4],significance=r['significance'],**color(r),**tess.get(s,{}))
        for fun,args in [(scan,(s,o)),(gaussian,(r,o)),(ttest,(s,o,tess.get(s,{})))]:
            try:row.update(fun(*args))
            except Exception as e:fail(s,fun.__name__,e)
        out.append(row)
    out.sort(key=lambda r:(r.get('strong',0),abs(r.get('zT',0))),reverse=True)
    write('the_desert.csv',out)
    print('counts',len(out),{k:sum(bool(r.get(k,0)) for r in out) for k in ['nG','n_scan','sectors','zT','contact','continuous','own','eligible','strong']})
    for r in out[:10]:print(r['tic'],r['kind'],*[round(float(r.get(k,0)),3) for k in ['P','K_s','sectors','fitT_s','errT_s','zT','pT','scaleT','zG','contact','continuous','stable','injection']])
if __name__=='__main__':run()
