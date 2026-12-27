import pandas as pd, os
u=pd.read_csv("cache/odd_eclipses/scanangle_sample.csv",dtype={"source_id":str,"tic":str})
root=r"."
skip=(".venv","tmp_pip","pip-","__pycache__","site-packages")
files=[]
for dp,dn,fn in os.walk(root):
    if any(x in dp for x in skip): dn[:]=[]; continue
    # skip our own odd_eclipses cache to avoid self match
    for f in fn:
        if f.lower().endswith((".csv",".md",".txt",".json",".py",".log")):
            files.append(os.path.join(dp,f))
print("files",len(files))
for _,r in u.iterrows():
    ids=[str(r.source_id)]
    if pd.notna(r.tic): ids.append(str(r.tic))
    hits=[]
    for p in files:
        if "odd_eclipses" in p or ("scanangle" in p.lower()): continue
        try:
            sz=os.path.getsize(p)
            if sz>8_000_000: continue
            b=open(p,"rb").read()
            if any(i.encode() in b for i in ids): hits.append(os.path.relpath(p,root))
        except Exception: pass
    # summarize by top-level team
    print(r.source_id, r.tic, "hits",len(hits), hits[:20])
