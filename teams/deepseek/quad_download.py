"""Download chosen TESS SPOC/TESS-SPOC/QLP light curves for job 4-laps-deepseek."""
from __future__ import annotations
import pathlib, time, requests, pandas as pd

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"quad_laps"
TEAM_ROOT=TEAM.parents[1]
INV=TEAM/"cache"/"quad_inventory.csv"

def main():
    inv=pd.read_csv(INV)
    choices=[]
    for tic,prov,seq in [
        (459959916,"SPOC",98),(459959916,"TESS-SPOC",32),
        (459959916,"QLP",5),(459959916,"QLP",32),(459959916,"QLP",98),
        (95928255,"QLP",8),(95928255,"QLP",35),
        (95928255,"QLP",61),(95928255,"QLP",88)]:
        d=inv[(inv.tic==tic)&(inv.provenance==prov)&(inv.seq==seq)&inv.dataURL.notna()].copy()
        if prov=="QLP":
            d=d[d.dataURL.str.contains(f"{tic:016d}")]
        if len(d)==0:
            print("MISSING inventory",tic,prov,seq); continue
        # choose first matching; QLP rows should be unique for this tic
        for _,r in d.iterrows():
            fn=str(r.dataURL).split("/")[-1]
            choices.append(dict(tic=int(tic),provenance=prov,seq=int(seq),exptime=r.exptime,
                                dataURL=r.dataURL,filename=fn,path=str(CACHE/str(int(tic))/fn)))
    CACHE.mkdir(parents=True,exist_ok=True)
    for c in choices:
        dest=pathlib.Path(c["path"]); dest.parent.mkdir(parents=True,exist_ok=True)
        if dest.exists() and dest.stat().st_size>10000:
            print("skip",c["filename"]); continue
        url="https://mast.stsci.edu/api/v0.1/Download/file?uri="+requests.utils.quote(c["dataURL"],safe="")
        try:
            t=time.time(); r=requests.get(url,timeout=(15,120)); r.raise_for_status()
            dest.write_bytes(r.content); print("downloaded",c["filename"],len(r.content),round(time.time()-t,1))
        except Exception as e: print("FAIL",c["filename"],type(e).__name__,e)
    pd.DataFrame(choices).to_csv(CACHE/"chosen_files.csv",index=False)

if __name__=="__main__":
    main()
