import pandas as pd, numpy as np
C="cache/odd_eclipses"
u=pd.read_csv(C+"/scanangle_sample.csv",dtype={"source_id":str,"tic":str})
ts=pd.read_csv(C+"/scanangle/tess_clock_stats.csv",dtype={"tic":str,"source_id":str})
as_=pd.read_csv(C+"/scanangle/asassn_clock_stats.csv",dtype={"tic":str,"source_id":str})
comb=pd.read_csv(C+"/scanangle/combined_stats.csv",dtype={"source_id":str})
alln=pd.read_csv(C+"/scanangle_all_nss_solutions.csv",dtype={"source_id":str})
# other outer orbits (exclude the pair's own EclipsingBinary row and the scan angle row itself)
oth={}
for sid,g in alln.groupby("source_id"):
    s=sorted(set(g.solution_type)-{"SB1ScanAngleK1","EclipsingBinary"})
    if s: oth[sid]=";".join(s)
# aliases: asassn stats has source_id; for 570781 absent due nan tic; add manual values
extra=pd.DataFrame([dict(source_id="5707814865541020416",tic="5707814865541020416",n_blocks=54,P_outer=777.84465,K=3.084802,eccentricity=0.158688,A_expected_s=108.666, dchi2=65.8,A_fit=2.476,sign_ok=False,p_fair=0.00397,dchi2_sin=np.nan,sin_amp_s=np.nan,sin_corr_L=np.nan,verdict="strong but fails sign/size",p_fair_any=0.00397)])
as2=pd.concat([as_[as_.n_blocks>0],extra],ignore_index=True)
# list flags
our={
"3042596102832555648":"claude2 next_hidden/second_witness; deepseek3 kill_next_hidden/weigh_hidden",
"524013674007632384":"claude3 hunt_2_leads; claude/hunt/hunt_stars",
"5312673922948554880":"claude5 hunt_4_leads; claude/hunt/hunt_stars",
"2930030267048939392":"deepseek3 right_measure_194.csv (VIMO sample)"}
rows=[]
for _,s in u.iterrows():
    sid=s.source_id
    tt=ts[ts.source_id==sid]; aa=as2[as2.source_id==sid]
    cc=comb[comb.source_id==sid]
    row=dict(source_id=sid,tic=("" if pd.isna(s.tic) else str(s.tic)),tmag=s.Tmag,
             P_outer=s.P_outer,P_outer_err=s.P_outer_err,K_km_s=s.K,e=s.ecc,
             P_pair=s.P_pair,ratio=s.ratio,A_lt_expected_s=np.nan,
             other_outer_orbits=oth.get(sid,""),
             in_our_list=sid in our,listed_in=our.get(sid,""))
    # expected amplitude (semi-amplitude of L) use our helper quickly formula from orbit
    om=np.radians(s.argperi); tp=s.tperi+936.875; M=0.0; e=s.ecc
    # compute max-min of L over one orbital cycle analytically numeric
    ttg=np.linspace(0,1,2001)*s.P_outer+s.tperi+936.875
    for k in range(25): pass
    M=(2*np.pi*(ttg-tp)/s.P_outer)%(2*np.pi); E=M.copy()
    for _ in range(25): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2))
    L=s.K*s.P_outer*86400*np.sqrt(1-e*e)/(2*np.pi*299792.458)*((1-e*e)*np.sin(nu+om)/(1+e*np.cos(nu))+e*np.sin(om))
    row["A_lt_expected_s"]=float((L.max()-L.min())/2)
    for pref,df,ncol in [("TESS",tt,"n_tess"),("ASASSN",aa,"n_blocks")]:
        if len(df):
            z=df.iloc[0]; row[pref+"_nblocks"]=int(z[ncol]); row[pref+"_dchi2"]=float(z.dchi2); row[pref+"_A"]=float(z.A_fit); row[pref+"_p_fair"]=float(z.p_fair); row[pref+"_verdict"]=str(z.verdict)
        else:
            row[pref+"_nblocks"]=0; row[pref+"_dchi2"]=np.nan; row[pref+"_A"]=np.nan; row[pref+"_p_fair"]=np.nan; row[pref+"_verdict"]="not usable"
    row["combined_dchi2"]=float(cc.dchi2_comb.iloc[0]) if len(cc) else np.nan
    row["combined_A"]=float(cc.A_comb.iloc[0]) if len(cc) else np.nan
    rows.append(row)
out=pd.DataFrame(rows)
# fixed per-star final verdicts by the frozen rule
verd={
"5854429552816249344":"LIKELY (TESS PASS A=-0.709 dchi2=41.9 p_fair=.0458; ASAS-SN dchi2=20.6<25 and raw A=+2.48 wrong sign/outlier-driven, clipped dchi2=0.0; also Gaia Orbital row)",
"2930030267048939392":"REAL (TESS PASS A=-1.143 dchi2=736 p_fair=.0209 + ASAS-SN PASS A=-0.917 dchi2=1212 p_fair=.0007; robust clip A=-0.79 dchi2=309; also Gaia VIMO row)",
"3042596102832555648":"LIKELY/known real (TESS PASS A=-0.893 dchi2=11117 p_fair=.0096; ASAS-SN weak A=-0.24 dchi2=11.2, clipped 22.8; claude2 known TIC 32304746)",
"405633685146760320":"LIKELY (ASAS-SN PASS A=-0.706 dchi2=265.8 p_fair=.0031 robust clip A=-0.81 dchi2=344; TESS 3 sectors A=-0.86 dchi2=8343 but p_fair=.145; also Gaia Orbital row)",
"2233411860398792960":"CONTRADICTED / wrong sign (TESS A=+0.557 dchi2=13090; free sinusoid at P dchi2=16518; ASAS-SN dchi2=0)",
"524013674007632384":"WEAK (TESS A=-0.206 dchi2=6.3<25; ASAS-SN saturated/no clean bands)",
"5351508845458845056":"WEAK/no decision (no TESS product; ASAS-SN raw A=+2.14 dchi2=77.5 has wrong sign and is driven by 6 outliers; >4 sigma clip dchi2=1.6)",
"426452392367351168":"WEAK (TESS A=-0.86 dchi2=1.0; ASAS-SN dchi2=1.9); no decision",
"5312673922948554880":"WEAK/no decision (catalogue P_pair linear drift; TESS A=+31.0 fails size dchi2=74; ASAS-SN 3 V blocks A=-15663 fails size)",
"3140902711618559872":"WEAK (TESS only 2 usable sectors<3; ASAS-SN A=+3.47 dchi2=3.0)",
"5707814865541020416":"WEAK/no decision (no TESS; ASAS-SN raw A=+2.48 dchi2=65.8 driven by 7 outliers; after >4 sigma clip dchi2=15.5 A=+1.34)",
}
out["final_verdict"]=out.source_id.map(verd)
out.to_csv("scanangle_orbits.csv",index=False)
print(out[["source_id","tic","P_outer","K_km_s","e","P_pair","A_lt_expected_s","other_outer_orbits","in_our_list","TESS_dchi2","TESS_A","TESS_p_fair","ASASSN_dchi2","ASASSN_A","ASASSN_p_fair","final_verdict"]].to_string(index=False, float_format=lambda x:f"{x:.3g}"))
print("\ncounts")
print(out.final_verdict.str.split(" ").str[0].value_counts())
print("our list",out.in_our_list.sum(),"no list",(~out.in_our_list).sum())
