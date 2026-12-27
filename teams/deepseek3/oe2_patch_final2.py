p="oe2_final_table.py"; s=open(p,encoding="utf-8").read()
s=s.replace('dchi2=50.2,A_fit=-2.242,sign_ok=False,p_fair=0.0213,dchi2_sin=np.nan,sin_amp_s=np.nan,sin_corr_L=np.nan,verdict="strong but fails sign/size",p_fair_any=np.nan',
            'dchi2=65.8,A_fit=2.476,sign_ok=False,p_fair=0.00397,dchi2_sin=np.nan,sin_amp_s=np.nan,sin_corr_L=np.nan,verdict="strong but fails sign/size",p_fair_any=0.00397')
old=s[s.index('verd={'):s.index('}\nout["final_verdict"]')+1]
new='''verd={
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
}'''
s=s.replace(old,new); open(p,"w",encoding="utf-8").write(s)
