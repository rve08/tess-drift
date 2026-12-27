import pandas as pd, numpy as np, os
from astropy.coordinates import SkyCoord
import astropy.units as u
OUT = 'cache/disc_spectra/phot'
targets = {'A': SkyCoord(150.6916509141691, -52.30277619958889, unit='deg'),
           'B': SkyCoord(9.490717619498879, 60.373201233679865, unit='deg')}

for name, c in targets.items():
    print('\n================', name, '================')
    for cat in ['twomass_psc', 'allwise_p3as_psd', 'akari_irc', 'akari_fis']:
        p = os.path.join(OUT, '%s_%s_wide.csv' % (name, cat)) if cat in ['twomass_psc','allwise_p3as_psd','akari_irc'] else os.path.join(OUT, '%s_%s.csv' % (name, cat))
        if not os.path.exists(p): p = os.path.join(OUT, '%s_%s.csv' % (name, cat))
        if not os.path.exists(p): continue
        df = pd.read_csv(p)
        print('---', cat, 'rows wide?', p, df.shape)
        if len(df)==0: continue
        sep = c.separation(SkyCoord(df['ra'].values, df['dec'].values, unit='deg')).arcsec if 'ra' in df.columns else c.separation(SkyCoord(df['RAJ2000'].values, df['DEJ2000'].values, unit='deg')).arcsec
        df = df.assign(sep_arcsec=sep).sort_values('sep_arcsec')
        if cat == 'twomass_psc':
            cols = ['designation' if 'designation' in df.columns else '2MASS','ra','dec','j_m','e_j_m','h_m','e_h_m','k_m','e_k_m','ph_qual','sep_arcsec']
        elif cat == 'allwise_p3as_psd':
            cols = ['designation','ra','dec','w1mpro','w1sigmpro','w2mpro','w2sigmpro','w3mpro','w3sigmpro','w4mpro','w4sigmpro','ph_qual','cc_flags','ext_flg','var_flg','sep_arcsec']
        elif cat == 'akari_irc':
            cols = ['objname','ra','dec','flux09','ferr09','fqual09','flux18','ferr18','fqual18','sep_arcsec']
        elif cat == 'akari_fis':
            cols = ['objname','ra','dec','flux90','ferr90','flux140','ferr140','sep_arcsec']
        else: cols=[]
        cols = [x for x in cols if x in df.columns]
        print(df.head(6)[cols].to_string(max_colwidth=30))
        if cat == 'allwise_p3as_psd' and len(df):
            r0=df.iloc[0]
            print('allwise flux cols sample:', {k:r0[k] for k in df.columns if 'flux' in k.lower() or 'nm' in k.lower()})
