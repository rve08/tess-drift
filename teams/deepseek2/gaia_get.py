"""Small Gaia DR4 TAP / DataLink helper for TIC 158631654 (6-heavy-dark)."""
from __future__ import annotations

import io
import pathlib
import sys
import time
import zipfile

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
GAIA = TEAM / "cache" / "gaia"
GAIA.mkdir(parents=True, exist_ok=True)
SOURCE = 2102510053312028928
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def query(sql: str, name: str | None = None, timeout=(30, 300)) -> str:
    last = None
    for attempt in range(6):
        try:
            r = requests.get(
                TAP,
                params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql},
                timeout=timeout,
            )
            if r.status_code in (500, 502, 503, 504, 429):
                last = f"HTTP {r.status_code}"
                print("tap busy", r.status_code, "retry", attempt + 1, flush=True)
                time.sleep(5 * (attempt + 1))
                continue
            r.raise_for_status()
            break
        except requests.RequestException as exc:
            last = repr(exc)[:150]
            print("tap retry", last, flush=True)
            time.sleep(5 * (attempt + 1))
    else:
        raise RuntimeError(f"TAP failed: {last}")
    if name:
        (GAIA / name).write_text(r.text, encoding="utf-8")
        print(name, len(r.text), "bytes", flush=True)
    return r.text


def datalink(retrieval: str, name: str, force=False):
    dest = GAIA / name
    if dest.exists() and dest.stat().st_size > 1000 and not force:
        print("exists", dest.name, dest.stat().st_size)
        return dest
    params = {
        "ID": str(SOURCE),
        "RELEASE": "Gaia DR4",
        "RETRIEVAL_TYPE": retrieval,
        "FORMAT": "csv",
        "DATA_STRUCTURE": "DATAMODEL_STANDARD",
    }
    for attempt in range(4):
        try:
            t = time.time()
            r = requests.get(
                "https://gea.esac.esa.int/data-server/data", params=params, timeout=(30, 300)
            )
            print(retrieval, r.status_code, len(r.content), r.content[:20], round(time.time() - t, 1), flush=True)
            if r.ok and r.content[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(r.content))
                print(z.namelist()[:5], flush=True)
                names = z.namelist()
                # write all members with a prefix, plus the main csv under the requested name
                short = [n for n in names if not n.endswith("/")]
                for n in short:
                    pref = dest.parent / (dest.stem + "__" + pathlib.Path(n).name)
                    pref.write_bytes(z.read(n))
                main = [n for n in short if n.endswith(".csv")]
                if main:
                    dest.write_bytes(z.read(main[0]))
                return dest
            elif r.ok and r.content[:5] == b"solut" or (r.ok and b"source_id" in r.content[:200]):
                dest.write_bytes(r.content)
                return dest
        except Exception as exc:
            print("retry", retrieval, repr(exc)[:120], flush=True)
        time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"DataLink failed for {retrieval}")


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "tables"
    if what == "tables":
        query(
            "SELECT table_name, description FROM tap_schema.tables "
            "WHERE table_name LIKE 'gaiadr4.%' ORDER BY table_name",
            "tap_tables.csv",
        )
    elif what == "source":
        query(
            f"SELECT * FROM gaiadr4.gaia_source WHERE source_id={SOURCE}",
            "gaia_source.csv",
        )
        df = pd.read_csv(GAIA / "gaia_source.csv")
        print(df.T.to_string())
    elif what == "nss":
        for tab in [
            "nss_two_body_orbit",
            "nss_masses",
            "nss_acceleration_astro",
            "nss_multiple_orbits",
            "nss_non_linear_spectro",
        ]:
            try:
                t = query(
                    f"SELECT * FROM gaiadr4.{tab} WHERE source_id={SOURCE}",
                    f"{tab}.csv",
                )
                d = pd.read_csv(io.StringIO(t))
                print("==", tab, "rows", len(d))
                if len(d):
                    print(d.T.to_string())
            except Exception as exc:
                print(tab, "ERR", repr(exc)[:200])
    elif what == "columns":
        for tab in sys.argv[2:]:
            t = query(
                "SELECT column_name, description, datatype, unit FROM tap_schema.columns "
                f"WHERE table_name='gaiadr4.{tab}'"
            )
            print(t)
    elif what == "datalink":
        datalink("EPOCH_ASTROMETRY", "EPOCH_ASTROMETRY.csv")
        datalink("EPOCH_PARAMETERS_RVS_SINGLE", "EPOCH_PARAMETERS_RVS_SINGLE.csv")
        try:
            datalink("EPOCH_PARAMETERS_RVS_DOUBLE", "EPOCH_PARAMETERS_RVS_DOUBLE.csv")
        except Exception as exc:
            print("no double", exc)


if __name__ == "__main__":
    main()
