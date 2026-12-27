"""Download SPOC LC/TPF files for TIC 55746262 field (job 5-new-pair-deepseek)."""
from __future__ import annotations
import argparse, concurrent.futures as cf, pathlib, time, requests, pandas as pd

TEAM=pathlib.Path(__file__).resolve().parent
ROOT=TEAM.parents[1]
CACHE=TEAM/"cache"/"new_pair"
TIC=55746262

def parse_files(s):
    out=[]
    for tok in str(s).split():
        a=tok.split(":")
        if len(a)==3: out.append((int(a[0]),a[1],a[2]))
    return out

def download_one(item):
    fn,url,dest=item; dest=pathlib.Path(dest); dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists() and dest.stat().st_size>10000:
        return "skip",""
    tmp=dest.with_suffix(dest.suffix+".part"); last=""
    for att in range(4):
        try:
            with requests.get(url,timeout=(15,180),stream=True) as r:
                r.raise_for_status(); n=0
                with open(tmp,"wb") as h:
                    for ch in r.iter_content(1<<20):
                        if ch: h.write(ch); n+=len(ch)
            if n<10000: raise IOError(f"short read {n}")
            with open(tmp,"rb") as h: hd=h.read(6)
            if hd!=b"SIMPLE": raise IOError("not FITS")
            tmp.replace(dest); return "done",str(n)
        except Exception as e:
            last=f"{type(e).__name__}: {e}"
            try: tmp.unlink(missing_ok=True)
            except OSError: pass
            time.sleep(1.5*(att+1))
    return "failed",last

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--kind",choices=["lc","tp"],default="lc")
    ap.add_argument("--sectors",default=None)
    args=ap.parse_args()
    CACHE.mkdir(parents=True,exist_ok=True)
    d=pd.read_csv(ROOT/"teams"/"claude"/"hunt"/"hunt_stars.csv",dtype={"tic":int})
    row=d[d.tic==TIC].iloc[0]
    files=parse_files(row.files)
    if args.sectors:
        want=set(int(x) for x in args.sectors.split(",")); files=[x for x in files if x[0] in want]
    tasks=[]; meta=[]
    for sector,obsid,suffix in files:
        fn=f"tess{obsid}-s{sector:04d}-{TIC:016d}-{suffix}-s_{args.kind}.fits"
        url="https://mast.stsci.edu/api/v0.1/Download/file?uri="+requests.utils.quote("mast:TESS/product/"+fn,safe="")
        dest=CACHE/args.kind/fn
        tasks.append((fn,url,str(dest)))
        meta.append(dict(tic=TIC,sector=sector,obsid=obsid,suffix=suffix,kind=args.kind,filename=fn,path=str(dest)))
    print("files",len(tasks),flush=True)
    res=[]; t0=time.monotonic()
    with cf.ThreadPoolExecutor(max_workers=5) as pool:
        for i,x in enumerate(pool.map(download_one,tasks)):
            res.append(x)
            if (i+1)%5==0 or i+1==len(tasks): print(i+1,len(tasks),x,round(time.monotonic()-t0,1),flush=True)
    out=pd.DataFrame(meta); out["status"]=[x[0] for x in res]; out["size_or_reason"]=[x[1] for x in res]
    out.to_csv(CACHE/f"{args.kind}_files.csv",index=False)
    print(out.status.value_counts().to_dict())

if __name__=="__main__":
    main()
