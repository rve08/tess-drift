import os, warnings
warnings.filterwarnings('ignore')
from astropy.coordinates import SkyCoord
import astropy.units as u
from astroquery.vizier import Vizier
import pandas as pd, numpy as np

OUT = 'cache/disc_spectra/survey'
os.makedirs(OUT, exist_ok=True)
Vizier.ROW_LIMIT = 100000
v = Vizier(columns=['*'], vizier_server='vizier.cfa.harvard.edu', row_limit=-1)
A = SkyCoord(150.6916509141691, -52.30277619958889, unit='deg')
B = SkyCoord(9.490717619498879, 60.373201233679865, unit='deg')

# 2MASS around both
for name, c in [('A', A), ('B', B)]:
    for rad in [10, 20]:
        try:
            r = v.query_region(c, radius=rad*u.arcsec, catalog='II/246/out')
        except Exception as e:
            print('ERR 2MASS', name, rad, e); continue
        print('=== 2MASS', name, rad, 'tables', len(r))
        for t in r:
            df = t.to_pandas()
            print('cols', list(t.colnames)); print('n', len(df))
            if len(df):
                df['sep_arcsec'] = c.separation(SkyCoord(df['RAJ2000'].values, df['DEJ2000'].values, unit='deg')).arcsec
                df = df.sort_values('sep_arcsec')
                print(df.head(8).to_string(max_colwidth=25)[:4000])
                if rad == 10:
                    df.to_csv(os.path.join(OUT, '%s_2mass_10.csv' % name), index=False)

# VPHAS control around A
try:
    r = v.query_region(A, radius=90*u.arcsec, catalog='II/386/vphasplus32')
    print('=== VPHAS control tables', len(r))
    for t in r:
        df = t.to_pandas()
        print('n', len(df), 'cols', list(df.columns))
        if len(df):
            df['sep_arcsec'] = A.separation(SkyCoord(df['RAJ2000'].values, df['DEJ2000'].values, unit='deg')).arcsec
            df = df.sort_values('sep_arcsec')
            df.to_csv(os.path.join(OUT, 'A_vphasplus_90.csv'), index=False)
            print(df.head(10).to_string(max_colwidth=25)[:3000])
            # summary of good rows
            good = df[(df['r2ap3'].notna()) & (df['Haap3'].notna()) & (df['iap3'].notna()) & (df['prim']==1)]
            print('good prim rows', len(good))
            print('r-Ha quantiles', good['r2ap3'].sub(good['Haap3']).describe(percentiles=[.05,.5,.95]).to_string())
            print('r-i quantiles', good['r2ap3'].sub(good['iap3']).describe(percentiles=[.05,.5,.95]).to_string())
except Exception as e:
    print('ERR VPHAS ctrl', repr(e))

# IPHAS control around B
try:
    r = v.query_region(B, radius=120*u.arcsec, catalog='II/321/iphas2')
    print('=== IPHAS control tables', len(r))
    for t in r:
        df = t.to_pandas()
        print('n', len(df), 'cols', list(t.colnames))
        if len(df):
            df['sep_arcsec'] = B.separation(SkyCoord(df['RAJ2000'].values, df['DEJ2000'].values, unit='deg')).arcsec
            df = df.sort_values('sep_arcsec')
            df.to_csv(os.path.join(OUT, 'B_iphas_120.csv'), index=False)
            print(df.head(10).to_string(max_colwidth=25)[:3000])
            good = df[(df['r'].notna()) & (df['ha'].notna()) & (df['i'].notna()) & (df['rErr']<0.2) & (df['haErr']<0.2)]
            print('good rows', len(good))
            print('r-Ha quantiles', good['r'].sub(good['ha']).describe(percentiles=[.05,.5,.95]).to_string())
            print('r-i quantiles', good['r'].sub(good['i']).describe(percentiles=[.05,.5,.95]).to_string())
except Exception as e:
    print('ERR IPHAS ctrl', repr(e))
