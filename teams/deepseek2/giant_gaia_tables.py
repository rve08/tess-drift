import requests
T = "https://gea.esac.esa.int/tap-server/tap/sync"


def q(sql):
    r = requests.post(T, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql}, timeout=120)
    print("HTTP", r.status_code)
    return r.text


txt = q("SELECT table_name FROM TAP_SCHEMA.tables WHERE table_name LIKE 'gaiadr4.%'")
print(txt[:200])
names = [x.split(",")[0] for x in txt.splitlines()[1:] if x and not x.startswith("<")]
print(len(names))
print(names)
