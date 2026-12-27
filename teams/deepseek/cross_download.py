"""Download TESS SPOC 120-s LC FITS for target 377278259 and prefixed controls."""
from __future__ import annotations
import concurrent.futures as cf
import pathlib, time
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM.parents[1]
CACHE = TEAM / "cache" / "cross_377278259"
TABLE = ROOT / "teams" / "claude" / "hunt" / "hunt_stars.csv"
TARGET = 377278259
CONTROLS = [2595273,121598562,122304494,123201406,142308209,169458450,
            178352046,258271315,312353805,313142195,376499580,436873913]


def parse_files(s):
    out=[]
    for tok in str(s).split():
        a=tok.split(":")
        if len(a)==3:
            out.append((int(a[0]),a[1],a[2]))
    return out


def download_one(item):
    tic,sector,obsid,suffix,filename,url,dest=item
    dest=pathlib.Path(dest); dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists() and dest.stat().st_size>100000:
        with open(dest,"rb") as h: hd=h.read(10000)
        if hd.startswith(b"SIMPLE  =") and b"XTENSION= 'BINTABLE'" in hd:
            return "skip",""
    tmp=dest.with_suffix(dest.suffix+".part")
    last=""
    for attempt in range(4):
        try:
            with requests.get(url,timeout=(15,120),stream=True) as r:
                r.raise_for_status(); n=0
                with open(tmp,"wb") as h:
                    for ch in r.iter_content(1<<20):
                        if ch: h.write(ch); n+=len(ch)
            if n<100000: raise IOError(f"short {n}")
            with open(tmp,"rb") as h: hd=h.read(10000)
            if not (hd.startswith(b"SIMPLE  =") and b"XTENSION= 'BINTABLE'" in hd):
                raise IOError("bad FITS header")
            tmp.replace(dest); return "done",""
        except Exception as e:
            last=f"{type(e).__name__}: {e}"
            try: tmp.unlink(missing_ok=True)
            except OSError: pass
            time.sleep(1.5*(attempt+1))
    return "failed",last


def main():
    CACHE.mkdir(parents=True,exist_ok=True)
    d=pd.read_csv(TABLE,dtype={"tic":int})
    tics=[TARGET]+CONTROLS
    rows=[]
    for tic in tics:
        r=d[d.tic==tic].iloc[0]
        for sector,obsid,suffix in parse_files(r.files):
            filename=f"tess{obsid}-s{sector:04d}-{tic:016d}-{suffix}-s_lc.fits"
            url="https://mast.stsci.edu/api/v0.1/Download/file?uri="+requests.utils.quote(
                "mast:TESS/product/"+filename,safe="")
            dest=CACHE/str(tic)/filename
            rows.append(dict(tic=tic,sector=sector,filename=filename,path=str(dest),
                             url=url,tmag=float(r.tmag),period_d=float(r.period_d),
                             morph=float(r["morph"])))
    man=pd.DataFrame(rows); man.to_csv(CACHE/"files.csv",index=False)
    print("files",len(man),"tics",man.tic.nunique(),flush=True)
    tasks=[]
    for r in rows:
        a=r["filename"].split("-s")[1]; sector=int(a[:4]); obsid=r["filename"][4:].split("-s")[0]
        suffix=r["filename"].split("-")[-3]
        # easier parse from filename: tess<obsid>-s<sec>-<tic16>-<suffix>-s_lc.fits
        f=r["filename"]
        obsid=f[4:].split("-s")[0]
        suffix=f.split("-")[-3]
        tasks.append((r["tic"],r["sector"],obsid,suffix,f,r["url"],r["path"]))
    res=[]; t0=time.monotonic()
    with cf.ThreadPoolExecutor(max_workers=5) as pool:
        for i,x in enumerate(pool.map(download_one,tasks)):
            res.append(x)
            if (i+1)%10==0 or i+1==len(tasks):
                print(i+1,len(tasks),x,round(time.monotonic()-t0,1),flush=True)
    man["status"]=[x[0] for x in res]; man["reason"]=[x[1] for x in res]
    man.to_csv(CACHE/"files.csv",index=False)
    print("status",man.status.value_counts().to_dict())


if __name__=="__main__":
    main()
