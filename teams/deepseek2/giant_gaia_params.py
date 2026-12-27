"""Look up Gaia DR4 astrophysical parameters for the two candidate stars."""
import sys, requests

T = "https://gea.esac.esa.int/tap-server/tap/sync"
IDS = "5593826360487373696,3051609624280753664"


def q(sql):
    r = requests.post(T, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql}, timeout=180)
    if r.status_code != 200:
        print("HTTP", r.status_code, r.text[:500])
    return r.text


if __name__ == "__main__":
    print(q("SELECT table_name, description FROM TAP_SCHEMA.tables "
            "WHERE table_name LIKE '%astrophys%' OR table_name LIKE '%gaia_source%'")[:3000])
