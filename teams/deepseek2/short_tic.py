from astroquery.mast import Catalogs
for tic in ['249892331','143603179']:
 c=Catalogs.query_criteria(catalog='TIC',ID=tic); r=c.to_pandas().iloc[0]; print('\n===',tic)
 for k in ['ID','ra','dec','Tmag','GAIA','TWOMASS','ALLWISE','TYC','UCAC','Vmag','Teff','rad','mass','d','plx','e_plx','logg','contratio','numcont','lum','ebv']:
  print(' ',k,'=',r[k])
