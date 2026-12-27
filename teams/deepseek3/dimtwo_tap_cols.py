import time
import requests

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
q = ("SELECT column_name, description, unit FROM tap_schema.columns "
     "WHERE table_name='gaiadr4.nss_two_body_orbit' AND "
     "(column_name LIKE '%flux%' OR column_name LIKE '%mass%' OR column_name LIKE '%semi_major%')")
for i in range(8):
    r = requests.post(TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q},
                      timeout=(30, 120))
    print(i, r.status_code, len(r.content), flush=True)
    if r.status_code == 200 and len(r.content) > 50 and r.text.startswith("column_name") or "flux_factor" in r.text:
        print(r.text[:6000])
        open("dimtwo_tap_flux_docs.csv", "w", encoding="utf-8").write(r.text)
        break
    time.sleep(10)
