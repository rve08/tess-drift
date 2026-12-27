import pandas as pd, os, re
u=pd.read_csv("cache/odd_eclipses/scanangle_sample.csv",dtype={"source_id":str,"tic":str})
root=r"."
skip=(".venv","tmp_pip","pip-","__pycache__","site-packages")
files=[]
for dp,dn,fn in os.walk(root):
    if any(x in dp for x in skip): dn[:]=[]; continue
    for f in fn:
        if f.lower().endswith((".csv",".md",".txt",".json",".log",".py")):
            files.append(os.path.join(dp,f))
for _,r in u.iterrows():
    ids=[str(r.source_id)]
    if pd.notna(r.tic): ids.append(str(r.tic))
    hits=[]
    for p in files:
        if "odd_eclipses" in p or "scanangle" in p.lower(): continue
        try:
            if os.path.getsize(p)>8_000_000: continue
            b=open(p,"rb").read()
            if any(i.encode() in b for i in ids): hits.append(os.path.relpath(p,root))
        except: pass
    # candidate-ish only
    cand=[h for h in hits if any(x in os.path.basename(h).lower() for x in ["lead","cand","shortlist","hidden","witness","next","numbers","stars","claims","vet","target"])]
    print("\n",r.source_id,"TIC",r.tic,"allhits",len(hits),"candidate-ish",len(cand))
    for c in cand[:25]: print("   ",c)
