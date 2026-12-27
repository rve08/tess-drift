import requests, pandas as pd, pathlib, time, sys
OUT = pathlib.Path("teams/deepseek2/cache/kill_two_tippers")
d = pd.read_csv(OUT / "mast_products.csv")
fails = ["tess-spoc", "gsfc-eleanor"]
for _, r in d.iterrows():
    u = str(r.dataURL)
    if not any(x in u for x in fails):
        continue
    url = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + requests.utils.quote(u, safe="")
    t = time.time()
    try:
        rr = requests.get(url, timeout=(20, 120))
        print(r.tic, r.provenance_name, r.sequence_number, rr.status_code, len(rr.content), rr.headers.get("content-type"), round(time.time() - t, 1))
        print("   head:", rr.content[:120])
        print("   url:", url[:200])
    except Exception as e:
        print("ERR", r.tic, r.provenance_name, repr(e)[:200], round(time.time() - t, 1))
