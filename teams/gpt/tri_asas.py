from tri_light import *
from obs_stars import fetch,O,datetime,time,json
def light_path(tic):
    dest=Path('cache/tri')/tic
    if not (dest/'obs.json').exists():raise ValueError('TESS first')
    # use target coordinates from MAST headers
    f=next(file for k,file,v in products(tic) if file.exists())
    h=fits.getheader(f)
    ra,dec=h['RA_OBJ'],h['DEC_OBJ']
    print(ra,dec,flush=True)
    name='tic'+tic+'.json'
    d=json.loads(fetch(name,'cone',dict(ra=ra,dec=dec,r=15)).read_bytes())
    match=sorted(d['rows'],key=lambda a:float(a['sep_arcsec']))
    if not match or float(match[0]['sep_arcsec'])>5:raise ValueError('no counterpart')
    sid=str(match[0]['star_id']);print(match[0],flush=True)
    return fetch('a'+sid+'.csv',sid+'/lc',dict(format='csv'))
def get_asas(tic):
    with open(light_path(tic)) as f:d=[a for a in csv.DictReader(s for s in f if not s.startswith('#')) if a['detected']=='1' and a['quality']=='0' and 0<float(a['mag_err'] or 0)<.1]
    result=[]
    for band in ['V','g']:
        sub=[a for a in d if a['band']==band]
        if len(sub)<50:continue
        for cam in sorted(set(a['camera'] for a in sub)):
            a=[r for r in sub if r['camera']==cam]
            if len(a)<20:continue
            t,m,e=np.array([[float(r[j]) for j in ('bjd','mag','mag_err')] for r in a]).T
            v=10**(-.4*(m-np.median(m)))
            for night in np.unique(np.floor(t+.5)):
                k=np.floor(t+.5)==night
                result.append([band,cam,np.median(t[k])-2457000,np.median(v[k]),np.hypot(.01,np.median(e[k])/np.sqrt(sum(k)))])
    with open('tri_asas'+tic+'.csv','w',newline='') as h:
        w=csv.writer(h);w.writerow('band camera btjd y err'.split());w.writerows(result)
    print(len(result))
if __name__=='__main__':
    tic=sys.argv[1]
    while datetime.now()<datetime(2026,12,26,1,1):time.sleep(10)
    get_asas(tic)
