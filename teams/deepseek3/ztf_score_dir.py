from pathlib import Path
import json, sys
import numpy as np
ROOT=Path(__file__).resolve().parent
P=0.25804628
raw=np.genfromtxt(ROOT/'cache/ztf_lightcurve_from_deepseek2_irsa.csv',delimiter=',',names=True,dtype=None,encoding=None)
mjd=np.asarray(raw['mjd'],float); btjd=mjd-56999.5; mag=np.asarray(raw['mag'],float); magerr=np.asarray(raw['magerr'],float); catflags=np.asarray(raw['catflags'],int); filt=np.asarray(raw['filtercode']).astype(str)
n=np.round((btjd-1819.161)/154.73); dist=np.abs(btjd-(1819.161+n*154.73))
bands={}
for f in ['zg','zr']:
    sel=(filt==f)&(catflags==0)&np.isfinite(mag)&np.isfinite(magerr)&(magerr>0)&(magerr<0.15)&(dist>0.75)
    t=btjd[sel]; flux=10**(-0.4*(mag[sel]-np.median(mag[sel]))); sig=0.4*np.log(10)*flux*magerr[sel]
    ph=(t/P-0.033925)%1.0; tc=(t-np.mean(t))/(0.5*(t.max()-t.min()))
    B=np.column_stack([np.ones_like(tc),tc,tc**2,tc**3])
    bands[f]=dict(t=t,flux=flux,w=1/sig**2,ph=ph,B=B)
def periodic(S,ph):
    x=np.arange(len(S))/len(S); return np.interp(ph,np.r_[x-1,x,x+1],np.r_[S,S,S])
sd=sys.argv[1] if len(sys.argv)>1 else 'contact_scan2'
outrows=[]
for fn in sorted((ROOT/sd).glob('*.csv')):
    a=np.loadtxt(fn,delimiter=',',skiprows=1); S=a[:,1]; S=S/S.mean(); k=int(np.argmin(S)); S=np.roll(S,-k)
    meta=json.loads((ROOT/sd/(fn.stem+'.json')).read_text())
    rec=dict(name=fn.stem,meta=meta)
    for f,d in bands.items():
        W=periodic(S,d['ph'])-1.0; sw=np.sqrt(d['w'])
        X=np.column_stack([d['B'],W]); c,*_=np.linalg.lstsq(X*sw[:,None],d['flux']*sw,rcond=None)
        r=d['flux']-X@c; chi2=float(np.sum(d['w']*r**2)); dof=len(r)-X.shape[1]
        rec[f+'_a']=float(c[-1]); rec[f+'_chi2red']=chi2/dof
        # approximate uncertainty on a including empirical chi2 inflation
        cov=np.linalg.pinv((X*sw[:,None]).T@(X*sw[:,None]))*(chi2/dof)
        rec[f+'_sigma_a']=float(np.sqrt(cov[-1,-1]))
        for b in [0.1175,0.13,0.15]:
            cb,*_=np.linalg.lstsq((d['B']*sw[:,None]),((d['flux']-b*W)*sw),rcond=None)
            rb=d['flux']-b*W-d['B']@cb; rec[f'{f}_chi2red_{b}']=float(np.sum(d['w']*rb**2)/dof)
    # combined independent bands
    rec['chi2sum']=rec['zg_chi2red']+rec['zr_chi2red']
    outrows.append(rec)
outrows.sort(key=lambda r:r['chi2sum'])
print('ZTF scores',sd,'N',len(outrows))
for r in outrows[:30]:
    print(f"{r['name']} a_g={r['zg_a']:.4f}+-{r['zg_sigma_a']:.4f} a_r={r['zr_a']:.4f}+-{r['zr_sigma_a']:.4f} chi_red {r['zg_chi2red']:.2f}/{r['zr_chi2red']:.2f} fixed .1175 {r['zg_chi2red_0.1175']:.2f}/{r['zr_chi2red_0.1175']:.2f} .13 {r['zg_chi2red_0.13']:.2f}/{r['zr_chi2red_0.13']:.2f} .15 {r['zg_chi2red_0.15']:.2f}/{r['zr_chi2red_0.15']:.2f}")
(ROOT/(sd+'_ztf_scored.json')).write_text(json.dumps(outrows,indent=2))
