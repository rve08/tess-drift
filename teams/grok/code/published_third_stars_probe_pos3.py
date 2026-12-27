"""Probe VizieR catalogue names for KIC, TIC, OGLE."""
from __future__ import annotations

import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "pos"


def get(url: str, name: str) -> None:
    dest = CACHE / name
    try:
        with urllib.request.urlopen(url, timeout=40) as resp:
            dest.write_bytes(resp.read())
        print(name, "ok", dest.stat().st_size, flush=True)
        text = dest.read_text(encoding="utf-8", errors="replace")
        for line in text.splitlines():
            if line.startswith("#INFO") or line.startswith("#Name") or "Error" in line or line.startswith("KIC") or line.startswith("TIC") or "RAJ2000" in line:
                print(" ", line[:160], flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print(name, "FAIL", type(exc).__name__, exc, flush=True)


def main() -> None:
    urls = {
        "v133.tsv": "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=V/133&-out.max=1",
        "v133_kic.tsv": "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=V/133/kic&KIC=9777987&-out.max=2",
        "iv34.tsv": "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=IV/34/kic10&KIC=9777987&-out.max=2",
        "iv38.tsv": "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=IV/38/tic&TIC=165550395&-out.max=2",
        "iv39.tsv": "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=IV/39/tic82&TIC=165550395&-out.max=2",
        "ogle4.tsv": "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/AcA/66/405/ecl&Name=OGLE-BLG-ECL-028238&-out.max=2",
        "ogle4b.tsv": "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/AcA/66/405&-out.max=1",
        "kepler_gaia.tsv": "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=IV/34&-out.max=1",
    }
    for name, url in urls.items():
        get(url, name)


if __name__ == "__main__":
    main()
