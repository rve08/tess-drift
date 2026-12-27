from pathlib import Path
import numpy as np, json
ROOT=Path(__file__).resolve().parent
P=0.25804628
raw=np.genfromtxt(ROOT/'cache/ztf_lightcurve_from_deepseek2_irsa.csv',delimiter=',',names=True,dtype=None,encoding=None)
print('raw',len(raw),'filters',{str(k):int((raw['filtercode']==k).sum()) for k in set(raw['filtercode'])})
print('catflags unique top',[(int(k),int((raw['catflags']==k).sum())) for k in set(raw['catflags'])][:10])
mjd=np.asarray(raw['mjd'],float); btjd=mjd-56999.5
mag=np.asarray(raw['mag'],float); magerr=np.asarray(raw['magerr'],float); catflags=np.asarray(raw['catflags'],int); filt=np.asarray(raw['filtercode']).astype(str)
# anchor from TESS dip and outer period; exclude +/-0.75 d windows (dip width 0.6875).
phase_outer=((btjd-1819.161+0.5*154.73)%154.73)-0.5*154.73
# actual signed distance to nearest predicted center:
n=np.round((btjd-1819.161)/154.73); nearest=1819.161+n*154.73; dist=np.abs(btjd-nearest)
for f in ['zg','zr']:
    sel=(filt==f)&(catflags==0)&np.isfinite(mag)&np.isfinite(magerr)&(magerr>0)&(magerr<0.15)&(dist>0.75)
    print(f,'after cuts',int(sel.sum()),'range mjd',mjd[sel].min(),mjd[sel].max(),'mag median',np.median(mag[sel]),'err median',np.median(magerr[sel]))
    # show coverage in seasons
    years=np.floor((btjd[sel]-0)/365.25+2000)
    print(' year counts',dict(zip(*np.unique(years,return_counts=True))))
    # flux normalized; fit constant + h1..h8 cos/sin with phase anchored s59 primary min .033925 (not outer)
    ph=(btjd[sel]/P-0.033925)%1.0
    flux=10**(-0.4*(mag[sel]-np.median(mag[sel])))
    X=[np.ones_like(ph)]
    for k in range(1,9):
        w=2*np.pi*k*ph; X += [np.cos(w),np.sin(w)]
    X=np.column_stack(X); c,*_=np.linalg.lstsq(X,flux,rcond=None); res=flux-X@c
    amps=[float(np.hypot(c[1+2*(k-1)],c[2+2*(k-1)])) for k in range(1,9)]
    print(' harmonic amps relative:',np.round(amps,5),'rms',float(np.std(res)),'amp2~',amps[1])
    # bin to phases and save diagnostic
    np.savetxt(ROOT/f'ztf_{f}_fold.csv',np.column_stack([((btjd[sel]/P-0.033925)%1.0),mag[sel],magerr[sel],mag[sel]-np.median(mag[sel])]),delimiter=',',header='phase,mag,magerr,dmag',comments='')
# mask count
print('dip masks lost total',int((dist<=0.75).sum()))
