import requests
from urllib.parse import quote

RA, DEC = 9.490717619498879, 60.373201233679865
RAD = 15.0 / 3600.0

queries = {
 'twomass': f"""SELECT designation, ra, dec, j_m, j_cmsig, h_m, h_cmsig, k_m, ks_cmsig, ph_qual
 FROM twomass_psc
 WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {RA}, {DEC}, {RAD})) = 1""",
 'allwise': f"""SELECT designation, ra, dec, w1mpro, w1sigmpro, w2mpro, w2sigmpro,
 w3mpro, w3sigmpro, w4mpro, w4sigmpro, w1mpro_ep, w2mpro_ep
 FROM allwise_p3as_psd
 WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {RA}, {DEC}, {RAD})) = 1""",
}

for name, q in queries.items():
    url = 'https://irsa.ipac.caltech.edu/TAP/sync'
    try:
        r = requests.get(url, params=dict(QUERY=q, FORMAT='CSV'), timeout=120)
        print('===', name, r.status_code, len(r.text))
        print(r.text[:3000])
        open(f'teams/deepseek3/cache/irsa_{name}.csv', 'w').write(r.text)
    except Exception as e:
        print(name, 'ERROR', repr(e)[:300])
