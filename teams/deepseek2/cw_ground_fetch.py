"""66-ds2-a independent ground photometry fetch. ASAS-SN hard cap: 4 requests here."""
from __future__ import annotations
import json, pathlib, time
import pandas as pd, requests
TEAM=pathlib.Path(__file__).resolve().parent
OUT=TEAM/'cache'/'contact_weight'; (OUT/'ground').mkdir(parents=True,exist_ok=True)
LOG=OUT/'ground'/'requests.log'
AS='https://asassn-v3.ifa.hawaii.edu/v3'
GAIA='270031882460719360'; TIC=322159738
RA,DEC=86.38077004716996,58.989389265345146
S=requests.Session(); S.headers.update({'User-Agent':'tess-drift-deepseek2/1.0 (contact-weight research)'})
state={'asassn_requests':0}
def log(x):
    s=time.strftime('%H:%M:%S')+' '+str(x); print(s,flush=True)
    with open(LOG,'a',encoding='utf-8') as h: h.write(s+'\n')
def req(url,name,**kw):
    p=OUT/'ground'/name
    if p.exists() and p.stat().st_size>20:
        log('cached '+name); return p.read_bytes()
    for k in range(2):
        try:
            r=S.get(url,timeout=(25,180),**kw)
            log(f'GET {url} {r.status_code} {len(r.content)}')
            if r.status_code==200 and len(r.content)>20:
                p.write_bytes(r.content); return r.content
            log(r.text[:200])
        except Exception as e: log(repr(e)[:200])
        time.sleep(3)
    return None

def as_req(url,name,**kw):
    if state['asassn_requests']>=4:
        log('ASAS-SN cap reached'); return None
    state['asassn_requests']+=1
    p=OUT/'ground'/name
    try:
        r=S.get(url,timeout=(30,240),**kw)
        log(f'ASASSN_REQUEST#{state["asassn_requests"]} {url} status {r.status_code} bytes {len(r.content)}')
        if r.status_code==200 and len(r.content)>20:
            p.write_bytes(r.content); return r.content
        log(r.text[:250])
    except Exception as e: log('ASASSN ERR '+repr(e)[:200])
    return None

b=as_req(AS+'/resolve',f'asassn_resolve_{GAIA}.json',params={'q':f'DR4 {GAIA}'})
sid=None
if b:
    j=json.loads(b); log('resolve keys '+str(list(j))); cand=j.get('candidates') or []
    log('resolve candidates '+str(cand[:2]))
    if cand:
        # prefer the exact DR4 id candidate, otherwise the first
        pick=next((c for c in cand if str(c.get('gaia_dr4',''))==GAIA),cand[0])
        sid=pick.get('star_id') or pick.get('id')
if sid is not None:
    b=as_req(AS+f'/stars/{sid}/lc',f'asassn_lc_{sid}.csv',params={'format':'csv','cols':'full'})
    if b:
        p=OUT/'ground'/f'asassn_lc_{sid}.csv'
        try:
            d=pd.read_csv(p,comment='#'); log('ASASSN LC shape '+str(d.shape)+' cols '+str(list(d.columns)))
            log(d.head(2).to_string())
        except Exception as e: log('ASASSN parse '+str(e)+' head '+str(b[:100]))

# ZTF public light-curve service (IRSA), one request; cone 0.5 arcsec
url='https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves'
params={'POS':f'CIRCLE {RA} {DEC} 0.00014','FORMAT':'CSV','BAD_CATFLAGS_MASK':'32768'}
b=req(url,'ztf_lightcurve.csv',params=params)
if b:
    try:
        d=pd.read_csv(OUT/'ground'/'ztf_lightcurve.csv',comment='#')
        log('ZTF shape '+str(d.shape)+' cols '+str(list(d.columns))[:25])
    except Exception as e: log('ZTF parse '+str(e)+' head '+str(b[:160]))
