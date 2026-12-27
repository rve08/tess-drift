import pandas as pd, numpy as np

# Key numbers used in disc_spectra.md.  Sources: cache/disc_spectra/gaia/*.csv,
# cache/disc_spectra/phot/*, cache/disc_spectra/survey/*, cache/disc_spectra/clusters/*.
rows = [
 dict(star='A', tic='135917659', gaia_dr4_id='5404908173836312448',
      ra=150.6916509, dec=-52.3027762, teff_gspphot_K=7612.8, logg_gspphot=3.5515,
      radius_gspphot_rsun=4.0654, mass_gspphot_msun=2.1645,
      age_gspphot_gyr=0.9333, age_gspphot_lower_gyr=0.9099, age_gspphot_upper_gyr=0.9543,
      age_flame_gyr=0.7088, age_flame_lower_gyr=0.6635, age_flame_upper_gyr=0.7638,
      lum_flame_lsun=51.50, av_gspphot=1.691, ag_gspphot=1.491,
      distance_gspphot_pc=1955.7, parallax_mas=0.483792, parallax_err_mas=0.008326,
      pmra_mas_yr=-9.319334, pmdec_mas_yr=6.137716,
      ew_halpha_nm=0.266978, ew_halpha_err_nm=0.078459, ew_halpha_model_nm=0.268891,
      halpha_emission_prob=0.048,
      halpha_survey='VPHAS+ DR3.2', r_minus_ha_survey=0.112,
      r_minus_i_survey=0.245, note='VPHAS+ has 2 independent rows at 0.126/0.152 arcsec: r-Ha=0.1046 and 0.1198; no H-alpha excess (25th-48th percentile of matched field stars).'),
 dict(star='B', tic='284435532', gaia_dr4_id='427087807010098048',
      ra=9.4907176, dec=60.3732012, teff_gspphot_K=8302.2, logg_gspphot=3.6727,
      radius_gspphot_rsun=3.4091, mass_gspphot_msun=2.0086,
      age_gspphot_gyr=1.0165, age_gspphot_lower_gyr=0.9736, age_gspphot_upper_gyr=1.0433,
      age_flame_gyr=0.7126, age_flame_lower_gyr=0.6742, age_flame_upper_gyr=0.8100,
      lum_flame_lsun=49.85, av_gspphot=1.985, ag_gspphot=1.7655,
      distance_gspphot_pc=1884.8, parallax_mas=0.477009, parallax_err_mas=0.010126,
      pmra_mas_yr=0.094490, pmdec_mas_yr=-0.973821,
      ew_halpha_nm=0.289510, ew_halpha_err_nm=0.084796, ew_halpha_model_nm=0.359138,
      halpha_emission_prob=0.046,
      halpha_survey='IPHAS DR2', r_minus_ha_survey=0.24,
      r_minus_i_survey=0.47, note='IPHAS r-Ha=0.24 is at the 33rd percentile of r-i-matched field stars; no H-alpha excess.'),
]
pd.DataFrame(rows).to_csv('disc_spectra_summary.csv', index=False)

phot = [
 ('A','Gaia DR4 G',13.366152,None,'Gaia DR4 gaia_source'),
 ('A','Gaia DR4 BP',13.792281,None,'Gaia DR4 gaia_source'),
 ('A','Gaia DR4 RP',12.747665,None,'Gaia DR4 gaia_source'),
 ('A','2MASS J',11.970,0.023,'VizieR II/246/out, 0.21 arcsec, Q=AAA'),
 ('A','2MASS H',11.682,0.023,'VizieR II/246/out, 0.21 arcsec, Q=AAA'),
 ('A','2MASS Ks',11.584,0.024,'VizieR II/246/out, 0.21 arcsec, Q=AAA'),
 ('A','AllWISE W1',11.533,0.023,'IRSA allwise_p3as_psd, 0.23 arcsec'),
 ('A','AllWISE W2',11.517,0.021,'IRSA allwise_p3as_psd, 0.23 arcsec'),
 ('A','AllWISE W3',11.245,0.121,'IRSA allwise_p3as_psd, 0.23 arcsec'),
 ('B','Gaia DR4 G',13.626659,None,'Gaia DR4 gaia_source'),
 ('B','Gaia DR4 BP',14.04725,None,'Gaia DR4 gaia_source'),
 ('B','Gaia DR4 RP',13.006925,None,'Gaia DR4 gaia_source'),
 ('B','2MASS J',12.081,0.027,'VizieR II/246/out, 0.05 arcsec, Q=AAA'),
 ('B','2MASS H',11.799,0.030,'VizieR II/246/out, 0.05 arcsec, Q=AAA'),
 ('B','2MASS Ks',11.684,0.022,'VizieR II/246/out, 0.05 arcsec, Q=AAA'),
 ('B','AllWISE W1',11.589,0.023,'IRSA allwise_p3as_psd, 0.08 arcsec'),
 ('B','AllWISE W2',11.548,0.021,'IRSA allwise_p3as_psd, 0.08 arcsec'),
 ('B','AllWISE W3',10.780,0.058,'IRSA allwise_p3as_psd, 0.08 arcsec'),
 ('B','AllWISE W4',9.704,0.537,'IRSA allwise_p3as_psd, 0.08 arcsec, ph_qual C'),
]
pd.DataFrame(phot, columns=['star','band','mag','err_mag','source']).to_csv('disc_spectra_photometry.csv', index=False)

# Excess flux densities relative to Ks-normalised blackbody (from disc_spectra_ir_fit.py)
excess = [
 ('A','J',0.023,3.0031,2.47),('A','H',0.023,2.0830,2.44),('A','Ks',0.024,0.0,0.0),
 ('A','W1',0.023,-0.9482,-3.55),('A','W2',0.021,-0.7965,-5.48),('A','W3',0.121,0.0681,0.59),
 ('B','J',0.027,2.9866,2.37),('B','H',0.030,1.6398,1.79),('B','Ks',0.022,0.0,0.0),
 ('B','W1',0.023,-0.5723,-2.38),('B','W2',0.021,-0.4580,-3.52),('B','W3',0.058,0.7043,8.22),
 ('B','W4',0.537,0.8586,1.57),
]
pd.DataFrame(excess, columns=['star','band','err_mag','excess_mJy_vs_Ks_BB','excess_sigma']).to_csv('disc_spectra_ir_excess.csv', index=False)
print('wrote disc_spectra_summary.csv, disc_spectra_photometry.csv, disc_spectra_ir_excess.csv')
