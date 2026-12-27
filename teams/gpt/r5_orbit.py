"""Fit independent 120 s + FFI-only sector means. Secondary is never counted as a second observing epoch."""
from r5_predict import *
from scipy.optimize import least_squares
def combined(tic):
    a=[dict(tic=tic,sector=int(r['sector']),type=r['type'],t=float(r['time_btjd']),oc=float(r['oc_seconds']),err=float(r['err_seconds']),source='spoc') for r in times if r['tic']==tic]
    for r in read('r5_ffi.csv'):
        if r['tic']==tic and not r['old'] and r['product']=='qlp' and r['flux']!='SAP_FLUX':
            a.append(dict(tic=tic,sector=int(r['sector']),type=r['type'],t=float(r['t']),oc=float(r['oc']),err=float(r['err']),source='qlp'))
    return sorted(a,key=lambda r:r['t'])
class Fit(core.Model):
    def __init__(self,tic,rows,jitter=(15,18)):
        self.tic=tic; self.rows=rows
        self.t,self.y,self.err,self.sector=np.array([[r[k] for r in rows] for k in ('t','oc','err','sector')])
        self.err=np.hypot(self.err,5)
        self.s=np.array([r['type']=='s' for r in rows])
        self.epoch=(min(self.t)+max(self.t))/2
        self.span=np.ptp(self.t);self.tn=(self.t-self.epoch)/self.span
        self.X=np.column_stack([np.ones(len(rows)),self.tn])
        if self.s.any() and not self.s.all():self.X=np.column_stack([self.X,self.s])
        # Average 120s exposures over the actual contributing events.
        old=core.Model(tic);tv=[];wt=[];idx=[]
        for i,r in enumerate(rows):
            idx.append(len(tv))
            if r['source']=='spoc':
                j,=np.flatnonzero((old.sector==r['sector'])&(old.s==self.s[i]))
                sl=slice(old.start[j],old.start[j+1] if j+1<len(old.t) else None)
                tv.extend(old.ts[sl]*old.span+old.epoch);wt.extend(old.weights[sl])
            else:
                from r5_time import light
                t,_,cad,_=light((tic,r['sector'],'qlp'))
                d=diag[tic];p=float(d['period']);k=r['type']
                x=((t-float(d[k])-r['oc']/86400)/p+.5)%1-.5
                q=abs(x)/float(d[k+'_hwhm'])
                w=(q**(float(d[k+'_exponent'])-1)*np.exp(-.693*q**float(d[k+'_exponent'])))**2
                ix=w>1e-4;w=w[ix];w/=sum(w)
                cyc=np.rint((t[ix]-float(d[k]))/p)
                un,im=np.unique(cyc,return_inverse=True)
                ws=np.bincount(im,weights=w)
                te=np.bincount(im,weights=w*t[ix])/ws
                tv.extend(te-(te@ws)+r['t']);wt.extend(ws)
        self.ts=(np.array(tv)-self.epoch)/self.span; self.weights=np.array(wt);self.start=np.array(idx)
        self.set_jitter(*jitter)
    def cost(self,addon):
        z=self.z;A=np.column_stack([self.project(x) for x in addon])
        return np.linalg.norm(z-A@np.linalg.lstsq(A,z,rcond=None)[0])**2
    def desc(self,r):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',RuntimeWarning)
            d=self.describe(r)
        if self.s.all():d['rms_p']=None
        z=self.solve(r[1:],True)
        d.update(rms=np.std(z[1]),mmin=brentq(lambda m:m**3/(m+1.5)**2-d['mass_function_solar'],0,10+2*d['mass_function_solar']))
        return d
def profile(m,tic,sol):
    from scipy.optimize import brentq
    rows=[]
    for r in sol:
        if r[0]>sol[0,0]+40:continue
        p=m.span/r[1]
        def fun(t):
            v=m.optimize([m.span/t,r[2],r[3]],fix=m.span/t)
            return v[0]-sol[0,0]
        for gap in [1,10,40]:
            if gap<r[0]-sol[0,0]:continue
            def limit(sign):
                b=.1
                while b<p*.45 and fun(p+sign*b)<gap:b*=1.6
                if b>=p*.45:return None
                return brentq(lambda t:fun(t)-gap,p,p+sign*b)
            rows.append(dict(tic=tic,mode=p,delta=r[0]-sol[0,0],threshold=gap,lo=limit(-1),hi=limit(1)))
    return rows
def analyze(tic):
    a=combined(tic);out=[];res=[];ranges=[]
    for label,rows,jit in [('joint',a,(15,18)),('primary',[r for r in a if r['type']=='p'],(15,18)),('secondary',[r for r in a if r['type']=='s'],(15,18)),('formal',a,(0,0))]:
        m=Fit(tic,rows,jit)
        sol=m.search(n=240 if label=='joint' else 80,dense=label=='joint')
        for r in sol[:30]:out.append(dict(stage=label,**m.desc(r)))
        if label=='joint':
            ranges=profile(m,tic,sol)
            x=m.solve(sol[0,1:],True)
            for row,err in zip(rows,x[1]):res.append(dict(**row,model=row['oc']-err,residual=err))
        print(tic,label,'line,quadratic,cubic',np.round([m.z@m.z,m.cost([m.tn**2]),m.cost([m.tn**2,m.tn**3])],2),'P/e/chi',np.round([[m.span/f,e,z] for z,f,e,mu in sol[:6]],3),flush=True)
    save('r5_fits_'+tic+'.csv',out);save('r5_resid_'+tic+'.csv',res);save('r5_ranges_'+tic+'.csv',ranges)
if __name__=='__main__':
    with ProcessPoolExecutor(2) as pool:list(pool.map(analyze,ids))
