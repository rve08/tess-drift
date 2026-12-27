from lens_download import *
from lens_fit import measure,mad
from concurrent.futures import ProcessPoolExecutor
old=json.loads((L/'oldfiles.json').read_text())
fitsdir=L/'fits';fitsdir.mkdir(exist_ok=True)
def source(item):
    return Path(old.get(item[-1],folder/item[-1]))
def alias(r):
    v=float(r['outer'])/float(r['inner'])
    return 4<=round(v)<=12 and abs(v-round(v))<=.005
def chosen(rows):
    return pick([r for r in rows if r['group']!='survey' or not alias(r)])
def work(r):
    tic=r['tic'];s=r['source_id'];out=[]
    for item in options(r):
        u,sec,tag,fn=item
        file=source(item)
        if not file.exists():err(tic,'TESS missing',fn);continue
        try:
            a=measure(s,sec,tag,file)
            out.extend(a)
        except Exception as e:err(tic,'TESS '+str(sec),e)
    dest=fitsdir/(tic+'.csv')
    if out:save(dest.with_suffix('.tmp'),out)
    else:dest.with_suffix('.tmp').write_text('sid,sec\n')
    dest.with_suffix('.tmp').replace(dest)
    return tic,len(out)
def main():
    seen=set()
    with ProcessPoolExecutor(4) as exe:
        while True:
            ready=Path('length_final.csv').exists()
            complete=Path('length_ready.flag').exists()
            if ready:rlist=list(csv.DictReader(open('length_final.csv')))
            else:rlist=[r for r in chosen(list(csv.DictReader(open(L/'observed.csv')))) if r['group']=='survey' or r['tic']=='450662599']
            q=[]
            for r in rlist:
                if r['tic'] in seen or (fitsdir/(r['tic']+'.csv')).exists():continue
                if complete or all(source(i).exists() for i in options(r)):q.append(r)
            for tic,n in exe.map(work,q):
                print('fit',tic,n,flush=True);seen.add(tic)
            if complete:break
            time.sleep(8)
if __name__=='__main__':main()
