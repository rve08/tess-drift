"""SIMBAD TAP via IDIA mirror. Writes cache/round5/simbad.json."""
from __future__ import annotations

import json
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "round5"
CACHE.mkdir(parents=True, exist_ok=True)

QUERIES = {
    32000625: "TIC 32000625",
    396486931: "TIC 396486931",
    33834253: "TIC 33834253",
    335265326: "TIC 335265326",
    55652785: "TIC 55652785",
    165310952: "TIC 165310952",
    268404844: "TIC 268404844",
    270204401: "TIC 270204401",
    387901176: "TIC 387901176",
    198076334: "TIC 198076334",
    349835367: "TIC 349835367",
    33862174: "TIC 33862174",
    167304040: "ASAS J063202-6750.7",
    236714379: "TIC 236714379",
    160472514: "TIC 160472514",
    278861826: "TIC 278861826",
}

URLS = [
    "https://simbad.idia.ac.za/simbad/sim-tap/sync",
    "https://simbad.harvard.edu/simbad/sim-tap/sync",
    "https://simbad.cds.unistra.fr/simbad/sim-tap/sync",
]

SESSION = requests.Session()
SESSION.headers["User-Agent"] = "tess-drift-grok-round5/1.0"


def tap(query, timeout=25):
    last = None
    for url in URLS:
        try:
            r = SESSION.post(
                url,
                data={"request": "doQuery", "lang": "adql", "format": "json", "query": query},
                timeout=timeout,
            )
            if r.status_code == 200:
                try:
                    return {"url": url, "result": r.json()}
                except Exception:
                    last = f"{url} non-json {r.text[:200]}"
                    continue
            last = f"{url} HTTP {r.status_code} {r.text[:150]}"
        except Exception as e:
            last = f"{url} {type(e).__name__}: {e}"
        time.sleep(0.4)
    return {"error": last}


def main():
    out = {}
    for tic, ident in QUERIES.items():
        print("SIMBAD", tic, ident, flush=True)
        q_ids = (
            "SELECT b.main_id, b.otype_txt, i.id FROM ident AS i "
            "JOIN ident AS i2 ON i.oidref = i2.oidref "
            "JOIN basic AS b ON b.oid = i.oidref "
            f"WHERE i2.id = '{ident}'"
        )
        q_refs = (
            "SELECT r.bibcode, r.title, r.year FROM ident AS i "
            "JOIN has_ref AS h ON h.oidref = i.oidref "
            "JOIN ref AS r ON r.oidbib = h.oidbibref "
            f"WHERE i.id = '{ident}'"
        )
        out[str(tic)] = {"ident": ident, "ids": tap(q_ids), "refs": tap(q_refs)}
        time.sleep(0.3)
    (CACHE / "simbad.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("wrote simbad.json")
    for tic, rec in out.items():
        refs = rec["refs"]
        n = None
        if "result" in refs and isinstance(refs["result"], dict) and "data" in refs["result"]:
            n = len(refs["result"]["data"])
        print(tic, "refs", n, refs.get("error"))


if __name__ == "__main__":
    main()
