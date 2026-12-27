import pathlib,re,pandas as pd,numpy as np
rows=[]
for p in pathlib.Path("cache/odd_eclipses/tesseb_pages").glob("*.html"):
    tic=p.stem
    t=p.read_text(encoding="utf-8",errors="replace")
    txt=re.sub(r"<script.*?</script>|<style.*?</style>"," ",t,flags=re.S); txt=re.sub(r"<[^>]+>"," ",txt); txt=re.sub(r"\s+"," ",txt)
    # find all "1 True t0 sig P sigP morph"
    for m in re.finditer(r"(\d+)\s+True\s+([0-9.]+)\s+([0-9.eE+-]+)\s+([0-9.]+)\s+([0-9.eE+-]+)\s+([0-9.]+)",txt):
        sig=int(m.group(1)); t0=float(m.group(2)); st0=float(m.group(3)); P=float(m.group(4)); sP=float(m.group(5)); morph=float(m.group(6))
        rows.append(dict(tic=tic,signal=sig,t0=t0,P_pair=P,sigma_P_pair=sP,morphology=morph))
d=pd.DataFrame(rows); d.to_csv("cache/odd_eclipses/tesseb_matches_parsed.csv",index=False)
m10=pd.read_csv("cache/odd_eclipses/scanangle_tesseb_matches.csv",dtype={"GAIA":str,"ID":str})
m10=m10.drop_duplicates("GAIA")
sp=pd.read_csv("cache/odd_eclipses/scanangle_probe.csv",dtype={"source_id":str})  # has only period? check
print(sp.columns,sp.shape)
# need full scan parameters: use scanangle_vari_eb_all for the ones in vari; else fetch needed from scanangle_probe? probe only 19 cols incl everything. use it
pr=pd.read_csv("cache/odd_eclipses/scanangle_probe.csv",dtype={"source_id":str})[["source_id","period","period_error","semi_amplitude_primary","significance","gof","efficiency","flags","rv_n_obs_primary","rv_n_good_obs_primary","eccentricity","arg_periastron","t_periastron","subtype"]]
m=m10.merge(pr,left_on="GAIA",right_on="source_id",how="left")
d["tic"]=d.tic.astype(str); m["tic"]=m.ID.astype(str); m=m.merge(d,on="tic",how="left")
m["ratio"]=m.period/m.P_pair
print(m[["ID","GAIA","Tmag","period","P_pair","ratio","signal"]].to_string(index=False))
passb=m[m.ratio>20]
print("TESS EB matched",len(m),"pass ratio>20",len(passb))
# which source_id is in vari36
v36=pd.read_csv("cache/odd_eclipses/scanangle_vari_eb_all.csv",dtype={"source_id":str})
print("TESS EB matched in vari36:",m[m.GAIA.isin(v36.source_id)][["ID","GAIA","period","P_pair","ratio"]].to_string(index=False))
