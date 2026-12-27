import requests
T = "https://gea.esac.esa.int/tap-server/tap/sync"


def q(sql):
    r = requests.post(T, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql}, timeout=180)
    return r.text


txt = q("SELECT table_name FROM TAP_SCHEMA.tables WHERE table_name LIKE 'gaiadr4.%rv%' OR table_name LIKE 'gaiadr4.%rvs%'")
print(txt[:2000])
for tab in ["gaiadr4.ap_rvs_epoch", "gaiadr4.ap_rvs", "gaiadr4.all_source_rvs"]:
    txt = q("SELECT column_name FROM TAP_SCHEMA.columns WHERE table_name='%s'" % tab)
    names = [x.strip() for x in txt.splitlines()[1:] if x and not x.startswith("<")]
    print(tab, len(names), names[:60])
