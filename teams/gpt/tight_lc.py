import laps68_lc as lc
from tight_get import *
from des_times import orbit,template,mad,np,ProcessPoolExecutor,fail
from scipy.ndimage import gaussian_filter1d
from scipy.stats import f as fdist,norm
num=dg.num
stars=lc.stars=pick()
lc.D=D
info=lc.info=json.loads((D/('local.json' if 'local' in sys.argv else 'mast.json')).read_text())
lc.old.update(json.loads((D/'shared.json').read_text()))
if 'local' in sys.argv:
 D=lc.D=D/'trial'
 D.mkdir(exist_ok=True)
else:
 for file in D.glob('*.ready'):
    if file.stat().st_size:info[file.stem]=json.loads(file.read_text())
def measure(i):
 r=stars[i];s=r['source_id'];p=1/num(r,'inner_freq')
 cache=D/f'lc{i}.npy'
 files=info[s]['items']
 if not files and not list(D.glob(s+'_*.zip')):return
 if any(name not in lc.old and not (Path('cache/length/lc')/name).exists() for _,k,tag,name in files):return
 if not cache.exists():lc.light(i)
 if not cache.exists():return
 t,y,a,k,_=lc.load(i)
 scores=[];times=[]
 for j in np.unique(k):
    b=k==j;u=t[b];v=y[b];z=a[b]
    if np.ptp(u)<2*p:continue
    cv=lc.fold(u,v,p);cr=lc.fold(u,z,p)
    if cr>cv+.05:v=z
    x=u/p;idx=(x%1*128).astype(int)%128
    h=np.bincount(idx,minlength=128);w=np.bincount(idx,weights=v,minlength=128)
    sm=lambda a:gaussian_filter1d(a.astype(float),1.6,mode='wrap')
    prof=sm(w)/np.maximum(.05,sm(h))
    depth=np.percentile(prof,90)-min(prof)
    scores.append([j,cv,cr,depth,mad(v-prof[idx]),lc.fold(u,v,p*2)])
    if max(cv,cr)<.03:continue
    der=-(np.roll(prof,-1)-np.roll(prof,1))*64/p/86400
    # one cycle window centered on the deeper minimum
    cyc=np.rint(x-(np.argmin(prof)+.5)/128)
    for m in np.unique(cyc):
        g=cyc==m
        if sum(g)<14 or np.ptp(u[g])<.76*p:continue
        X=np.c_[np.ones(sum(g)),prof[idx[g]],der[idx[g]]]
        if np.linalg.cond(X)>1.e8:continue
        l=np.linalg.pinv(X);c=l@v[g]
        if not .45<c[1]<1.7:continue
        res=v[g]-X@c;err=np.linalg.norm(l[2])*max(mad(res),np.std(res)*.65)/c[1]
        if err<.025*p*86400:times.append([np.mean(u[g]),j,c[2]/c[1],max(8,err),depth*c[1]])
 np.savetxt(D/f'sec{i}.txt',scores);np.savetxt(D/f'time{i}.txt',times)
 print('done',i,len(scores),len(times),flush=True)
def worker(i):
 try:measure(i)
 except Exception as e:fail(stars[i]['source_id'],'measure71',e)
if __name__=='__main__':
 with ProcessPoolExecutor(4) as pool:list(pool.map(worker,[i for i in range(len(stars)) if not (D/f'sec{i}.txt').exists() and ('local' in sys.argv or (D/(stars[i]['source_id']+'.ready')).exists())]))
