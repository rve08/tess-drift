import requests

T = "https://gea.esac.esa.int/tap-server/tap/sync"
q = ("SELECT table_name FROM tap_schema.tables WHERE table_name LIKE 'gaiadr4.%' "
     "AND (table_name LIKE '%epoch%' OR table_name LIKE '%rvs%' OR table_name LIKE '%vari%')")
r = requests.get(T, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=120)
print(r.status_code, len(r.text))
print(r.text[:4000])
