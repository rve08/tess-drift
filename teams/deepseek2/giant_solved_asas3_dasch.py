"""Fetch ASAS-3 and DASCH light curves for the giant C and test the dip."""
import json, pathlib, time
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "giant_solved"
OUT.mkdir(parents=True, exist_ok=True)

def get(url, params=None, tries=4, timeout=180):
    for k in range(tries):
        try:
            r = requests.get(url, params=params, timeout=timeout)
            print("GET", url.split("/")[2], params, r.status_code, len(r.content), flush=True)
            if r.status_code == 200:
                return r
        except Exception as e:
            print("ERR", repr(e)[:200], flush=True)
        time.sleep(3 * (k + 1))
    return None

def main():
    # ASAS-3 target and neighbours
    for name, asasid in [("target", "074823-3423.1"), ("n1", "074824-3423.1"),
                         ("n2", "074825-3423.1"), ("n3", "074824-3423.0")]:
        r = get(f"http://www.astrouw.edu.pl/cgi-asas/asas_cgi_get_data?{asasid},asas3")
        if r is not None:
            (OUT / f"asas3_{name}_{asasid}.txt").write_bytes(r.content)
    # DASCH lightcurve for the APASS source
    body = dict(refcat="apass", ref_number=407482342342305, gsc_bin_index=36770058)
    for k in range(4):
        try:
            r = requests.post("https://api.starglass.cfa.harvard.edu/public/dasch/dr7/lightcurve",
                              json=body, headers={"accept": "application/json"}, timeout=300)
            print("DASCH", r.status_code, len(r.content), r.text[:200], flush=True)
            if r.status_code == 200:
                (OUT / "dasch_target_lightcurve.json").write_bytes(r.content)
                break
        except Exception as e:
            print("DASCH ERR", repr(e)[:200], flush=True)
        time.sleep(5 * (k + 1))

if __name__ == "__main__":
    main()
