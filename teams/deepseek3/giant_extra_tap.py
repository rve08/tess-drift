import pathlib
import time

import requests

OUT = pathlib.Path(__file__).resolve().parent / "cache" / "giant" / "gaia"
SID = 5593826360487373696
QUERIES = {
    "nss_masses.csv": f"SELECT * FROM gaiadr4.nss_masses WHERE source_id={SID}",
    "astrophysical_parameters.csv": f"SELECT * FROM gaiadr4.astrophysical_parameters WHERE source_id={SID}",
    "nss_multiplicity.csv": f"SELECT * FROM gaiadr4.nss_multiplicity WHERE source_id={SID}",
}
for name, q in QUERIES.items():
    for k in range(4):
        r = requests.get(
            "https://gea.esac.esa.int/tap-server/tap/sync",
            params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q},
            timeout=(20, 120),
        )
        print(name, k, r.status_code, len(r.content), flush=True)
        if r.status_code == 200 and len(r.content) > 20:
            (OUT / name).write_text(r.text, encoding="utf-8")
            print(r.text[:500], flush=True)
            break
        print(r.text[:150], flush=True)
        time.sleep(8)
