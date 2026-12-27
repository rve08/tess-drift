from no_score import *
import re,tarfile,urllib.parse
from obs_stars import resolve
from datetime import datetime
import concurrent.futures as cf
Z=C/'ground';Z.mkdir(exist_ok=True)
def targets():
    index={r['source_id']:r for r in csv.DictReader(open('no_queue.csv'))}
    rr=list(csv.DictReader(open('no_scores.csv')))
    assert len(rr)>=3000-100
    return [dict(index[r['source_id']],**r) for r in rr if r['control']=='0'][:30]
def paper():
    p=Path('../grok/cache/dark_disc/arxiv/2507.19594.src')
    z=tarfile.open(p)
    text=z.extractfile('main.tex').read().decode(errors='ignore').replace('$','')
    a={}
    for s in text.splitlines():
        if '&' not in s:continue
        row=[j.strip() for j in s.split('&')]
        if len(row)>3 and re.match(r'J\d{6}',row[0]):
            try:
                ra,dec=map(float,row[1:3])
                if ra>0 and abs(dec)<90:a[row[0]]=(ra,dec)
            except ValueError:pass
    a['ASASSN-24fw']=(106.3291,6.2054)
    return a
def sep(r,ra,dec):
    x=((float(r['ra'])-float(ra)+180)%360-180)*np.cos(np.deg2rad(float(dec)))
    return 3600*np.hypot(x,float(r['dec'])-float(dec))
def download(r,kind):
    u=r['source_id'];ra=r['ra'];dec=r['dec']
    dest=Z/(u+'.'+kind)
    if dest.exists():return True
    if kind=='ztf':
        urls=['https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves']
        params=dict(POS=f'CIRCLE {ra} {dec} {2.5/3600:.8f}',FORMAT='CSV',BAD_CATFLAGS_MASK=32768)
    elif kind=='zen':
        urls=['https://zenodo.org/api/records']
        params=dict(q='"'+u+'" OR "J'+jname(r)+'"',size=5)
    else:
        urls=['https://vizier.'+h+'/viz-bin/asu-tsv' for h in ['cfa.harvard.edu','cds.unistra.fr']]
        params={'-source':{'vsx':'B/vsx/vsx','asas':'II/366/catv2021'}[kind],'-c':f'{ra} {dec}','-c.rs':30,'-out.max':50}
    for url in urls:
        try:
            a=requests.get(url,params=params,timeout=100)
            a.raise_for_status()
            if kind=='zen':
                if 'hits' not in a.json():raise ValueError('bad json')
            elif kind=='ztf':
                if not a.text.strip().startswith('oid,'):raise ValueError(a.text[:160])
            elif '#INFO' not in a.text or '#ERROR' in a.text:raise ValueError(a.text[:160])
            dest.write_bytes(a.content);return True
        except Exception as e:reason=str(e)[:160]
    print('fail',u,kind,reason,flush=True)
    with open('failed.csv','a',newline='') as h:csv.writer(h).writerow([u,'','',kind,reason])
    return False
def jname(r):
    def digits(d):
        s=int(d*3600)
        return '%02d%02d%02d'%(s//3600,(s//60)%60,s%60)
    return digits(float(r['ra'])/15)+('+' if float(r['dec'])>=0 else '-')+digits(abs(float(r['dec'])))
def matches(r,kind):
    path=Z/(r['source_id']+'.'+kind)
    if not path.exists():return None
    lines=[x for x in path.read_text(encoding='utf-8',errors='replace').splitlines() if x.strip() and not x.startswith('#')]
    if not lines:return []
    out=[]
    for a in csv.DictReader(lines,delimiter='\t'):
        try:
            d=sep(r,a['RAJ2000'],a['DEJ2000'])
            if d<12:out.append((d,(a.get('Name') or a.get('ASASSN-V') or '').strip(),a['Type'].strip(),(a.get('Period') or a.get('Per') or '').strip()))
        except (ValueError,TypeError,KeyError):continue
    return sorted(out)
def ztf(r):
    path=Z/(r['source_id']+'.ztf')
    if not path.exists():return []
    return [a for a in csv.DictReader(open(path)) if int(a['catflags'])==0 and 0<float(a['magerr'])<.08 and sep(r,a['ra'],a['dec'])<1.6]
def worker(r):
    print(r['source_id'],flush=True)
    for k in ['vsx','asas','zen']:download(r,k);time.sleep(.7)
    if float(r['dec'])>-33:download(r,'ztf')
def ground():
    stars=targets()
    with cf.ThreadPoolExecutor(2) as pool:list(pool.map(worker,stars))
    for r in stars:
        if len(ztf(r))>=200:continue
        try:
            result=resolve(r)
            if result is None:raise LookupError('no counterpart <3 arcsec')
            (Z/(r['source_id']+'.sp')).write_text(result[0])
        except Exception as e:
            with open('failed.csv','a',newline='') as h:csv.writer(h).writerow([r['source_id'],'','','Sky Patrol',str(e)[:180]])
            print(str(e),flush=True)
            if '429' in str(e) or 'quota' in str(e):break
def check():
    a=paper();print('paper coordinates',len(a),flush=True)
    for r in csv.DictReader(open('no_queue.csv')):
        for k,pos in a.items():
            if sep(r,*pos)<30:print('literature',r['source_id'],k,sep(r,*pos))
if __name__=='__main__':
    check()
    if 'go' in sys.argv:ground()
