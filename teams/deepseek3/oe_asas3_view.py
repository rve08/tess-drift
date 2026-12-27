import numpy as np, pandas as pd, pathlib
p=pathlib.Path("cache/odd_eclipses/asas3/asas3_073911-0152.3.txt")
lines=p.read_text(encoding="utf-8",errors="replace").splitlines(); blocks=[]; cur=None; inlc=False
for ln in lines:
    if "LIGHT CURVE BEGINS" in ln: inlc=True; continue
    if not inlc: continue
    if ln.startswith("#dataset"): cur={"meta":{},"rows":[]}; blocks.append(cur); continue
    if cur is None: continue
    if ln.startswith("#"):
        if "=" in ln:
            k,v=ln[1:].split("=",1); cur["meta"][k.strip()]=v.strip()
        continue
    parts=ln.split()
    if len(parts)>=13:
        try: cur["rows"].append((float(parts[0]),*[float(x) for x in parts[1:6]],*[float(x) for x in parts[6:11]],parts[11],int(parts[12])))
        except: pass
P,T0=3.16320079,1494.186042
rows=[]
for b in blocks:
    if b["meta"].get("desig")!="073911-0152.3": continue
    for x in b["rows"]:
        if x[11] not in ("A","B"): continue
        hjd=x[0]; mag=x[1]; err=x[6]; grade=x[11]
        if mag>20: continue
        t=hjd-7000.0; ph=((t-T0)/P)%1
        rows.append((t,mag,err,grade,ph))
r=pd.DataFrame(rows,columns=["btjd","mag","err","grade","ph"])
print(len(r),"median",r.mag.median(),"std",r.mag.std())
r["d0"]=np.minimum(r.ph,1-r.ph); r["ds"]=np.abs(r.ph-.5)
print("near primary:")
print(r[r.d0<.05].sort_values("ph").to_string(index=False,float_format=lambda x:f"{x:.4f}"))
print("near secondary:")
print(r[r.ds<.05].sort_values("ph").to_string(index=False,float_format=lambda x:f"{x:.4f}"))
# year
r["year"]=(2010+(r.btjd+1802.5+2455197.5-2451545.0)/365.25).astype(int)
print(r.groupby("year").agg(n=("mag","size"),med=("mag","median"),std=("mag","std")).to_string())
