import pandas as pd,numpy as np,pathlib
u=pd.read_csv("cache/odd_eclipses/scanangle_sample.csv",dtype={"source_id":str,"tic":str})
oc=pd.read_csv("cache/odd_eclipses/scanangle/oc_tess.csv",dtype={"source_id":str,"tic":str})
for f in pathlib.Path("cache/odd_eclipses/scanangle/gaia").glob("*.csv"):
    sid=f.stem; s=u[u.source_id==sid].iloc[0]; P=float(s.P_pair)
    d=pd.read_csv(f); print("\n",sid,s.tic,"n",len(d),"columns",len(d.columns))
    print(" g_flux range",d.g_flux.min(),d.g_flux.max(),"nans",d.g_flux.isna().sum())
    g=oc[oc.source_id==sid].sort_values("t_centre")
    if len(g):
        T0=float(g.delay_s.iloc[0])/86400.0
        t=d.g_obs_time.values-1802.5  # convert J2010 to BTJD
        ph=((t-T0)/P)%1; d0=np.minimum(ph,1-ph)
        print(" P",P,"T0",T0,"phase points <.03",int((d0<.03).sum()),"<.05",int((d0<.05).sum()),"min phase",d0.min())
        # print points with d0<.06
        sel=d0<.06; print(d.loc[sel,["g_obs_time","g_flux","g_flux_error","g_n_obs"]].to_string())
