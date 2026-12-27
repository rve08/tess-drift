"""Download full OGLE-IV bulge EB ident and magnitude tables."""
from __future__ import annotations

import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "pos"


def get(url: str, name: str) -> None:
    dest = CACHE / name
    with urllib.request.urlopen(url, timeout=120) as resp:
        dest.write_bytes(resp.read())
    text = dest.read_text(encoding="utf-8", errors="replace")
    n = sum(1 for ln in text.splitlines() if ln.startswith("OGLE-BLG-ECL-"))
    print(name, dest.stat().st_size, "stars", n, "last", text.strip().splitlines()[-1][:80], flush=True)


def main() -> None:
    get(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/AcA/66/405/ident&-out.max=unlimited&-out=Star,RAJ2000,DEJ2000",
        "ogle_ident_all.tsv",
    )
    get(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/AcA/66/405/ecl&-out.max=unlimited&-out=Star,Imag,Vmag",
        "ogle_ecl_all.tsv",
    )


if __name__ == "__main__":
    main()
