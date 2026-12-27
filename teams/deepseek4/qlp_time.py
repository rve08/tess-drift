"""Correct times for QLP light curves (HLSP files from MAST), whose TIME column is wrong in sectors 14, 15, 80, 85 (partly) and 100-104.
usage:  from qlp_time import true_time;  t = true_time(sector, cadence_numbers, ra_deg, dec_deg)      # BTJD, light-travel time corrected, about 2 to 5 s good
Needs qlp_clock.csv next to this file, numpy and astropy."""
import os,csv,numpy as np
from astropy.time import Time
from astropy.coordinates import get_body_barycentric
_C={}
for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'qlp_clock.csv'))):
    _C.setdefault(int(r['sector']),[]).append((float(r['cadence_number']),float(r['spacecraft_time_btjd_without_barycentric_correction'])))
_C={s:np.array(sorted(v)) for s,v in _C.items()}
_g=np.arange(1300.,4500.,1.);_p=get_body_barycentric('earth',Time(2457000+_g,format='jd',scale='tdb'));_p=np.array([q.to_value('AU') for q in (_p.x,_p.y,_p.z)])
def bary(t,ra,dec):
    r,d=np.radians(ra),np.radians(dec);n=(np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d))
    return sum(np.interp(t,_g,_p[i])*n[i] for i in range(3))*499.004784
def true_time(sector,cadence,ra,dec):
    g,z=_C[sector].T;c=np.asarray(cadence,float);k=np.polyfit(g-g.mean(),z,1)[0];s=np.interp(c,g,z);s=np.where(c<g[0],z[0]+(c-g[0])*k,np.where(c>g[-1],z[-1]+(c-g[-1])*k,s));t=s.copy()
    for _ in range(3): t=s+bary(t,ra,dec)/86400
    return t
