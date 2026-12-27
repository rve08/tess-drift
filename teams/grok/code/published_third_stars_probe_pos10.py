"""Probe MAST, OGLE, ExoFOP, and VizieR again."""
from __future__ import annotations

import json
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "pos"


def get(url: str, name: str, data: bytes | None = None, headers: dict | None = None) -> None:
    dest = CACHE / name
    try:
        req = urllib.request.Request(url, data=data, headers=headers or {}, method="POST" if data else "GET")
        with urllib.request.urlopen(req, timeout=40) as resp:
            dest.write_bytes(resp.read())
        text = dest.read_text(encoding="utf-8", errors="replace")
        flag = "unreach" if "not currently reachable" in text else "ok"
        print(name, dest.stat().st_size, flag, text[:140].replace("\n", " | "), flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print(name, "FAIL", type(exc).__name__, exc, flush=True)


def main() -> None:
    get(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=V/133/kic&KIC=2856960&-out=KIC,RAJ2000,DEJ2000,kepmag",
        "kic_2856960.tsv",
    )
    get("https://archive.stsci.edu/kepler/kic10/search.php?kic_kepler_id=2856960&action=Search", "mast_kic2.html")
    get(
        "https://mast.stsci.edu/api/v0/invoke",
        "mast_invoke.json",
        data=json.dumps(
            {
                "service": "Mast.Catalogs.Filtered.Kic",
                "params": {"columns": "kic_kepler_id,ra,dec,kepmag", "filters": [{"paramName": "kic_kepler_id", "values": [2856960]}]},
                "format": "json",
            }
        ).encode(),
        headers={"Content-type": "application/json"},
    )
    get("https://exofop.ipac.caltech.edu/tess/target.php?id=165550395&json", "exofop_tic.json")
    get(
        "https://ogledb.astrouw.edu.pl/~ogle/OCVS/blg/ecl/query.php?star=OGLE-BLG-ECL-028238",
        "ogle_query.html",
    )


if __name__ == "__main__":
    main()
