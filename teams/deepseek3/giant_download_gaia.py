"""Download Gaia DR4 epoch products and catalogue rows for TIC 150085705.

Job 41-gpt-0-kill-giant.  Raw products are kept in our own cache/giant/gaia/.
"""
from __future__ import annotations

import io
import pathlib
import time
import zipfile

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "giant" / "gaia"
OUT.mkdir(parents=True, exist_ok=True)
SID = 5593826360487373696
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def fetch(retrieval: str, tag: str) -> pathlib.Path | None:
    dest = OUT / f"{tag}.csv"
    if dest.exists() and dest.stat().st_size > 1000:
        print("exists", dest.name, dest.stat().st_size, flush=True)
        return dest
    params = {
        "ID": str(SID),
        "RELEASE": "Gaia DR4",
        "RETRIEVAL_TYPE": retrieval,
        "FORMAT": "csv",
        "DATA_STRUCTURE": "DATAMODEL_STANDARD",
    }
    last = None
    for attempt in range(6):
        try:
            t0 = time.time()
            r = requests.get(
                "https://gea.esac.esa.int/data-server/data",
                params=params,
                timeout=(30, 300),
            )
            head = r.content[:4]
            print(tag, r.status_code, len(r.content), head, round(time.time() - t0, 1), flush=True)
            if r.ok and head[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(r.content))
                names = [n for n in z.namelist() if not n.endswith("/")]
                csvs = [n for n in names if n.lower().endswith(".csv")]
                print("zip members", names[:8], flush=True)
                if csvs:
                    dest.write_bytes(z.read(csvs[0]))
                    print("wrote", dest.name, dest.stat().st_size, flush=True)
                    return dest
            elif r.ok and len(r.content) > 1000:
                dest.write_bytes(r.content)
                print("wrote", dest.name, dest.stat().st_size, flush=True)
                return dest
            else:
                last = f"HTTP {r.status_code} {r.content[:200]!r}"
                print("bad", str(last)[:300], flush=True)
        except Exception as exc:
            last = repr(exc)[:300]
            print("err", last, flush=True)
        time.sleep(4 * (attempt + 1))
    print("FAILED", tag, last, flush=True)
    return None


def query(sql: str, name: str, attempts: int = 6) -> pathlib.Path | None:
    dest = OUT / name
    if dest.exists() and dest.stat().st_size > 20:
        print("exists", name, dest.stat().st_size, flush=True)
        return dest
    last = None
    for attempt in range(attempts):
        try:
            r = requests.get(
                TAP,
                params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql},
                timeout=(30, 300),
            )
            if r.status_code in (500, 502, 503, 504, 429):
                last = f"HTTP {r.status_code}"
                print("tap busy", r.status_code, "retry", attempt + 1, flush=True)
                time.sleep(5 * (attempt + 1))
                continue
            r.raise_for_status()
            dest.write_text(r.text, encoding="utf-8")
            print(name, len(r.text), "bytes", flush=True)
            return dest
        except requests.RequestException as exc:
            last = repr(exc)[:200]
            print("tap retry", last, flush=True)
            time.sleep(5 * (attempt + 1))
    print("TAP FAILED", name, last, flush=True)
    return None


if __name__ == "__main__":
    for retr, tag in [
        ("EPOCH_PARAMETERS_RVS_SINGLE", "RVS_SINGLE"),
        ("EPOCH_ASTROMETRY", "ASTROMETRY"),
        ("EPOCH_PHOTOMETRY", "PHOTOMETRY"),
    ]:
        try:
            fetch(retr, tag)
        except Exception as exc:
            print("fetch exception", tag, repr(exc)[:300], flush=True)

    query(
        f"SELECT * FROM gaiadr4.gaia_source WHERE source_id={SID}",
        "gaia_source.csv",
    )
    for tab in [
        "astrophysical_parameters",
        "vari_eclipsing_binary",
        "vari_summary",
        "vari_classifier_result",
        "nss_two_body_orbit",
        "nss_acceleration_astro",
        "nss_non_linear_spectro",
        "nss_masses",
        "agn_cross_match",
        "qso_candidates",
        "galaxy_candidates",
    ]:
        try:
            query(f"SELECT * FROM gaiadr4.{tab} WHERE source_id={SID}", f"{tab}.csv")
        except Exception as exc:
            print("query exception", tab, repr(exc)[:300], flush=True)
    print("done", flush=True)
