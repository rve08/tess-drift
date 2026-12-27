"""Download Gaia DR4 data for 48-ds3-b (two dim third-body candidates)."""
from __future__ import annotations

import io
import pathlib
import time
import zipfile

import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "two_dim" / "gaia"
OUT.mkdir(parents=True, exist_ok=True)
SIDS = {"23871462": 1498298211635183744, "146379120": 2976702439697559040}
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def fetch(sid, retrieval, tag):
    dest = OUT / f"{sid}_{tag}.csv"
    if dest.exists() and dest.stat().st_size > 200:
        print("exists", dest.name, dest.stat().st_size, flush=True)
        return
    params = {"ID": str(sid), "RELEASE": "Gaia DR4", "RETRIEVAL_TYPE": retrieval,
              "FORMAT": "csv", "DATA_STRUCTURE": "DATAMODEL_STANDARD"}
    for attempt in range(6):
        try:
            r = requests.get("https://gea.esac.esa.int/data-server/data",
                             params=params, timeout=(30, 300))
            print("fetch", sid, tag, r.status_code, len(r.content), r.content[:4], flush=True)
            if r.ok and r.content[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(r.content))
                names = [n for n in z.namelist() if not n.endswith("/")]
                csvs = [n for n in names if n.lower().endswith(".csv")]
                if csvs:
                    dest.write_bytes(z.read(csvs[0]))
                    print("wrote", dest.name, dest.stat().st_size, flush=True)
                    return
            elif r.ok and len(r.content) > 200:
                dest.write_bytes(r.content)
                print("wrote", dest.name, dest.stat().st_size, flush=True)
                return
            else:
                print("bad", r.status_code, r.text[:200], flush=True)
        except Exception as exc:
            print("retry", sid, tag, repr(exc)[:160], flush=True)
        time.sleep(4 * (attempt + 1))


def query(sql, name):
    dest = OUT / name
    if dest.exists() and dest.stat().st_size > 20:
        print("exists", name, dest.stat().st_size, flush=True)
        return
    for attempt in range(5):
        try:
            r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL",
                                          "FORMAT": "csv", "QUERY": sql},
                             timeout=(30, 180))
            print("tap", name, r.status_code, len(r.content), flush=True)
            if r.status_code == 200 and len(r.content) > 20:
                dest.write_text(r.text, encoding="utf-8")
                return
            print(r.text[:200], flush=True)
        except Exception as exc:
            print("tap retry", name, repr(exc)[:160], flush=True)
        time.sleep(5 * (attempt + 1))


if __name__ == "__main__":
    for tic, sid in SIDS.items():
        for retr, tag in [("EPOCH_ASTROMETRY", "ASTROMETRY"),
                          ("EPOCH_PHOTOMETRY", "PHOTOMETRY"),
                          ("EPOCH_PARAMETERS_RVS_SINGLE", "RVS_SINGLE")]:
            fetch(sid, retr, tag)
        query(f"SELECT * FROM gaiadr4.gaia_source WHERE source_id={sid}",
              f"{tic}_gaia_source.csv")
        for tab in ["vari_eclipsing_binary", "vari_summary", "nss_two_body_orbit",
                    "nss_acceleration_astro", "nss_non_linear_spectro", "nss_masses",
                    "astrophysical_parameters"]:
            query(f"SELECT * FROM gaiadr4.{tab} WHERE source_id={sid}", f"{tic}_{tab}.csv")
