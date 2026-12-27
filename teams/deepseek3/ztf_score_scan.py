from pathlib import Path
import json, numpy as np
ROOT=Path(__file__).resolve().parent
P=0.25804628
raw=np.genfromtxt(ROOT/'cache/ztf_lightcurve_from_deepseek2_irsa.csv',delimiter=',',names=True,dtype=None,encoding=None)
mjd=np.asarray(raw['mjd'],float); btjd=mjd-56999.5; mag=np.asarray(raw['mag'],float); magerr=np.asarray(raw['magerr'],float); catflags=np.asarray(raw['catflags'],int); filt=np.asarray(raw['filtercode']).astype(str)
n=np.round((btjd-1819.161)/154.73); dist=np.abs(btjd-(1819.161+n*154.73))
bands={}
for f in ['zg','zr']:
    sel=(filt==f)&(catflags==0)&np.isfinite(mag)&np.isfinite(magerr)&(magerr>0)&(magerr<0.15)&(dist>0.75)
    t=btjd[sel]; flux=10**(-0.4*(mag[sel]-np.median(mag[sel]))); sig=0.4*np.log(10)*flux*magerr[sel]
    ph=(t/P-0.033925)%1.0
    tc=(t-np.mean(t))/(0.5*(t.max()-t.min()))
    B=np.column_stack([np.ones_like(tc),tc,tc**2])
    bands[f]=dict(t=t,flux=flux,w=1/sig**2,ph=ph,B=B)
def periodic(S,ph):
    x=np.arange(len(S))/len(S); return np.interp(ph,np.r_[x-1,x,x+1],np.r_[S,S,S])
rows=[]
for fn in sorted((ROOT/'contact_scan').glob('*.csv')):
    a=np.loadtxt(fn,delimiter=',',skiprows=1); S=a[:,1]; S=S/S.mean(); k=int(np.argmin(S)); S=np.roll(S,-k)
    meta=json.loads((ROOT/'contact_scan'/(fn.stem+'.json')).read_text())
    rec=dict(file=fn.name)
    for f,d in bands.items():
        W=periodic(S,d['ph'])-1.0
        X=np.column_stack([d['B'],W]); sw=np.sqrt(d['w'])
        c,*_=np.linalg.lstsq(X*sw[:,None],d['flux']*sw,rcond=None)
        r=d['flux']-X@c
        rec[f+'_a']=float(c[-1]); rec[f+'_chi2red']=float(np.sum(d['w']*r**2)/(len(r)-X.shape[1]))
    meta.update(rec); rows.append(meta)
rows.sort(key=lambda r:r['zg_chi2red']+r['zr_chi2red'])
for r in rows[:20]:
    print(f"q{r['q']:.2f} i{r['incl']:.0f} f{r['fillout']:.2f} g_a {r['zg_a']:.4f} chi {r['zg_chi2red']:.2f} | r_a {r['zr_a']:.4f} chi {r['zr_chi2red']:.2f}")
(ROOT/'ztf_score_scan.json').write_text(json.dumps(rows,indent=2))
