"""Download sound-time TESS products for TIC 238878215."""
from __future__ import annotations
import concurrent.futures as cf, json, pathlib, time, requests, pandas as pd

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"kill_238878215"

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
    CACHE.mkdir(parents=True,exist_ok=True)
    j=json.load(open(CACHE/"products.json")); rows=[]; tasks=[]
    for x in j["data"]:
        u=str(x.get("dataURL","")); prov=x.get("provenance_name")
        use=(prov=="TESS-SPOC" and u.endswith("_lc.fits")) or (prov=="QLP" and int(x["sequence_number"]) in [94,95,96] and u.endswith("_llc.fits"))
        if not use: continue
        fn=u.split("/")[-1]; dest=CACHE/"lc"/fn
        url="https://mast.stsci.edu/api/v0.1/Download/file?uri="+requests.utils.quote(u,safe="")
        tasks.append((fn,url,str(dest)))
        rows.append(dict(sector=int(x["sequence_number"]),provenance_name=prov,product="LC",filename=fn,path=str(dest),dataURL=u,exptime=float(x.get("t_exptime") or 0)))
    tasks=list(dict((fn,(fn,url,dest)) for fn,url,dest in tasks).values())
    with cf.ThreadPoolExecutor(max_workers=5) as ex: res=list(ex.map(dl,tasks))
    print(pd.Series(res).value_counts().to_dict(),"N",len(tasks),flush=True)
    pd.DataFrame(rows).drop_duplicates("filename").sort_values("sector").to_csv(CACHE/"lc_files.csv",index=False)

if __name__=="__main__": main()
