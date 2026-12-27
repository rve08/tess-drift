"""Download Gaia DR4 epoch photometry and epoch RVS speeds for the 89 long-eclipse stars.

DataLink per source; raw files in teams/deepseek3/cache/odd/gaia/.
Also one TAP query for gaia_source metadata for the 89.
"""
from __future__ import annotations

import concurrent.futures as cf
import io
import pathlib
import time
import zipfile

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd" / "gaia"
OUT.mkdir(parents=True, exist_ok=True)
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
WEIGHED = {
    "394277090", "357031563", "287996698", "283270571", "196433833",
    "143149326", "9825807", "283027405", "107947020", "100527598", "400590337",
}


def stars():
    L = pd.read_csv(TEAM.parent / "claude" / "chat2" / "long_eclipses.csv",
                    dtype={"gaia_dr4": str, "tic": str})
    L["tic_s"] = L["tic"].fillna("").str.replace(".0", "", regex=False)
    return L[~L["tic_s"].isin(WEIGHED)].reset_index(drop=True)


def fetch(sid, tag, retr):
    dest = OUT / f"{sid}_{tag}.csv"
    if dest.exists() and dest.stat().st_size > 200:
        return sid, tag, "exists", dest.stat().st_size
    if dest.exists() and dest.stat().st_size <= 200:
        return sid, tag, "empty_cached", dest.stat().st_size
    params = {
        "ID": str(sid), "RELEASE": "Gaia DR4", "RETRIEVAL_TYPE": retr,
        "FORMAT": "csv", "DATA_STRUCTURE": "DATAMODEL_STANDARD",
    }
    last = ""
    for attempt in range(3):
        try:
            r = requests.get("https://gea.esac.esa.int/data-server/data", params=params,
                             timeout=(30, 180))
            head = r.content[:4]
            if r.ok and head[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(r.content))
                csvs = [n for n in z.namelist() if n.lower().endswith(".csv")]
                if csvs:
                    dest.write_bytes(z.read(csvs[0]))
                    return sid, tag, "saved", dest.stat().st_size
                last = f"zip-no-csv {z.namelist()[:3]}"
            elif r.ok and len(r.content) > 200:
                dest.write_bytes(r.content)
                return sid, tag, "saved", dest.stat().st_size
            elif r.ok:
                # DataLink returns an empty body when a source has no such product
                dest.write_bytes(b"")
                return sid, tag, "empty", len(r.content)
            else:
                last = f"HTTP {r.status_code}"
        except Exception as exc:
            last = repr(exc)[:120]
        time.sleep(3 * (attempt + 1))
    return sid, tag, "FAILED " + last, 0


def query(sql, name):
    dest = OUT / name
    if dest.exists() and dest.stat().st_size > 20:
        return
    r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
                                  "QUERY": sql}, timeout=(30, 300))
    r.raise_for_status()
    dest.write_text(r.text, encoding="utf-8")
    print(name, len(r.text), flush=True)


if __name__ == "__main__":
    L = stars()
    ids = L["gaia_dr4"].astype(str).tolist()
    jobs = [(sid, tag, retr) for sid in ids for tag, retr in [
        ("PHOT", "EPOCH_PHOTOMETRY"), ("RV", "EPOCH_PARAMETERS_RVS_SINGLE")]]
    t0 = time.time()
    with cf.ThreadPoolExecutor(max_workers=10) as ex:
        for i, res in enumerate(ex.map(lambda a: fetch(*a), jobs)):
            print(i, res, round(time.time() - t0, 1), flush=True)
    print("downloaded", round(time.time() - t0, 1), "s", flush=True)

    idlist = ",".join(ids)
    query(f"SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmdec, ruwe, "
          f"astrometric_excess_noise, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, "
          f"bp_rp, teff, logg, mh, ag, radial_velocity, radial_velocity_error, rv_nb_transits, "
          f"phot_variable_flag, non_single_star, has_epoch_photometry, has_rvs "
          f"FROM gaiadr4.gaia_source WHERE source_id IN ({idlist})",
          "gaia_source_89.csv")
    query(f"SELECT * FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN ({idlist})",
          "vari_eclipsing_binary_89.csv")
    print("done", flush=True)
