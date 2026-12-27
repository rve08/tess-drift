import numpy as np, pandas as pd, pathlib, sys
sys.path.insert(0,'.')
from oe_lib import profile_avg
# parse ASAS3 blocks (same robust code as view)
p=pathlib.Path("cache/odd_eclipses/asas3/asas3_073911-0152.3.txt"); lines=p.read_text(encoding="utf-8",errors="replace").splitlines(); blocks=[]; cur=None; inlc=False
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
t=[]; f=[]; e=[]; fld=[]
for bi,b in enumerate(blocks):
    if b["meta"].get("desig")!="073911-0152.3": continue
    med=np.median([x[1] for x in b["rows"] if x[11] in ("A","B") and x[1]<20]) if any(x[11] in ("A","B") and x[1]<20 for x in b["rows"]) else 14.0
    for x in b["rows"]:
        if x[11] in ("A","B") and x[1]<20:
            t.append(x[0]-7000.0); f.append(10**(-0.4*(x[1]-med))); e.append(0.921*10**(-0.4*(x[1]-med))*x[6]); fld.append(bi)
t=np.array(t); f=np.array(f); e=np.array(e); fld=np.array(fld)
gp=profile_avg(t,T0,P,0.001,0.0359,2.08); gs=profile_avg(t,T0+0.5*P,P,0.001,0.036,2.5)
X=np.column_stack([np.ones(len(t)),(fld==2).astype(float),-gp,-gs])
# use equal weights since frame errors unreliable (scatter inflated)
b=np.linalg.lstsq(X,f,rcond=None)[0]; r=f-X@b; s2=np.sum(r**2)/(len(t)-4); cov=np.linalg.inv(X.T@X)*s2; er=np.sqrt(np.diag(cov))
print("ASAS3 n",len(t),"depths dp",b[2],"+/-",er[2],"ds",b[3],"+/-",er[3],"rms",r.std(),"scatter/sqrt etc")
# Also simpler: central primary depth from points |ph|<.03 (ok)
ph=((t-T0)/P)%1; d0=np.minimum(ph,1-ph); sel=d0<.03
print("n<.03",sel.sum(),"mean flux",f[sel].mean(),"oot",f[(d0>.08)&(np.abs(ph-.5)>.08)].mean(),"depth",1-f[sel].mean()/f[(d0>.08)&(np.abs(ph-.5)>.08)].mean())
