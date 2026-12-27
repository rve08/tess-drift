import requests
RA, DEC = 9.490717619498879, 60.373201233679865

urls = [
    ('vizier', 'https://vizier.cds.unistra.fr/viz-bin/asu-tsv', dict(
        **{'-source': 'II/246/out', '-c': f'{RA} {DEC}', '-c.rs': '20',
           '-out': 'RAJ2000,DEJ2000,Jmag,e_Jmag,Hmag,e_Hmag,Kmag,e_Kmag,Qflg', '-out.max': '20'})),
    ('vizier_cds', 'https://vizier.cds.unistra.fr/viz-bin/asu-tsv', dict(
        **{'-source': 'II/328/allwise', '-c': f'{RA} {DEC}', '-c.rs': '20',
           '-out': 'RAJ2000,DEJ2000,W1mag,e_W1mag,W2mag,e_W2mag,W3mag,e_W3mag,W4mag,e_W4mag', '-out.max': '20'})),
]
for name, url, params in urls:
    try:
        r = requests.get(url, params=params, timeout=90)
        print('===', name, r.status_code, len(r.text))
        print(r.text[:1500])
        open(f'teams/deepseek3/cache/vizier_{name}.tsv', 'w').write(r.text)
    except Exception as e:
        print(name, 'ERR', repr(e)[:300])
