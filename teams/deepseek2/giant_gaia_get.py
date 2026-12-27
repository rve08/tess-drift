import time, requests

T = "https://gea.esac.esa.int/tap-server/tap/sync"
IDS = "5593826360487373696,3051609624280753664"


def q(sql, out):
    for k in range(4):
        try:
            r = requests.post(T, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql}, timeout=300)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"):
                open(out, "w", encoding="utf-8").write(r.text)
                print(out, "OK", len(r.text), "bytes", r.text.count("\n") - 1, "rows")
                return r.text
            print(out, "HTTP", r.status_code, r.text[:120].replace("\n", " "))
        except Exception as e:
            print(out, "err", e)
        time.sleep(3 + 3 * k)
    return ""


for name, sql in [
    ("ap_xp", "SELECT * FROM gaiadr4.ap_xp WHERE source_id IN (%s)" % IDS),
    ("vari_lpv", "SELECT * FROM gaiadr4.vari_long_period_variable WHERE source_id IN (%s)" % IDS),
    ("vari_summary", "SELECT * FROM gaiadr4.vari_summary WHERE source_id IN (%s)" % IDS),
    ("nss_orbit", "SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id IN (%s)" % IDS),
    ("ap_class", "SELECT * FROM gaiadr4.ap_class WHERE source_id IN (%s)" % IDS),
]:
    q(sql, "giant_gaia_%s.csv" % name)
