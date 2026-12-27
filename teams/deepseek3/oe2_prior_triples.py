import pandas as pd
u=pd.read_csv("teams/deepseek3/cache/odd_eclipses/scanangle_sample.csv",dtype={"source_id":str})
for f in ["teams/grok/cache/long_eclipses/zenodo/25327250/gaia_dr4_compact_triple_candidates_catalog_v2.0.0.csv","teams/grok/cache/dark/zenodo/doos_catalog.csv","teams/grok/cache/long_eclipses/zenodo/25597508/ltte_all_fits.csv"]:
    try:
        d=pd.read_csv(f,dtype=str)
        idcol="gaia_dr4_source_id" if "gaia_dr4_source_id" in d.columns else "source_id"
        m=d[d[idcol].isin(set(u.source_id))]
        print("\n==",f.split('/')[-1],len(m)); print(m[[c for c in ["source_id","gaia_dr4_source_id","prior_art_status","outer_solution_type","P_out_days","P_out","etv_status","solution_type"] if c in m.columns]].to_string(index=False))
    except Exception as e: print(e)
