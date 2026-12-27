import requests,io,pandas as pd,time
u=pd.read_csv("cache/odd_eclipses/scanangle_sample.csv",dtype={"source_id":str})
ids=",".join(u.source_id)
sql=f"SELECT source_id, solution_type, period, period_error, semi_amplitude_primary, semi_amplitude_primary_error, eccentricity, eccentricity_error, arg_periastron, arg_periastron_error, t_periastron, t_periastron_error, significance, gof, bic, ra, dec FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids}) AND solution_type='SB1ScanAngleK1'"
for k in range(5):
    r=requests.get("https://gea.esac.esa.int/tap-server/tap/sync",params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":sql},timeout=600)
    print(r.status_code,len(r.text),r.text[:100].encode("ascii","replace").decode())
    if r.status_code==200 and r.text.startswith("source_id"):
        d=pd.read_csv(io.StringIO(r.text)); d.to_csv("cache/odd_eclipses/scanangle_orbit_errors.csv",index=False); print(d.to_string()); break
    time.sleep(10)
