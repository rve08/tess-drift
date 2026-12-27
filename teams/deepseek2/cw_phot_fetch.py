"""66-ds2-a: catalog photometry and TESS product listing for TIC 322159738."""
from __future__ import annotations
import io, json, pathlib, time
import pandas as pd, requests

OUT=pathlib.Path(__file__).resolve().parent/'cache'/'contact_weight'
OUT.mkdir(parents=True,exist_ok=True)
LOG=OUT/'phot_requests.log'
S=requests.Session(); S.headers.update({'User-Agent':'tess-drift-deepseek2/1.0 (contact-weight research)'})
RA,DEC=86.38077004716996,58.989389265345146

def log(x):
    s=time.strftime('%H:%M:%S')+' '+str(x); print(s,flush=True)
    with open(LOG,'a',encoding='utf-8') as h: h.write(s+'\n')

def req(method,url,*,name,timeout=(20,150),retries=3,**kw):
    dest=OUT/name
    if dest.exists() and dest.stat().st_size>20:
        log('cached '+name); return dest.read_bytes()
    for k in range(retries):
        try:
            r=S.request(method,url,timeout=timeout,**kw)
            log(f'{method} {url} {r.status_code} {len(r.content)}')
            if r.status_code==200 and len(r.content)>20:
                dest.write_bytes(r.content); return r.content
            log(r.text[:220])
        except Exception as e: log(type(e).__name__+': '+str(e)[:160])
        time.sleep(3*(k+1))
    return None

TAPS={
 'vizier':'https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync',
 'irsa':'https://irsa.ipac.caltech.edu/TAP/sync',
}
def tap(base,sql,name):
    b=req('GET',TAPS[base],name=name,params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=(25,180),retries=4)
    if b:
        try:
            d=pd.read_csv(io.BytesIO(b)); log(f'{name}: {d.shape} {list(d.columns)[:10]}'); return d
        except Exception as e: log(f'{name} parse {e}; head {b[:120]!r}')
    return None

# MAST CAOM (one POST request)
if not (OUT/'mast_products.csv').exists() or (OUT/'mast_products.csv').stat().st_size<1000:
    cols=('obs_id,obs_collection,target_name,sequence_number,provenance_name,s_ra,s_dec,'
          'dataproduct_type,t_exptime,dataURL,obsid')
    rq={'service':'Mast.Caom.Filtered','format':'json','pagesize':2000,
        'params':{'columns':cols,'filters':[{'paramName':'target_name','values':['322159738']},
                                            {'paramName':'dataproduct_type','values':['timeseries']}]}}
    b=req('POST','https://mast.stsci.edu/api/v0/invoke',name='mast_products.json',data={'request':json.dumps(rq)},timeout=(30,180))
    if b:
        try:
            d=pd.DataFrame(json.loads(b).get('data',[])); d.to_csv(OUT/'mast_products.csv',index=False)
            log('MAST rows '+str(len(d))); log(d.groupby(['provenance_name','t_exptime']).size().to_dict())
        except Exception as e: log('MAST parse '+str(e))

# 2MASS point source catalogue, via VizieR
sql=(f'SELECT * FROM "II/246/out" WHERE 1=CONTAINS(POINT(\'ICRS\',RAJ2000,DEJ2000),'
     f'CIRCLE(\'ICRS\',{RA},{DEC},0.005))')
tap('vizier',sql,'twomass_vizier.csv')
# WISE/AllWISE, via VizieR; 5 arcsec is far larger than intended match and lets us inspect blends
sql=(f'SELECT * FROM "II/328/allwise" WHERE 1=CONTAINS(POINT(\'ICRS\',RAJ2000,DEJ2000),'
     f'CIRCLE(\'ICRS\',{RA},{DEC},0.005))')
tap('vizier',sql,'allwise_vizier.csv')
# IRSA fallback
sql=(f'SELECT * FROM twomass_psc WHERE CONTAINS(POINT(\'ICRS\',ra,dec),CIRCLE(\'ICRS\',{RA},{DEC},0.005))=1')
tap('irsa',sql,'twomass_irsa.csv')
sql=(f'SELECT * FROM allwise_p3as_psd WHERE CONTAINS(POINT(\'ICRS\',ra,dec),CIRCLE(\'ICRS\',{RA},{DEC},0.005))=1')
tap('irsa',sql,'allwise_irsa.csv')
