"""Download QLP TESS FFI light curves for job 11-vanishing-witness."""
from __future__ import annotations
import concurrent.futures as cf, json, pathlib, time, requests, pandas as pd

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"vanishing"
TICS=[125787704,412074304,370440624,414026507,59453672]

def dl(item):
    fn,url,dest=item; dest=pathlib.Path(dest); dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists() and dest.stat().st_size>10000: return "skip"
    tmp=dest.with_suffix(dest.suffix+".part")
    for att in range(4):
        try:
            with requests.get(url,timeout=(15,180),stream=True) as r:
                r.raise_for_status(); n=0
                with open(tmp,"wb") as h:
                    for ch in r.iter_content(1<<20):
                        if ch: h.write(ch); n+=len(ch)
            if n<10000: raise IOError("short")
            with open(tmp,"rb") as h:
                if h.read(6)!=b"SIMPLE": raise IOError("not FITS")
            tmp.replace(dest); return "done"
        except Exception:
            try: tmp.unlink(missing_ok=True)
            except OSError: pass
            time.sleep(2*(att+1))
    return "failed"

def main():
    CACHE.mkdir(parents=True,exist_ok=True); rows=[]; tasks=[]
    for tic in TICS:
        j=json.load(open(CACHE/f"products_{tic}.json"))
        for x in j["data"]:
            if x.get("provenance_name")=="QLP" and x.get("dataproduct_type")=="timeseries":
                url="https://mast.stsci.edu/api/v0.1/Download/file?uri="+requests.utils.quote(x["dataURL"],safe="")
                fn=x["obs_id"]+".fits"; dest=CACHE/"lc"/str(tic)/fn
                tasks.append((fn,url,str(dest)))
                rows.append(dict(tic=tic,sector=int(x["sequence_number"]),filename=fn,path=str(dest),dataURL=x["dataURL"]))
    # dedupe
    tasks=list(dict((fn,(fn,url,dest)) for fn,url,dest in tasks).values())
    with cf.ThreadPoolExecutor(max_workers=5) as ex:
        res=list(ex.map(dl,tasks))
    print(pd.Series(res).value_counts().to_dict(),"files",len(tasks),flush=True)
    pd.DataFrame(rows).drop_duplicates("filename").to_csv(CACHE/"qlp_files.csv",index=False)

if __name__=="__main__":
    main()
