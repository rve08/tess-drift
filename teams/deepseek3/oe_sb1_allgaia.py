import requests,io,pandas as pd,time
u=pd.read_csv("cache/odd_eclipses/scanangle_sample.csv",dtype={"source_id":str})
ids=",".join(u.source_id.tolist())
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
def q(sql,tries=6):
    for k in range(tries):
        try:
            r=requests.get(TAP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":sql},timeout=600)
            if r.status_code==200 and r.text.startswith("source_id"): return pd.read_csv(io.StringIO(r.text))
            print("bad",r.status_code,len(r.text),r.text[:80].encode("ascii","replace").decode())
        except Exception as e: print("err",repr(e)[:100])
        time.sleep(8)
    return None
sql=f"SELECT source_id, solution_type, subtype, period, period_error, semi_amplitude_primary, significance, gof, efficiency, flags, eccentricity, arg_periastron, t_periastron, rv_n_obs_primary, rv_n_good_obs_primary, ra, dec, ref_flux_g FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids}) ORDER BY source_id, solution_type"
d=q(sql)
if d is not None:
    d.to_csv("cache/odd_eclipses/scanangle_all_nss_solutions.csv",index=False); print(d.shape); print(d[["source_id","solution_type","subtype","period","significance","gof","eccentricity","K" if False else "semi_amplitude_primary"]].to_string(index=False))
for tab in ["nss_acceleration_astro","nss_non_linear_spectro","nss_masses","nss_multiple_orbits"]:
    sql2=f"SELECT * FROM gaiadr4.{tab} WHERE source_id IN ({ids})"
    dd=q(sql2)
    print("===",tab, None if dd is None else dd.shape)
    if dd is not None and len(dd): print(dd[["source_id"]+[c for c in ["solution_type","period","significance","gof"] if c in dd.columns]].head(20).to_string(index=False)); dd.to_csv(f"cache/odd_eclipses/scanangle_{tab}.csv",index=False)
