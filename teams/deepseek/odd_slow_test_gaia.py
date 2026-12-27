import requests, json, time
sid = 477083425351097216
q = f"SELECT source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax FROM gaiadr4.gaia_source WHERE source_id={sid}"
url = "https://gea.esac.esa.int/tap-server/tap/sync"
t0 = time.time()
try:
    r = requests.get(url, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
                                  "QUERY": q}, timeout=60)
    print(r.status_code, round(time.time()-t0,1), r.text[:500])
except Exception as e:
    print("FAIL", repr(e)[:200])
