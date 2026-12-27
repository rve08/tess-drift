"""Download SPOC light curves for the two second-clock targets from saved MAST cone JSON."""
from __future__ import annotations
import argparse, concurrent.futures as cf, json, pathlib, time, requests, pandas as pd

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"second_clocks"

def download_one(item):
    fn,url,dest=item; dest=pathlib.Path(dest); dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists() and dest.stat().st_size>10000: return "skip",""
    tmp=dest.with_suffix(dest.suffix+".part"); last=""
    for att in range(4):
        try:
            with requests.get(url,timeout=(15,180),stream=True) as r:
                r.raise_for_status(); n=0
                with open(tmp,"wb") as h:
                    for ch in r.iter_content(1<<20):
                        if ch: h.write(ch); n+=len(ch)
            if n<10000: raise IOError(f"short {n}")
            with open(tmp,"rb") as h: hd=h.read(6)
            if hd!=b"SIMPLE": raise IOError("not FITS")
            tmp.replace(dest); return "done",str(n)
        except Exception as e:
            last=f"{type(e).__name__}: {e}"
            try: tmp.unlink(missing_ok=True)
            except OSError: pass
            time.sleep(2*(att+1))
    return "failed",last

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--tic",type=int,required=True); args=ap.parse_args()
    CACHE.mkdir(parents=True,exist_ok=True)
    tic=args.tic; j=json.load(open(TEAM/"cache"/f"second_clocks_cone_{tic}.json"))
    rows=[]; tasks=[]
    for x in j["data"]:
        if x.get("dataproduct_type")=="timeseries" and x.get("provenance_name")=="SPOC" and str(x.get("dataURL","")).endswith("_lc.fits"):
            fn=x["obs_id"]+"_lc.fits"
            url="https://mast.stsci.edu/api/v0.1/Download/file?uri="+requests.utils.quote("mast:TESS/product/"+fn,safe="")
            # actually dataURL is mast:TESS/product/filename; use that directly
            url="https://mast.stsci.edu/api/v0.1/Download/file?uri="+requests.utils.quote(x["dataURL"],safe="")
            dest=CACHE/str(tic)/fn; tasks.append((fn,url,str(dest)))
            rows.append(dict(tic=tic,sector=int(x["sequence_number"]),obs_id=x["obs_id"],dataURL=x["dataURL"],filename=fn,path=str(dest)))
    pd.DataFrame(rows).drop_duplicates("filename").to_csv(CACHE/f"lc_files_{tic}.csv",index=False)
    tasks=list(dict((fn,(fn,url,dest)) for fn,url,dest in tasks).values())
    print(tic,"LC files",len(tasks),flush=True)
    res=[]
    with cf.ThreadPoolExecutor(max_workers=5) as ex:
        for i,r in enumerate(ex.map(download_one,tasks)):
            res.append(r); print(i+1,r,flush=True)
    print(pd.Series([r[0] for r in res]).value_counts().to_dict())

if __name__=="__main__":
    main()
