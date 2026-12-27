"""See whether VizieR and Gaia TAP are up, and test multi-ID KIC query."""
from __future__ import annotations

import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "pos"


def get(url: str, name: str, data: bytes | None = None) -> None:
    dest = CACHE / name
    try:
        req = urllib.request.Request(url, data=data, method="POST" if data else "GET")
        with urllib.request.urlopen(req, timeout=40) as resp:
            dest.write_bytes(resp.read())
        text = dest.read_text(encoding="utf-8", errors="replace")
        print(name, dest.stat().st_size, "unreach" if "not currently reachable" in text else "ok", flush=True)
        for ln in text.splitlines():
            if ln[:1].isdigit() or ln.startswith("OGLE") or ln.startswith(" 9") or ln.startswith(" 2"):
                print(" ", ln[:120], flush=True)
    except Exception as exc:  # noqa: BLE001
        print(name, "FAIL", type(exc).__name__, exc, flush=True)


def main() -> None:
    get(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=V/133/kic&KIC=2856960&-out=KIC,RAJ2000,DEJ2000,kepmag",
        "kic_2856960.tsv",
    )
    get(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=V/133/kic&KIC=2856960,9777987,6669809&-out.max=10&-out=KIC,RAJ2000,DEJ2000,kepmag",
        "kic_multi.tsv",
    )
    get(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/AcA/66/405/ident&-out.max=20&-out=Star,RAJ2000,DEJ2000",
        "ogle_ident_probe.tsv",
    )
    get(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        "gaia_probe.json",
        urllib.parse.urlencode(
            {
                "REQUEST": "doQuery",
                "LANG": "ADQL",
                "FORMAT": "json",
                "QUERY": "SELECT TOP 1 source_id FROM gaiadr4.gaia_source",
            }
        ).encode(),
    )


if __name__ == "__main__":
    main()
