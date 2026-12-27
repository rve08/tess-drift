import sys
import laps_data as l
from pathlib import Path
import csv
def setup(tic):
    folder=Path('cache/tri')/tic
    folder.mkdir(exist_ok=True,parents=True)
    l.d.root=l.g.root=folder
    l.d.ids=[tic]
    return folder
def products(tic):
    folder=setup(tic)
    for k,v in sorted(l.files()):
        if k[0]==tic:yield k,folder/v['productFilename'],v
if __name__=='__main__':
    tic=sys.argv[1]
    obs=list(products(tic))
    print(len(obs),[(k[1],k[2]) for k,f,v in obs])
    with l.ThreadPoolExecutor(4) as pool:list(pool.map(l.g.task,[(k,v) for k,f,v in obs]))
    for k,f,v in obs:
        if not f.exists():
            with open('failed.csv','a',newline='') as h:csv.writer(h).writerow([tic,'',k[1],'tri MAST',f.name+' unavailable'])
