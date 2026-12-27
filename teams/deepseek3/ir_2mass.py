import requests
RA, DEC = 9.490717619498879, 60.373201233679865

# IRSA Gator for the 2MASS All-Sky PSC
url = 'https://irsa.ipac.caltech.edu/cgi-bin/Gator/nph-query'
params = dict(catalog='twomass_psc', spatial='cone', objstr=f'{RA} {DEC}', radius=30,
              outfmt=1, selcol='ra,dec,clat,clon,designation,j_m,j_cmsig,h_m,h_cmsig,k_m,ks_cmsig,ph_qual,cc_flg')
r = requests.get(url, params=params, timeout=120)
print(r.status_code, len(r.text))
print(r.text[:4000])
open('teams/deepseek3/cache/irsa_twomass_gator.tbl', 'w').write(r.text)
