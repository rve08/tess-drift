"""every clean extra dip of a star, without any date: comes back to the level on both sides, doesn't repeat with the pair, and few other stars dip at that moment"""
from dip import *
def dips(u,files=None):
    fs=sorted(files or glob.glob(D+f"lc/{u['tic']}/s*.fits"));S=[x for x in(raw(f,u['ra'],u['dec']) for f in fs) if x]
    if not S: return None
    C=clean(S,u['Ppair'],[]);out=[]
    for x,c in zip(S,C):
        t,y,te=x[1],x[2],x[3];r=c[2];mode='pair off'
        if r is None: r=y-1;r=r-slow(t,r,abs(r-np.median(r))<.02,3.);mode='raw'
        P=c[5] if len(c)>5 else None
        sd=1.4826*np.median(abs(r-np.median(r)));m=boxes(t,r,te)[1];s4=1.4826*np.nanmedian(abs(m-np.nanmedian(m)));dt=np.median(np.diff(t))
        k=np.where((r<-max(3*sd,.004)))[0]
        if not len(k): continue
        g=np.split(k,np.where((np.diff(k)>max(4,int(.06/dt)))|(np.diff(t[k])>.12))[0]+1)
        for j in g:
            if len(j)<max(4,.06/dt*.5): continue
            a,b=t[j[0]],t[j[-1]];L=b-a+dt;fill=len(j)/(j[-1]-j[0]+1);d=-np.min(np.convolve(r[j[0]:j[-1]+1],np.ones(3)/3,'same')) if len(j)>3 else -r[j].min()
            if L<.06 or L>3 or d<.005 or fill<.6: continue
            w=max(.25,min(1.,L));lft=(t>a-w-.03)&(t<a-.03);rgt=(t>b+.03)&(t<b+w+.03)
            if lft.sum()*dt<.45*w or rgt.sum()*dt<.45*w: continue
            q=max(abs(np.median(r[lft])),abs(np.median(r[rgt])))/d
            if q>.3: continue
            tm=np.average(t[j],weights=-r[j]);rep=0.
            if P is not None and np.ptp(t)>2.2*P and L<.6*P:
                ph=((t-tm)/P+.5)%1-.5;cy=np.round((t-tm)/P);o=(abs(ph)*P<L/2)&(cy!=0);v=[-np.min(np.convolve(r[o&(cy==z)],np.ones(3)/3,'same')) for z in np.unique(cy[o]) if (o&(cy==z)).sum()>=3];rep=float(np.max(v)/d) if v else 0.
            z=d/max(s4,1e-5);out.append(dict(tic=u['tic'],s=int(x[0]),t=float(tm),L=float(L*24),d=float(d),z=float(d/sd),rep=rep,q=float(q),mode=mode,te=float(te)))
    return out
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    P=json.load(open(D+'plan.json'));U={}
    for k in 'EFN':
        for u in P[k]: U.setdefault(u['id'],(k,u))
    L=[(k,u) for k,u in U.values() if u['tic'] and os.path.isdir(D+f"lc/{u['tic']}")];O=[]
    with ProcessPoolExecutor(2) as ex:
        for (k,u),r in zip(L,ex.map(dips,[u for _,u in L],chunksize=4)):
            for x in r or []: x['grp']=k;O.append(x)
    json.dump(O,open(D+'finds.json','w'));print(len(L),'stars',len(O),'dips')
