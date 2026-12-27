import numpy as np, pandas as pd, pathlib, re
p=pathlib.Path("cache/odd_eclipses/asas3/asas3_073911-0152.3.txt")
lines=p.read_text(encoding="utf-8",errors="replace").splitlines()
blocks=[]; cur=None; inlc=False
for ln in lines:
    if "LIGHT CURVE BEGINS" in ln: inlc=True; continue
    if not inlc: continue
    if ln.startswith("#dataset"):
        cur={"meta":{},"rows":[]}; blocks.append(cur); continue
    if cur is None: continue
    if ln.startswith("#"):
        if "=" in ln:
            k,v=ln[1:].split("=",1); cur["meta"][k.strip()]=v.strip()
        continue
    parts=ln.split()
    if len(parts)>=13:
        try:
            hjd=float(parts[0]); mags=[float(x) for x in parts[1:6]]; errs=[float(x) for x in parts[6:11]]
            grade=parts[11]; frame=int(parts[12])
            cur["rows"].append((hjd, *mags, *errs, grade, frame))
        except: pass
print("blocks",len(blocks))
for b in blocks:
    print(b["meta"].get("desig"), "rows",len(b["rows"]), "meta ndata",b["meta"].get("ndata"),b["meta"].get("cmag_1"),b["meta"].get("cmer_1"))
    r=np.array([x[:11] for x in b["rows"]],float)
    gr=np.array([x[11] for x in b["rows"]])
    good=(r[:,1]<20)&np.isin(gr,["A","B"])
    print("   grade A/B valid rows",good.sum(),"A",(gr=="A").sum(),"B",(gr=="B").sum(),"C",(gr=="C").sum(),"D",(gr=="D").sum())
    if good.sum():
        for k in range(5):
            print("     ap",k,"n",((r[:,1+k]<20)&np.isin(gr,["A","B"])).sum(),"med",np.median(r[(r[:,1+k]<20)&np.isin(gr,["A","B"]),1+k]),"std",np.std(r[(r[:,1+k]<20)&np.isin(gr,["A","B"]),1+k]))
        t=r[:,0]-7000.0
        P,T0=3.16320079,1494.186042
        ph=((t-T0)/P)%1
        print("     time BTJD",t[good].min(),t[good].max())
        sel=good&(r[:,1]<20)
        print("     near p",(np.minimum(ph,1-ph)[sel]<.03).sum(),"near s",(np.abs(ph-.5)[sel]<.03).sum())
