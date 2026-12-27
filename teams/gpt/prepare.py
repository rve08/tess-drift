"""Validate original light curves. Keep all finite quality-zero PDCSAP measurements."""
from fetch import products, filename, cache, stars
from astropy.io import fits
import csv, numpy as np, time, sys

def read(o):
    # These SPOC files have CHECKSUM but no DATASUM. Sum the original
    # big-endian words including the data and padding in each HDU.
    raw=np.fromfile(filename(o),dtype='>u4')
    with fits.open(filename(o),memmap=False) as f:
        h=f[0].header
        t=f[1].header
        if h['TICID']!=int(o['target_name']) or h['SECTOR']!=o['sequence_number']:
            raise ValueError('wrong target or sector')
        if not (abs(t['TIMEDEL']*86400-120)<.01 and t['BJDREFI']+t['BJDREFF']==2457000 and t['TIMESYS']=='TDB'):
            raise ValueError('unexpected cadence or time system')
        for a in f[:2]:
            info=a.fileinfo()
            words=raw[info['hdrLoc']//4:(info['datLoc']+info['datSpan'])//4]
            if 'CHECKSUM' in a.header and int(words.sum(dtype=np.uint64))%0xffffffff:
                raise ValueError('bad FITS checksum')
        d=f[1].data
        time,flux,error=[d[k].astype(float) for k in ('TIME','PDCSAP_FLUX','PDCSAP_FLUX_ERR')]
        use=(d['QUALITY']==0)&np.isfinite(time+flux+error)&(error>0)
        if use.sum()<30 or np.median(flux[use])<=0:
            raise ValueError('insufficient valid quality-zero PDCSAP')
        norm=np.median(flux[use])
        return np.array([time[use],flux[use]/norm,error[use]/norm])

if __name__=='__main__':
    items=products()
    dest=cache/'clean'
    dest.mkdir(exist_ok=True)
    for i,star in enumerate(stars):
        tic=star['tic']
        curves={}
        errors=[]
        for o in items:
            if o['target_name']!=tic: continue
            sector=o['sequence_number']
            if '--wait' in sys.argv:
                for _ in range(120):
                    if filename(o).exists(): break
                    time.sleep(1)
            try:
                curves[str(sector)]=read(o)
            except Exception as e:
                errors.append([tic,'',sector,'input',str(e)])
        with (dest/(tic+'.errors')).open('w',newline='') as f:
            csv.writer(f).writerows(errors)
        np.savez(dest/(tic+'.npz'),**curves)
        print(i+1,tic,len(curves),errors,flush=True)
