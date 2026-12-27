from astroquery.mast import Catalogs
for tic in ['238878215','76748236']:
 c=Catalogs.query_criteria(catalog='TIC',ID=tic)
 r=c.to_pandas().iloc[0]; print(tic, {k:r[k] for k in ['TIC','HIP','TYC','UCAC','TWOMASS','SDSS','ALLWISE','GAIA','APASS','KIC','Vmag','Bmag','Tmag','Teff','logg','rad','mass','plx','d','ebv'] if k in r})
