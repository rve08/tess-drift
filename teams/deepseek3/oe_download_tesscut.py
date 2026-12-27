"""57-ds3-a: own TESScut 11x11 cutouts for TIC 66033395, all sectors the service lists."""
from __future__ import annotations

import io
import pathlib
import time
import zipfile

import pandas as pd
import requests
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_eclipses" / "tesscut"
OUT.mkdir(parents=True, exist_ok=True)
ra, dec = 114.797556102384, -1.87146847967556


def main():
    r = requests.get("https://mast.stsci.edu/tesscut/api/v0.1/sector",
                     params={"ra": ra, "dec": dec}, timeout=120)
    r.raise_for_status()
    j = r.json()
    (OUT / "sectors.json").write_text(r.text, encoding="utf-8")
    secs = sorted(int(s["sector"]) for s in j["results"])
    print("sector list", secs, flush=True)
    rows = []
    for sec in secs:
        dest = OUT / f"s{sec:04d}.fits"
        if dest.exists() and dest.stat().st_size > 10000:
            print("cached", sec, dest.stat().st_size, flush=True)
            continue
        for attempt in range(4):
            try:
                u = "https://mast.stsci.edu/tesscut/api/v0.1/astrocut"
                rr = requests.get(u, params={"ra": ra, "dec": dec, "x": 11, "y": 11,
                                             "units": "px", "sector": sec}, timeout=600)
                print("sec", sec, "HTTP", rr.status_code, len(rr.content), flush=True)
                if rr.status_code != 200 or rr.content[:2] != b"PK":
                    raise RuntimeError(rr.text[:300])
                z = zipfile.ZipFile(io.BytesIO(rr.content))
                names = [n for n in z.namelist() if n.lower().endswith(".fits")]
                print("  zip", names, flush=True)
                if not names:
                    raise RuntimeError("no fits in zip")
                data = z.read(names[0])
                dest.write_bytes(data)
                h = fits.open(io.BytesIO(data))
                print("  wrote", dest.name, len(data), "ext", len(h), flush=True)
                break
            except Exception as exc:  # noqa: BLE001
                print("retry", sec, repr(exc)[:200], flush=True)
                time.sleep(5 * (attempt + 1))
    for sec in secs:
        f = OUT / f"s{sec:04d}.fits"
        if f.exists():
            rows.append({"sector": sec, "size": f.stat().st_size, "path": str(f)})
    pd.DataFrame(rows).to_csv(OUT / "cutouts.csv", index=False)


if __name__ == "__main__":
    main()
