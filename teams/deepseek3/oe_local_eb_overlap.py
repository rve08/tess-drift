import os,pandas as pd,numpy as np
root=r"."
s=pd.read_csv("cache/odd_eclipses/scanangle_probe.csv"); ids=set(s.source_id.astype(str))
print("probe",len(s))
hits=[]
for dp,dn,fn in os.walk(os.path.join(root,"teams")):
    if any(x in dp for x in [".venv","tmp_pip","pip-","__pycache__"]): dn[:]=[]; continue
    for f in fn:
        if not f.lower().endswith(".csv"): continue
        p=os.path.join(dp,f)
        try:
            if os.path.getsize(p)>30_000_000: continue
            with open(p,encoding="utf8",errors="ignore") as h:
                head=h.readline().strip()
            if "source_id" not in head or ("frequency" not in head and "period" not in head and "P_in" not in head and "eclipse_period" not in head): continue
            d=pd.read_csv(p,dtype=str,usecols=lambda c:c in ["source_id","frequency","period","P_in","eclipse_period_days","Tmag","ruwe","gmag","ra","dec"])
            if "source_id" in d:
                ov=len(ids & set(d.source_id.astype(str)))
                if ov>0: hits.append((ov,p,d.shape,list(d.columns)))
        except Exception: pass
for h in sorted(hits,reverse=True)[:30]: print(h)
