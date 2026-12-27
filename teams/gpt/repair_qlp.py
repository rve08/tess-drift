from astropy.coordinates import get_body_barycentric,SkyCoord
from astropy.time import Time
from astropy.io import fits
from pathlib import Path
import numpy as np,csv
def corrected(f,sec,d):
    h=fits.getheader(f)
    t=d.TIME.astype(float);n=d.CADENCENO.astype(float)
    arr=np.array(sorted([float(r['cadence_number']),float(r['spacecraft_time_btjd_without_barycentric_correction'])] for r in csv.DictReader(open('../claude/chat4/qlp_clock/qlp_clock.csv')) if int(r['sector'])==sec))
    i,u=arr.T
    rate=np.median(np.diff(u)/np.diff(i))
    raw=(n-i[0])*rate+np.interp(n,i,u-(i-i[0])*rate)
    xyz=get_body_barycentric('earth',Time(2457000+u,format='jd',scale='tdb')).xyz.to_value('au')
    p=SkyCoord(h['RA_OBJ'],h['DEC_OBJ'],unit='deg').cartesian.xyz.value
    fix=raw+np.interp(n,i,p@xyz)*499.004784/86400
    return fix
if __name__=='__main__':
    import re
    for f in Path('cache/tri').glob('*/*qlp*fits'):
        sec=int(re.search('s([0-9]{4})-',f.name)[1]);d=fits.getdata(f,1)
        diff=(corrected(f,sec,d)-d.TIME)*86400
        print(f.parent.name,sec,np.round(np.nanpercentile(diff,[0,50,100]),2))
