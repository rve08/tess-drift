from length_tap import *
def xmatch():
    f=L/'coords.csv'
    with open(f,'w',newline='') as h:
        w=csv.writer(h);w.writerow(['sid','alpha','delta'])
        for r in csv.DictReader(open(L/'eb.csv')):
            w.writerow([r['source_id'],r['ra'],r['dec']])
    for cat in ['IV/38/tic','IV/39/tic82']:
        r=requests.post('https://cdsxmatch.cds.unistra.fr/xmatch/api/v1/sync',data=dict(request='xmatch',distMaxArcsec=5,RESPONSEFORMAT='csv',cat2='vizier:'+cat,colRA1='alpha',colDec1='delta'),files={'cat1':('table.csv',f.read_bytes(),'text/csv')},timeout=(20,220))
        print(r.status_code,len(r.content),r.text[:320],flush=True)
        if r.status_code==200 and 'TIC' in r.text[:700]:
            (L/'tic.csv').write_bytes(r.content)
            return
if __name__=='__main__':xmatch()
