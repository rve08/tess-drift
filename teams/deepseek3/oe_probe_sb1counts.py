import requests, io, pandas as pd
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
def q(sql):
    r=requests.get(TAP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":sql},timeout=600)
    print(r.status_code,len(r.text),r.text[:150].replace("\n"," ").encode("ascii","replace").decode())
    try: return pd.read_csv(io.StringIO(r.text))
    except Exception as e: print("parse",e); return None
for tab in ["nss_two_body_orbit","nss_multiple_orbits","rvs_two_body_orbit","nss_acceleration_astro","nss_non_linear_spectro"]:
    d=q(f"SELECT solution_type, COUNT(*) AS n FROM gaiadr4.{tab} GROUP BY solution_type")
    if d is not None: print(tab,d.to_string(index=False))
# probe scan angle rows
d=q("SELECT source_id, period, period_error, semi_amplitude_primary, significance, gof, efficiency, flags, rv_used, rv_n_obs_primary, rv_n_good_obs_primary, conf_spectro_period, eccentricity, inclination, arg_periastron, t_periastron, n_significant_periods, original_solution_types, subtype FROM gaiadr4.nss_two_body_orbit WHERE solution_type='SB1ScanAngleK1'")
if d is not None:
    print(d.shape); print(d.head(10).to_string()); d.to_csv("cache/odd_eclipses/scanangle_probe.csv",index=False)
    print(d.describe(include="all").T.to_string()[:3000])
