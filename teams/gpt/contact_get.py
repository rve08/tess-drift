import no_tap as nt
from no_tap import *
from concurrent.futures import ThreadPoolExecutor
d=nt.C=Path('cache/contact');d.mkdir(exist_ok=True)
sid='270031882460719360'
def err(k,e):
    with open('failed.csv','a',newline='') as h:csv.writer(h).writerow(['322159738','','',k,str(e)[:200]])
    print('fail',k,str(e)[:300],flush=True)
def dl(url,params,name):
    f=d/name
    if not f.exists():
        r=requests.get(url,params=params,timeout=240)
        r.raise_for_status()
        print(name,len(r.content),r.content[:50],flush=True)
        if r.content.startswith(b'<'):raise ValueError(r.text[:200])
        f.write_bytes(r.content)
    return f
def do(k):
    try:
        if k=='gaia':
            for n,q in [('source','select * from gaiadr4.gaia_source where source_id='+sid),('orbit','select * from gaiadr4.nss_two_body_orbit where source_id='+sid),('near',f"select source_id,ra,dec,phot_g_mean_mag,bp_rp,ruwe,parallax from gaiadr4.gaia_source where 1=contains(point('ICRS',ra,dec),circle('ICRS',{ra},{dec},0.04))")]:
                try:tap(q,n,False)
                except Exception as e:err(n,e)
        if k=='ztf':dl('https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves',dict(POS=f'CIRCLE {ra} {dec} 0.0007',FORMAT='csv'),'ztf.csv')
        if k=='sectors':
            import json
            url='https://mast.stsci.edu/tesscut/api/v0.1/'
            cat=dl(url+'sector',dict(ra=ra,dec=dec),'sectors.json')
            secs=[int(r['sector']) for r in json.loads(cat.read_bytes())['results']]
            print(secs,flush=True)
            def cut(s):
                try:dl(url+'astrocut',dict(ra=ra,dec=dec,x=17,y=17,units='px',sector=s),f's{s}.zip')
                except Exception as e:err('cut'+str(s),e)
            with ThreadPoolExecutor(3) as pool:list(pool.map(cut,sorted(secs,key=lambda s:s!=19)))
    except Exception as e:err(k,e)
ra,dec=86.38071,58.98942
if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:list(pool.map(do,sys.argv[1:] or ['gaia','sectors','ztf']))
