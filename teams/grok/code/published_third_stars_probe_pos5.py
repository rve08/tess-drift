"""Test bulk catalogue downloads and ID lists."""
from __future__ import annotations

import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "pos"


def get(url: str, name: str) -> None:
    dest = CACHE / name
    try:
        with urllib.request.urlopen(url, timeout=90) as resp:
            dest.write_bytes(resp.read())
        text = dest.read_text(encoding="utf-8", errors="replace")
        data = [ln for ln in text.splitlines() if ln and not ln.startswith("#") and not ln.startswith("-") and "deg" not in ln[:8]]
        print(name, "ok", dest.stat().st_size, "datalines", len(data), flush=True)
        for ln in data[:4]:
            print(" ", ln[:160], flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print(name, "FAIL", type(exc).__name__, exc, flush=True)


def main() -> None:
    get(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/AcA/66/405/ident&-out.max=50000&-out=Star,RAJ2000,DEJ2000",
        "ogle_ident_all.tsv",
    )
    get(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/AcA/66/405/ecl&-out.max=50000&-out=Star,Imag,Vmag",
        "ogle_ecl_all.tsv",
    )
    get(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=IV/39/tic82&TIC=165550395,198581208&-out.max=5&-out=TIC,RAJ2000,DEJ2000",
        "tic_list.tsv",
    )
    get(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=V/133/kic&KIC=9777987&-out=KIC,RAJ2000,DEJ2000,kepmag",
        "kic_one.tsv",
    )


if __name__ == "__main__":
    main()
