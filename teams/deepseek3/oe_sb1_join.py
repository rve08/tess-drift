import requests, io, pandas as pd
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
def q(sql):
    r=requests.get(TAP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":sql},timeout=900)
    print(r.status_code,len(r.text),r.text[:200].replace("\n"," ").encode("ascii","replace").decode())
    try: return pd.read_csv(io.StringIO(r.text))
    except Exception as e: print("parse",e); return None
# columns in vari_eclipsing_binary relevant
c=q("SELECT column_name,description FROM tap_schema.columns WHERE table_name='gaiadr4.vari_eclipsing_binary' AND (column_name LIKE '%freq%' OR column_name LIKE '%depth%' OR column_name LIKE '%duration%' OR column_name LIKE '%class%' OR column_name LIKE '%phase%' OR column_name LIKE '%ranking%' OR column_name LIKE '%model%' OR column_name LIKE '%flag%' OR column_name LIKE '%score%')")
print(c.to_string()[:5000] if c is not None else "")
d=q("SELECT COUNT(*) AS n FROM gaiadr4.nss_two_body_orbit n JOIN gaiadr4.vari_eclipsing_binary e ON n.source_id=e.source_id WHERE n.solution_type='SB1ScanAngleK1' AND n.period > 20.0/e.frequency AND e.frequency>0")
print(d)
d2=q("SELECT n.source_id,n.period,n.period_error,n.semi_amplitude_primary,n.significance,n.gof,n.efficiency,n.flags,n.rv_n_obs_primary,n.rv_n_good_obs_primary,n.eccentricity,n.arg_periastron,n.t_periastron,n.subtype,n.original_solution_types,e.frequency,e.global_ranking,e.derived_primary_ecl_depth,e.derived_primary_ecl_phase,e.derived_primary_ecl_duration,e.derived_secondary_ecl_depth,e.derived_secondary_ecl_phase,e.derived_secondary_ecl_duration,e.sample_classification,e.reduced_chi2,e.geom_model_reference_level FROM gaiadr4.nss_two_body_orbit n JOIN gaiadr4.vari_eclipsing_binary e ON n.source_id=e.source_id WHERE n.solution_type='SB1ScanAngleK1' AND n.period > 20.0/e.frequency AND e.frequency>0")
if d2 is not None:
    print(d2.shape); d2.to_csv("cache/odd_eclipses/scanangle_eb_join.csv",index=False); print(d2.head(10).to_string())
