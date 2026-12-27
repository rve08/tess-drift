from e4_lc import *
from lens_fit import curves as qlp
def blocks(i):
 for f in D.glob(f'lc{i}_*.npy'):
    j=int(f.stem.split('_')[1]);t,b,y,z,_,s,_,l=np.load(f)
    if mad(z)>.2:continue
    q=[]
    for root in [D,Path('cache/length/lc')]:
        ff=root/f'hlsp_qlp_tess_ffi_s{j:04d}-{T[i].zfill(16)}_tess_v01_llc.fits'
        if ff.exists():
            for _,col,u,v,c in qlp(ff,j,'qlp',True):
                q.append(np.interp(t,u,remove(u,v,pin[i]),left=np.nan,right=np.nan))
            break
    yield j,t,z,s,l,*q
def ground(i):
 a=[]
 f=D/f'a{i}.csv'
 if f.exists():
    for r in read(f):
        if r['quality']=='0' and r['detected']=='1' and 0<float(r['mag_err'] or 0)<.1:a.append(('A'+r['band'],r['camera']+r['curve'],float(r['bjd'])-2457000,float(r['mag'])))
 f=D/f'z{i}.csv'
 if f.exists():
    for r in read(f):
        if r['catflags']=='0' and float(r['magerr'])<.08:a.append(('Z'+r['filtercode'],r['oid'],float(r['hjd'])-2457000,float(r['mag'])))
 f=D/(ids[i]+'_EPOCH_PHOTOMETRY.csv')
 if not f.exists():f=Path('../deepseek2/cache/triple_eclipses_gaia/epoch_csv')/(ids[i]+'.csv')
 if f.exists():
    for r in read(f):
        if r['g_mag'] and int(r['g_n_obs'])>=5 and float(r['g_flux_over_error'])>30:
            t=Time(2455197.5+float(r['g_obs_time']),scale='tcb',format='jd').tdb.jd-2457000
            a.append(('G','G',t,float(r['g_mag'])))
 out=[]
 for b in sorted(set(r[0] for r in a)):
    u=[r for r in a if r[0]==b];t,y=np.array([r[2:] for r in u]).T
    k=np.array([r[1] for r in u])
    for h in np.unique(k):y[k==h]-=np.median(y[k==h])
    # subtract TESS template for deep eclipsers with sparse Gaia sampling, normalize scale
    if len(t)<10:continue
    x=t/pin[i]%1
    ref=np.load(sorted(D.glob(f'lc{i}_*.npy'))[0]);v=ref[0]/pin[i]%1
    model=np.interp(x,v,-2.5*np.log10(np.maximum(.01,ref[2]-ref[3])),period=1)
    if len(t)>300:
        idx=x.argsort();m=median_filter(y[idx],max(7,len(x)//150//2*2+1),mode='wrap')[idx.argsort()]
    else:
        A=np.c_[np.ones(len(t)),model];w=np.ones(len(t))
        for _ in range(6):
            m=A@np.linalg.lstsq(A*w[:,None],y*w,rcond=None)[0];w=1/np.maximum(1,abs(y-m)/max(.02,2*mad(y-m)))
    z=y-m
    for night in np.unique(np.floor(t+.5)):
        g=np.floor(t+.5)==night
        out.append((b,np.median(t[g]),np.median(z[g]),len(np.unique(t[g]))))
 return out
if __name__=='__main__':
 for i in range(4):
    print('STAR',i)
    for j,t,*arr in sorted(blocks(i)):
        z=arr[0];cad=np.median(np.diff(t));q=median_filter(z,max(3,int(.22/cad)//2*2+1))
        m=find_peaks(-q,distance=int(.7/cad))[0];m=m[q[m].argsort()[:2]]
        for x in t[m[:1]]:
            print(j,round(float(x),3),np.round([np.nanmedian(v[abs(t-x)<.11])-np.nanmedian(v[(abs(t-x)>.65)&(abs(t-x)<1.6)]) for v in arr],4))
    a=ground(i)
    for b in sorted(set(x[0] for x in a)):
        t,y,n=np.array([r[1:] for r in a if r[0]==b]).T;idx=y.argsort()[::-1][:6]
        print(b,len(t),round(float(mad(y)),4),np.round(t[idx],3),np.round(y[idx],3))
