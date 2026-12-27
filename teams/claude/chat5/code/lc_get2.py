# Same download, but the file names are built from the sector's own time stamp, because MAST's search was failing. Sectors come from times.csv.
import sys,json,re,time,os;sys.path.insert(0,'code')
from lc_get import *
def sectors():
    fn='data/sector_names.json'
    if os.path.exists(fn):return {int(k):v for k,v in json.load(open(fn)).items()}
    r=None;m={}
    for s in range(1,120):
        for u in (f'https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{s}_lc.sh',):
            for k in range(3):
                try:
                    q=S.get(u,timeout=60,headers={'Range':'bytes=0-1500'},stream=True);b=q.raw.read(1500,decode_content=True) if q.ok else b'';break
                except Exception as e:b=b'';time.sleep(2)
            x=re.search(rb'tess(\d+)-s(\d{4})-\d{16}-(\d{4})-s_lc\.fits',b)
            if x:m[int(x[2])]=(x[1].decode(),x[3].decode())
        if s not in m:print('no names for sector',s,q.status_code if q is not None else '',flush=True)
    json.dump(m,open(fn,'w'));return m
if __name__=='__main__':
    t0=time.time();m=sectors();print(len(m),'sectors',min(m),max(m),round(time.time()-t0),'s',flush=True)
    G=TM[['tic','sector']].drop_duplicates();fl=set(FL.tic);J=[(int(t),int(s),f'mast:TESS/product/tess{m[int(s)][0]}-s{int(s):04d}-{int(t):016d}-{m[int(s)][1]}-s_lc.fits') for t,s in zip(G.tic,G.sector) if int(s) in m]
    J.sort(key=lambda j:(j[0] not in fl,j[0],j[1]));print(len(J),'files; sectors without a name:',sorted(set(G.sector)-set(m)),flush=True);n=0
    with ThreadPoolExecutor(5) as p:
        for i,x in enumerate(p.map(one,J)):
            n+=x
            if i%500==0:print(i,'/',len(J),round(time.time()-t0),'s',flush=True)
    print('DONE',n,'of',len(J),round(time.time()-t0),'s',flush=True)
