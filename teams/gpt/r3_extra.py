from r3_gaia import *
from concurrent.futures import ThreadPoolExecutor
def check(tab):
    try:
        ids=','.join(r['source_id'] for r in read(folder/'fields.csv'))
        tap(f"SELECT * FROM gaiadr4.{tab} WHERE source_id IN ({ids})",tab,True)
    except Exception as exc:print(str(exc)[:400])
if __name__=='__main__':
    with ThreadPoolExecutor(2) as pool:list(pool.map(check,['nss_two_body_orbit_supp','nss_multiple_orbits','nss_multiple_orbits_supp','nss_acceleration_astro_supp']))
