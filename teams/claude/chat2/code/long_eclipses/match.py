import csv,json,time
src=open('/home/claude/rv/et/getlc.py').read().split('for t in sys.argv')[0];exec(src)
R=list(csv.DictReader(open('list.csv')));N=int(sys.argv[1]);out=json.load(open('tic.json')) if os.path.exists('tic.json') else {}
def one(r):
    if r['gaia_dr4'] in out: return
    for k in range(4):
        try:
            d=mast('Mast.Catalogs.Tic.Cone',{'ra':float(r['ra']),'dec':float(r['dec']),'radius':.0014})['data'];break
        except Exception as e: d=None;time.sleep(2+3*k)
    if d is None: return
    d=[x for x in d if x.get('Tmag') and abs(x['Tmag']-float(r['G']))<1.7];d.sort(key=lambda x:x.get('dstArcSec') or 9);out[r['gaia_dr4']]=[(x['ID'],x['Tmag'],x.get('dstArcSec')) for x in d[:3]]
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(one,R[:N]))
json.dump(out,open('tic.json','w'));print(len(out),sum(bool(v) for v in out.values()))
