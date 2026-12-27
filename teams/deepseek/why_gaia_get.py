from pathlib import Path
import requests, time, sys
OUT = Path(__file__).resolve().parent / "cache" / "why_349202681"
OUT.mkdir(parents=True, exist_ok=True)
T = "https://gea.esac.esa.int/tap-server/tap/sync"
SID = "5615836663438325632"
tables = [
    ("gaia_source", f"SELECT * FROM gaiadr4.gaia_source WHERE source_id={SID}"),
    ("nss_two_body_orbit", f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id={SID}"),
    ("nss_masses", f"SELECT * FROM gaiadr4.nss_masses WHERE source_id={SID}"),
    ("nss_acceleration_astro", f"SELECT * FROM gaiadr4.nss_acceleration_astro WHERE source_id={SID}"),
    ("nss_non_linear_spectro", f"SELECT * FROM gaiadr4.nss_non_linear_spectro WHERE source_id={SID}"),
    ("nss_multiple_orbits", f"SELECT * FROM gaiadr4.nss_multiple_orbits WHERE source_id={SID}"),
    ("vari_summary", f"SELECT * FROM gaiadr4.vari_summary WHERE source_id={SID}"),
    ("ap_xp", f"SELECT * FROM gaiadr4.ap_xp WHERE source_id={SID}"),
]

def q(sql, out):
    for k in range(4):
        try:
            r = requests.post(T, data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":sql}, timeout=300)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"):
                out.write_text(r.text, encoding="utf-8")
                print(out.name, "OK", len(r.text), "bytes", r.text.count("\n")-1, "rows", flush=True)
                return True
            print(out.name, "HTTP", r.status_code, r.text[:200].replace("\n"," "), flush=True)
        except Exception as e:
            print(out.name, "err", repr(e), flush=True)
        time.sleep(3 + 3*k)
    return False

for name, sql in tables:
    q(sql, OUT / ("gaia_" + name + ".csv"))
    time.sleep(0.4)
