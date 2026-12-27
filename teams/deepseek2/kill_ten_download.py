"""37-ds2-b-kill-ten: download Gaia DR4 per-visit speeds, astrometry and photometry for 11 stars."""
from __future__ import annotations

import concurrent.futures as cf
import io
import pathlib
import time
import zipfile

import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "kill_ten"
OUT.mkdir(parents=True, exist_ok=True)

STARS = [
    ("51172131", "987186108294034560", "0.354397"),
    ("272082148", "2080432443944740992", "0.264103"),
    ("263306118", "5820330811008642560", "0.393021"),
    ("450338244", "1445773647822084352", "0.247140"),
    ("63219967", "3890176631331173376", "0.280624"),
    ("383190695", "3851755945549889664", "0.259167"),
    ("419472072", "1851500963259753856", "0.442189"),
    ("24077360", "1379241370296128768", "0.358835"),
    ("288549085", "3529538466688704640", "0.392880"),
    ("243569925", "1814186046872177792", "0.534202"),
    ("26271720", "6326203874565908224", "0.333880"),
]

PRODUCTS = [
    ("EPOCH_PARAMETERS_RVS_SINGLE", "RVS_SINGLE", "zip"),
    ("EPOCH_ASTROMETRY", "ASTROMETRY", "zip"),
    ("EPOCH_PHOTOMETRY", "PHOTOMETRY", "csv"),
]


def valid(path, kind):
    try:
        if path.stat().st_size < 300:
            return False
        h = path.open("r", encoding="utf-8", errors="replace").read(200)
        if kind == "PHOTOMETRY":
            return h.startswith("solution_id")
        return "solution_id" in h
    except Exception:
        return False


def fetch(tic, sid, retr, tag, kind):
    dest = OUT / f"{tic}_{tag}.csv"
    if valid(dest, kind):
        return "cached", tic, tag
    params = {"ID": str(sid), "RELEASE": "Gaia DR4", "RETRIEVAL_TYPE": retr, "FORMAT": "csv"}
    if kind == "zip":
        params["DATA_STRUCTURE"] = "DATAMODEL_STANDARD"
    last = ""
    for attempt in range(5):
        try:
            r = requests.get("https://gea.esac.esa.int/data-server/data", params=params,
                             timeout=(30, 300))
            if kind == "zip":
                if r.ok and r.content[:2] == b"PK":
                    z = zipfile.ZipFile(io.BytesIO(r.content))
                    csvs = [n for n in z.namelist() if n.lower().endswith(".csv")]
                    if csvs:
                        dest.write_bytes(z.read(csvs[0]))
                        return "done", tic, tag
                    last = "zip no csv " + str(z.namelist()[:4])
                elif r.ok and r.content[:20].startswith(b"solution_id"):
                    dest.write_bytes(r.content)
                    return "done", tic, tag
                else:
                    last = f"HTTP {r.status_code} {r.content[:100]!r}"
            else:
                if r.ok and r.text[:20].startswith("solution_id"):
                    dest.write_text(r.text, encoding="utf-8")
                    return "done", tic, tag
                last = f"HTTP {r.status_code} {r.text[:100]!r}"
        except Exception as e:
            last = repr(e)[:200]
        time.sleep(4 * (attempt + 1))
    print("FAILED", tic, tag, last, flush=True)
    return "failed", tic, tag


if __name__ == "__main__":
    jobs = [(tic, sid, retr, tag, kind) for tic, sid, _ in STARS
            for retr, tag, kind in PRODUCTS]
    t0 = time.time()
    with cf.ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(fetch, *j) for j in jobs]
        for i, f in enumerate(cf.as_completed(futs), 1):
            s, tic, tag = f.result()
            print(i, len(jobs), s, tic, tag, round(time.time() - t0, 1), flush=True)
    print("downloaded", len(list(OUT.glob('*.csv'))), "files")
