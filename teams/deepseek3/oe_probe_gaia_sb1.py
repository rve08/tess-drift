import requests, pandas as pd, io
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
def q(sql, name):
    r=requests.get(TAP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":sql},timeout=300)
    print(name,r.status_code,len(r.text),r.text[:200].replace("\n"," ").encode("ascii","replace").decode())
    try: return pd.read_csv(io.StringIO(r.text))
    except Exception as e: print("parse err",e); return None
t=q("SELECT table_name FROM tap_schema.tables WHERE table_name LIKE 'gaiadr4.%' AND (table_name LIKE '%nss%' OR table_name LIKE '%rvs%')","tables")
print(t.to_string() if t is not None else "")
for tab in ["nss_two_body_orbit","nss_multiple_orbits"]:
    try:
        c=q(f"SELECT column_name, description FROM tap_schema.columns WHERE table_name='gaiadr4.{tab}' AND (column_name LIKE '%type%' OR column_name LIKE '%period%' OR column_name LIKE '%source%' OR column_name LIKE '%signif%' OR column_name LIKE '%flag%' OR column_name LIKE '%primary%' OR column_name LIKE '%secondary%' OR column_name LIKE '%semi_amplitude%' OR column_name LIKE '%gof%' OR column_name LIKE '%bic%' OR column_name LIKE '%effic%' OR column_name LIKE '%rv_used%' OR column_name LIKE '%nss%')",tab+"_cols")
        print(c.to_string()[:6000] if c is not None else "")
    except Exception as e: print("err",e)
