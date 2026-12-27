import os, warnings
warnings.filterwarnings('ignore')
from astropy.coordinates import SkyCoord
import astropy.units as u
from astroquery.vizier import Vizier
import pandas as pd, numpy as np

OUT = 'cache/disc_spectra/clusters'
os.makedirs(OUT, exist_ok=True)
v = Vizier(columns=['*'], vizier_server='vizier.cfa.harvard.edu', row_limit=-1)
targets = {'A': (SkyCoord(150.6916509141691, -52.30277619958889, unit='deg'), 0.48379219478251695, -9.319333800652121, 6.137716465059935),
           'B': (SkyCoord(9.490717619498879, 60.373201233679865, unit='deg'), 0.4770091370942093, 0.09449021073437805, -0.9738214219645933)}

for name, (c, plx, pmra, pmdec) in targets.items():
    print('\n================', name, 'plx', plx, 'pm', pmra, pmdec, '================')
    # clusters within 5 deg
    for rad in [2.0, 5.0]:
        try:
            r = v.query_region(c, radius=rad*u.deg, catalog='J/A+A/633/A99/table1')
        except Exception as e:
            print('ERR cluster', rad, repr(e)[:200]); continue
        for t in r:
            df = t.to_pandas()
            print('clusters within',rad,'deg n=',len(df))
            if len(df)==0: continue
            df['sep_deg'] = c.separation(SkyCoord(df['RA_ICRS'].values, df['DE_ICRS'].values, unit='deg')).deg
            df=df.sort_values('sep_deg')
            if 'Plx' in df.columns:
                df['dplx_over'] = (df['Plx']-plx)/np.maximum(np.abs(df['Plx']),1e-6)
            print(df[['Cluster','RA_ICRS','DE_ICRS','sep_deg','N','pmRA','pmDE','Plx','r50']].head(30).to_string(max_colwidth=32))
            df.to_csv(os.path.join(OUT,'%s_clusters_%gdeg.csv'%(name,rad)), index=False)
            close=df[(df['sep_deg']<1.0)]
            print('within 1 deg:', close[['Cluster','sep_deg','N','pmRA','pmDE','Plx','r50']].to_string())
    # members near target
    for cat in ['J/A+A/633/A99/members']:
        try:
            r = v.query_region(c, radius=30*u.arcsec, catalog=cat)
        except Exception as e:
            print('ERR members', repr(e)[:200]); continue
        for t in r:
            df=t.to_pandas(); print('members 30arcsec', df.shape)
            if len(df):
                df['sep_arcsec']=c.separation(SkyCoord(df['_RA.icrs'].values if '_RA.icrs' in df.columns else df['RA_ICRS'].values, df['_DE.icrs'].values if '_DE.icrs' in df.columns else df['DE_ICRS'].values, unit='deg')).arcsec
                print(df.to_string(max_colwidth=30))
                df.to_csv(os.path.join(OUT,'%s_members_30arcsec.csv'%name), index=False)
