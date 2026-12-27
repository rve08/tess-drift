from obs_get import *
from datetime import datetime
import json
def scatter(a):
    return 1.4826*np.median(abs(a-np.median(a)))
def aggr(t,y):
    days=np.floor(np.array(t)+.5)
    d=np.unique(days)
    return d,np.array([np.median(y[days==day]) for day in d])
def gaia_test(path):
    with open(path) as f:d=[a for a in csv.DictReader(f) if a['g_mag'] and int(a['g_n_obs'])>=6 and float(a['g_flux_over_error'] or 0)>100 and a['transit_proc_flags']=='564']
    if not d:return (False,0,0,0)
    t,y=np.array([[float(a[k]) for k in ['g_obs_time','g_mag']] for a in d]).T
    t,y=aggr(t,y)
    s=scatter(y); out=max(abs(y-np.median(y)))
    return len(y)>=30 and s<.012 and out<=.05,len(y),s,out
def asas_test(path):
    with open(path) as f:d=[a for a in csv.DictReader(s for s in f if not s.startswith('#')) if a['band']=='g' and a['detected']=='1' and a['quality']=='0' and 0<float(a['mag_err'] or 0)<.08]
    if not d:return (False,0,0,0,0,0)
    t,y=np.array([[float(a[k]) for k in ['bjd','mag']] for a in d]).T
    t,y=aggr(t,y)
    s=scatter(y); span=np.ptp(np.percentile(y,[5,95]))
    delta=abs(np.median(y[:max(1,len(y)//4)])-np.median(y[-max(1,len(y)//4):]))
    deep=y>np.median(y)+.12
    ok=len(y)>=100 and s<.04 and span<.12 and delta<=.04 and not np.any(deep[1:]&deep[:-1]&(np.diff(t)<=7))
    return ok,len(y),s,span,delta,np.median(y)
def fetch(name,route,params):
    path=O/name
    if not path.exists():
        ledger=C/'asas_requests.txt'
        if ledger.exists() and len(ledger.read_text().splitlines())>=100:raise RuntimeError('team quota')
        if datetime.now()<datetime(2026,12,26,1,0,30):raise RuntimeError('before shared reset')
        with ledger.open('a') as f:print(datetime.now(),name,file=f)
        r=requests.get('https://asassn-v3.ifa.hawaii.edu/v3/stars/'+route,params=params,timeout=140)
        if r.status_code!=200:raise ValueError((r.status_code,r.text[:150]))
        path.write_bytes(r.content)
        time.sleep(16)
    return path
def resolve(r):
    u=r['source_id']
    d=json.loads(fetch(u+'.json','cone',dict(ra=r['ra'],dec=r['dec'],r=8)).read_bytes())
    match=sorted(d['rows'],key=lambda a:float(a['sep_arcsec']))
    if not match or float(match[0]['sep_arcsec'])>3:return None
    sid=str(match[0]['star_id'])
    return sid,fetch('a'+sid+'.csv',sid+'/lc',dict(format='csv'))
def main():
    use='get' in sys.argv
    if use:
        while datetime.now()<datetime(2026,12,26,1,0,30):time.sleep(10)
    count=0;rows=[]
    for r in targets():
        u=r['source_id'];path=O/(u+'.csv')
        if not path.exists():continue
        ok,n,s,exc=gaia_test(path)
        a=[u,r['ra'],r['dec'],r['phot_g_mean_mag'],r['bp_rp'],int(ok),n,s,exc]
        if ok and (use or (O/(u+'.json')).exists()):
            try:
                match=resolve(r)
                if match is None:raise LookupError('no counterpart')
                sid,lc=match
                yes,*checks=asas_test(lc)
                a+=[sid,int(yes),*checks]
                count+=int(yes)
            except Exception as e:
                with open('failed.csv','a',newline='') as f:csv.writer(f).writerow([u,'','','guide ASAS',str(e)[:180]])
                if not isinstance(e,LookupError):raise
        print(u,int(ok),n,round(s,4),round(exc,4),a[9:],flush=True)
        rows.append(a)
        if count==7:break
    with open('obs_stars.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow('source_id ra dec G BP_RP Gaia_pass nG sG excursion star_id ASAS_pass ng sg span drift g'.split());w.writerows(rows)
if __name__=='__main__':main()

