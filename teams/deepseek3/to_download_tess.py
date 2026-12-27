"""Job 72-ds3-a: download public TESS light curves and own 15x15 image cutouts."""
from __future__ import annotations

import io
import pathlib
import time
import urllib.parse
import zipfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import requests
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "tight_one"
LC = D / "tess_lc"
CUT = D / "cut"
LC.mkdir(parents=True, exist_ok=True)
CUT.mkdir(parents=True, exist_ok=True)
RA, DEC = 129.389052, -15.570351


def dl_lc(row):
    prov = row["provenance_name"]
    sec = int(row["sequence_number"])
    url = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + urllib.parse.quote(row["dataURL"], safe="")
    tag = prov.lower().replace("-", "").replace(" ", "")
    dest = LC / f"{tag}_s{sec:04d}.fits"
    if dest.exists() and dest.stat().st_size > 1000:
        return dest.name, "exists", dest.stat().st_size
    for k in range(5):
        try:
            r = requests.get(url, timeout=180)
            if r.ok and r.content[:6] == b"SIMPLE":
                dest.write_bytes(r.content)
                return dest.name, "ok", len(r.content)
            last = f"HTTP {r.status_code} {r.content[:80]!r}"
        except Exception as exc:  # noqa: BLE001
            last = repr(exc)[:120]
        time.sleep(3 * (k + 1))
    return dest.name, "FAILED " + last, 0


def dl_cut(sec):
    dest = CUT / f"tic100945834_s{sec:04d}.fits"
    if dest.exists() and dest.stat().st_size > 10000:
        return sec, "exists", dest.stat().st_size
    u = "https://mast.stsci.edu/tesscut/api/v0.1/astrocut"
    for k in range(5):
        try:
            r = requests.get(u, params={"ra": RA, "dec": DEC, "x": 15, "y": 15,
                                         "units": "px", "sector": sec}, timeout=600)
            if r.status_code == 200 and r.content[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(r.content))
                names = [n for n in z.namelist() if n.lower().endswith(".fits")]
                if names:
                    dest.write_bytes(z.read(names[0]))
                    return sec, "ok", dest.stat().st_size
                last = "zip no fits"
            else:
                last = f"HTTP {r.status_code} {r.text[:160]!r}"
        except Exception as exc:  # noqa: BLE001
            last = repr(exc)[:120]
        print("cut retry", sec, last, flush=True)
        time.sleep(5 * (k + 1))
    return sec, "FAILED " + last, 0


def main():
    d = pd.read_csv(D / "mast_products_all.csv")
    # Use QLP and TESS-SPOC ready-made light curves for all available sectors.
    sel = d[d.provenance_name.isin(["QLP", "TESS-SPOC"]) & d.dataURL.str.endswith(".fits")].copy()
    print("selected products", len(sel), flush=True)
    with ThreadPoolExecutor(max_workers=4) as ex:
        for res in ex.map(dl_lc, [r for _, r in sel.iterrows()]):
            print("LC", res, flush=True)

    # Own image cutouts: no more than 3 concurrent MAST requests.
    with ThreadPoolExecutor(max_workers=3) as ex:
        for res in ex.map(dl_cut, [8, 34, 61, 88, 99]):
            print("CUT", res, flush=True)
    for f in sorted(LC.glob("*.fits")):
        try:
            h = fits.open(f)
            info = []
            for i, hdu in enumerate(h):
                if i == 0:
                    continue
                cols = list(getattr(hdu, "columns", []).names) if hasattr(hdu, "columns") else []
                info.append((i, hdu.name, len(hdu.data) if getattr(hdu, "data", None) is not None else 0, cols[:8]))
            print(f.name, f.stat().st_size, info[:8], flush=True)
        except Exception as exc:  # noqa: BLE001
            print("FAILED inspect", f.name, repr(exc)[:160], flush=True)
    for f in sorted(CUT.glob("*.fits")):
        try:
            h = fits.open(f)
            info = []
            for i, hdu in enumerate(h):
                cols = list(getattr(hdu, "columns", []).names) if hasattr(hdu, "columns") else []
                info.append((i, hdu.name, len(hdu.data) if getattr(hdu, "data", None) is not None else 0, cols[:8]))
            print(f.name, f.stat().st_size, info, flush=True)
        except Exception as exc:  # noqa: BLE001
            print("FAILED inspect", f.name, repr(exc)[:160], flush=True)


if __name__ == "__main__":
    main()
