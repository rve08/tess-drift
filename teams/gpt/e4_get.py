import requests,csv,json,sys
from pathlib import Path
import no_tap as nt
D=nt.C=Path('cache/e4');D.mkdir(exist_ok=True)
T=['353151196','270848701','396654438','431878376']
P=[133.7,42.96,143.42,1175.5]
def fail(i,k,e):
 with open('failed.csv','a',newline='') as h:csv.writer(h).writerow([T[i],'','',k,str(e)[:160]])
 print(i,k,str(e)[:150],flush=True)
def targets():
 f=D/'tic.json'
 if not f.exists():
    req=dict(service='Mast.Catalogs.Filtered.Tic',params=dict(columns='ID,ra,dec,Tmag',filters=[dict(paramName='ID',values=T)]),format='json',pagesize=100,page=1)
    a=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(req)},timeout=100)
    print(a.text[:350],flush=True)
    if a.json()['status']=='COMPLETE':f.write_bytes(a.content)
 q={str(r['ID']):r for r in json.loads(f.read_bytes())['data']}
 return [q[t] for t in T]
if __name__=='__main__':
 a=targets();print(T,flush=True)
 if 'gaia' in sys.argv:
    cond=' OR '.join(f"1=contains(point('ICRS',ra,dec),circle('ICRS',{r['ra']},{r['dec']},0.001))" for r in a)
    nt.tap('SELECT source_id,ra,dec,phot_g_mean_mag,parallax FROM gaiadr4.gaia_source WHERE '+cond,'sources',True)
    ids=','.join(r['source_id'] for r in csv.DictReader(open(D/'sources.csv')))
    for name in ['vari_eclipsing_binary','nss_two_body_orbit','nss_two_body_orbit_supp','nss_multiple_orbits']:
        try:nt.tap(f'SELECT * FROM gaiadr4.{name} WHERE source_id IN ({ids})',name,True)
        except Exception as e:print(e)
 if 'tess' in sys.argv:
    import des_cut as cut
    cut.D=D
    with cut.ThreadPoolExecutor(4) as pool:
        q=list(pool.map(cut.query,[dict(source_id=t,ra_g=r['ra'],dec_g=r['dec']) for t,r in zip(T,a)]))
        list(pool.map(cut.fetch,[v for u in q for v in u]))

