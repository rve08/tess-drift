import pandas as pd,numpy as np
D="cache/odd_eclipses/seven_dips/"
ph=pd.read_csv(D+"dip_photometry.csv",dtype={"tic":str})
di=pd.read_csv(D+"dip_diffimage.csv",dtype={"tic":str})
ln=pd.read_csv(D+"lineups_nearest.csv",dtype={"tic":str})
# pivot phot per dip: r1.5 and r2.5
p15=ph[ph.aperture_rad==1.5].set_index(["tic","t_dip"]); p25=ph[ph.aperture_rad==2.5].set_index(["tic","t_dip"])
rows=[]
for (tic,td),r in p15.iterrows():
    r2=p25.loc[(tic,td)]; dl=di[(di.tic.astype(str)==str(tic))&(abs(di.t_dip-td)<0.001)].iloc[0]
    ll=ln[(ln.tic.astype(str)==str(tic))&(abs(ln.dip_btjd-td)<0.001)].iloc[0]
    rows.append(dict(tic=tic,t_dip=td,sector=int(r.sector),depth_r1=float(r.depth),z_r1=float(r.z),depth_r2=float(r2.depth),z_r2=float(r2.z),
      centroid_offset_px=float(dl.centroid_offset_px),lineup_u=int(ll.u),lineup_btjd=float(ll.lineup_btjd),lineup_sigma_d=float(ll.lineup_sigma_d),
      dt_days=float(ll.dt_days),z_lineup=float(ll.z),p_rand=float(ll.p_rand),p_rand_3sig=float(ll.p_rand_3sigma)))
out=pd.DataFrame(rows)
verdict={"441738417":("DOUBTFUL","both dips are extra depth on the pair secondary eclipse (normal secondary 0.035-0.06 vs dips 0.12/0.20); p_rand 0.13/0.12"),
"170185718":("DOUBTFUL","dip real on target; outside both pair eclipses in phase; p_rand 0.066"),
"387107961":("DOUBTFUL","two dips real on target; neither inside a pair eclipse; p_rand 0.15/0.14"),
"176615103":("DOUBTFUL","dip real on target; not inside VEB pair windows; no deep repeat in s33/s98; p_rand 0.105"),
"187261476":("DEAD","dip real on target and in secondary eclipse window but 27x deeper than normal pair secondary; p_rand 0.356 > 0.20"),
"430002604":("DOUBTFUL","dip real on target; not inside VEB pair eclipse; no repeat at P in s57; p_rand 0.145"),
"431878376":("STANDS","dip real on target in both apertures; not pair eclipse; |z_lineup|=0.53, p_rand 0.038")}
out["verdict"]=out.tic.map(lambda x:verdict[x][0]); out["comment"]=out.tic.map(lambda x:verdict[x][1])
out.to_csv("kill_seven_dips_stars.csv",index=False)
print(out.to_string(index=False,float_format=lambda x:f"{x:.4g}"))
print(out.verdict.value_counts())
