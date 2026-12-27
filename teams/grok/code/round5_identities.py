"""Resolve names and catalogue flags for shortlist2 stars. Writes cache/round5/identities.json."""
from __future__ import annotations

import json
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "round5"
CACHE.mkdir(parents=True, exist_ok=True)

TICS = [
    32000625, 396486931, 33834253, 335265326, 55652785, 165310952,
    268404844, 270204401, 387901176, 198076334, 349835367, 33862174,
    167304040, 236714379, 160472514, 278861826,
]

SESSION = requests.Session()
SESSION.headers["User-Agent"] = "tess-drift-grok-round5/1.0 (literature search)"


def get(url, **kwargs):
    last = None
    for i in range(4):
        try:
            r = SESSION.get(url, timeout=60, **kwargs)
            if r.status_code == 200:
                return r
            last = f"HTTP {r.status_code}"
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
        time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"{url}: {last}")


def post(url, data, **kwargs):
    last = None
    for i in range(4):
        try:
            r = SESSION.post(url, data=data, timeout=90, **kwargs)
            if r.status_code == 200:
                return r
            last = f"HTTP {r.status_code} {r.text[:200]}"
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
        time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"{url}: {last}")


def exofop(tic):
    url = f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json"
    try:
        r = get(url)
        return r.json()
    except Exception as e:
        return {"error": str(e)}


def simbad_ids(tic):
    adql = f"""
    SELECT b.main_id, i.id
    FROM ident AS i
    JOIN ident AS i2 ON i.oidref = i2.oidref
    JOIN basic AS b ON b.oid = i.oidref
    WHERE i2.id = 'TIC {tic}'
    """
    try:
        r = post(
            "https://simbad.cds.unistra.fr/simbad/sim-tap/sync",
            data={"request": "doQuery", "lang": "adql", "format": "json", "query": adql},
        )
        return r.json()
    except Exception as e:
        return {"error": str(e)}


def simbad_refs(tic):
    adql = f"""
    SELECT r.bibcode, r.doi, r.title
    FROM ident AS i
    JOIN has_ref AS h ON h.oidref = i.oidref
    JOIN ref AS r ON r.oidbib = h.oidbibref
    WHERE i.id = 'TIC {tic}'
    """
    try:
        r = post(
            "https://simbad.cds.unistra.fr/simbad/sim-tap/sync",
            data={"request": "doQuery", "lang": "adql", "format": "json", "query": adql},
        )
        return r.json()
    except Exception as e:
        return {"error": str(e)}


def gaia_tap(query, url):
    try:
        r = post(url, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": query})
        return r.json()
    except Exception as e:
        return {"error": str(e)}


def main():
    out = {}
    gaia_ids = []
    for tic in TICS:
        print("ExoFOP", tic, flush=True)
        exo = exofop(tic)
        print("SIMBAD ids", tic, flush=True)
        ids = simbad_ids(tic)
        print("SIMBAD refs", tic, flush=True)
        refs = simbad_refs(tic)
        rec = {"exofop": exo, "simbad_ids": ids, "simbad_refs": refs}
        out[str(tic)] = rec
        # try to extract Gaia DR3 id from ExoFOP names
        names = []
        if isinstance(exo, dict):
            basic = exo.get("basic_info") or exo.get("basicInfo") or {}
            if isinstance(basic, dict):
                names = basic.get("star_name") or basic.get("starName") or []
            if not names:
                # dump keys for later
                rec["exofop_keys"] = list(exo.keys())[:40]
        rec["parsed_names"] = names
        time.sleep(0.4)

    (CACHE / "identities_raw.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("wrote", CACHE / "identities_raw.json")


if __name__ == "__main__":
    main()
