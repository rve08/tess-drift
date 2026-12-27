"""62-ds-a weigh DM Sge: step 1, own download of Gaia DR4 rows/products and TESS FFI cutouts."""
from __future__ import annotations

import io
import json
import pathlib
import time
import zipfile

import numpy as np
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "dm_sge"
OUT.mkdir(parents=True, exist_ok=True)
CUT = OUT / "cutouts"
CUT.mkdir(exist_ok=True)
SRC = 4515264384911734016
TIC = "353151196"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def query(sql: str, name: str | None = None):
    last = ""
    for k in range(6):
        try:
            r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL",
                                          "FORMAT": "csv", "QUERY": sql}, timeout=(30, 300))
            if r.status_code in (400, 401, 403):
                print(name, "TAP error", r.status_code, r.text[:300], flush=True)
            if r.status_code in (429, 500, 502, 503, 504):
                last = f"HTTP {r.status_code}"
                time.sleep(4 * (k + 1))
                continue
            r.raise_for_status()
            if name:
                (OUT / name).write_text(r.text, encoding="utf-8")
                print(name, len(r.text), "bytes", flush=True)
            return r.text
        except requests.RequestException as e:
            last = repr(e)[:150]
            time.sleep(4 * (k + 1))
    raise RuntimeError(f"TAP failed {name}: {last}")


def datalink(retrieval: str, name: str):
    dest = OUT / name
    if dest.exists() and dest.stat().st_size > 1000:
        print("exists", name, dest.stat().st_size, flush=True)
        return dest
    params = {"ID": str(SRC), "RELEASE": "Gaia DR4", "RETRIEVAL_TYPE": retrieval,
              "FORMAT": "csv", "DATA_STRUCTURE": "DATAMODEL_STANDARD"}
    for k in range(5):
        try:
            r = requests.get("https://gea.esac.esa.int/data-server/data", params=params,
                             timeout=(30, 300))
            print(retrieval, r.status_code, len(r.content), r.content[:20], flush=True)
            if r.ok and r.content[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(r.content))
                names = [n for n in z.namelist() if not n.endswith("/")]
                print(names[:8], flush=True)
                for n in names:
                    (OUT / (dest.stem + "__" + pathlib.Path(n).name)).write_bytes(z.read(n))
                main = [n for n in names if n.endswith(".csv")]
                if main:
                    dest.write_bytes(z.read(main[0]))
                    return dest
            elif r.ok and (b"source_id" in r.content[:200] or r.content[:5] == b"solut"):
                dest.write_bytes(r.content)
                return dest
            elif r.status_code == 404:
                print("not found", retrieval, r.text[:200], flush=True)
        except Exception as e:  # noqa: BLE001
            print("retry", retrieval, repr(e)[:150], flush=True)
        time.sleep(4 * (k + 1))
    print("FAILED product", retrieval, flush=True)
    return None


def main():
    query(f"SELECT * FROM gaiadr4.gaia_source WHERE source_id={SRC}", "gaia_source.csv")
    for tab in ["nss_two_body_orbit", "nss_masses", "nss_acceleration_astro",
                "nss_multiple_orbits", "nss_non_linear_spectro"]:
        try:
            t = query(f"SELECT * FROM gaiadr4.{tab} WHERE source_id={SRC}", f"{tab}.csv")
            print("==", tab, len(pd.read_csv(io.StringIO(t))), "rows", flush=True)
        except Exception as e:  # noqa: BLE001
            print(tab, "ERR", repr(e)[:200], flush=True)
    # RV epoch products (double speeds first, single as fallback) and photometry
    for ret, name in [("EPOCH_PARAMETERS_RVS_DOUBLE", "RVS_DOUBLE.csv"),
                      ("EPOCH_PARAMETERS_RVS_SINGLE", "RVS_SINGLE.csv"),
                      ("EPOCH_PHOTOMETRY", "EPOCH_PHOTOMETRY.csv"),
                      ("EPOCH_ASTROMETRY", "EPOCH_ASTROMETRY.csv")]:
        try:
            datalink(ret, name)
        except Exception as e:  # noqa: BLE001
            print("datalink exception", ret, repr(e)[:200], flush=True)

    # TESS cutouts (own download from the public archive)
    src = pd.read_csv(OUT / "gaia_source.csv")
    ra = float(src["ra"].iloc[0])
    dec = float(src["dec"].iloc[0])
    print("RA DEC", ra, dec, flush=True)
    from astroquery.mast import Tesscut
    for sec in [14, 40, 54, 80, 81]:
        f = CUT / f"s{sec:04d}.fits"
        if f.exists() and f.stat().st_size > 10000:
            print("cutout cached", sec, f.stat().st_size, flush=True)
            continue
        for k in range(4):
            try:
                out = Tesscut.get_cutouts(coordinates=f"{ra} {dec}", size=11, sector=sec)
                if not out:
                    raise RuntimeError("empty")
                out[0].writeto(f, overwrite=True)
                print("cutout done", sec, f.stat().st_size, flush=True)
                break
            except Exception as e:  # noqa: BLE001
                print("cutout retry", sec, repr(e)[:200], flush=True)
                time.sleep(5 * (k + 1))


if __name__ == "__main__":
    main()
