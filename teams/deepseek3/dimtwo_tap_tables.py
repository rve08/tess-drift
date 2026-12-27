import requests

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
queries = [
    "SELECT table_name FROM tap_schema.tables WHERE table_name LIKE '%astro%' OR table_name LIKE '%lum%' OR table_name LIKE '%param%'",
    "SELECT column_name FROM tap_schema.columns WHERE table_name='gaiadr4.gaia_source' AND column_name LIKE '%lum%'",
]
for q in queries:
    r = requests.post(TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q},
                      timeout=(30, 120))
    print(r.status_code, len(r.content))
    print(r.text[:2000])
