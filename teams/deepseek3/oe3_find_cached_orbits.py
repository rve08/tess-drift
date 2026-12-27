import os
ids=["1655316649698547456","2071793203160079488","6439558201924841600","3218288096622787712","200346136869087616","2179412645344498944","5714116987015726464"]
root="."
hits=[]
for dp,dn,fn in os.walk("teams"):
    if any(x in dp for x in [".venv","tmp_pip","pip-","__pycache__","deepseek4"]): dn[:]=[]; continue
    for f in fn:
        if f.lower().endswith((".csv",".json",".md",".txt")):
            p=os.path.join(dp,f)
            try:
                if os.path.getsize(p)>30_000_000: continue
                b=open(p,"rb").read()
                if sum(1 for i in ids if i.encode() in b)>=2:
                    hits.append((sum(1 for i in ids if i.encode() in b),p))
            except: pass
for h in sorted(hits,reverse=True)[:40]: print(h)
