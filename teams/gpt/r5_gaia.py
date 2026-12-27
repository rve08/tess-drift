from r5_data import *
import r3_tap
r3_tap.folder=root
def query(t):
    name,q=t
    if not (root/(name+'.csv')).exists():
        try:r3_tap.tap(q,name,True)
        except Exception as e:print(name,str(e)[:330],flush=True)
def cat(tic):
    r=stars[tic]
    try:
        m=mast('tic'+tic,'Mast.Catalogs.Tic.Cone',dict(ra=float(r['ra']),dec=float(r['dec']),radius=.04))
        print(tic,len(m))
    except Exception as e:print(str(e)[:250])
if __name__=='__main__':
    cones=' OR '.join(f"1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r['ra']},{r['dec']},0.013))" for r in stars.values())
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(cat,ids))
        list(pool.map(query,[(dr,f'SELECT * FROM gaia{dr}.gaia_source WHERE '+cones) for dr in ['dr4','dr3']]))
        if (root/'dr4.csv').exists():
            sid=','.join(r['source_id'] for r in read(root/'dr4.csv'))
            list(pool.map(query,[(k,f'SELECT * FROM gaiadr4.{k} WHERE source_id IN ({sid})') for k in ['nss_two_body_orbit','nss_acceleration_astro','nss_two_body_orbit_supp','nss_multiple_orbits']]))
