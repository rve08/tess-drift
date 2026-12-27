"""Print Zenodo 25590811 star rows and retry Gaia DR4 NSS via VizieR."""
from __future__ import annotations

import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "novelty_four"
UA = {"User-Agent": "tess-drift-grok/1.0"}


def fetch(url: str, dest: Path) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=90) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:160])


def main() -> None:
    rows = json.loads((CACHE / "zenodo" / "star_list.json").read_text(encoding="utf-8"))
    print("N", len(rows))
    five = {"125787704", "412074304", "59453672", "370440624", "414026507"}
    gaia = {
        "5612234697703939200",
        "6060833930032002176",
        "3363552132614602880",
        "5243829651635260544",
        "2007566227834657280",
    }
    hits = [r for r in rows if r.get("tic") in five or r.get("gaia_dr4_id") in gaia]
    print("HITS", hits)
    out = CACHE / "zenodo" / "star_list_compact.tsv"
    lines = ["table\tnumber\tgaia_dr4_id\ttic\tname\tperiod_d\tchange"]
    for r in rows:
        lines.append(
            "\t".join(
                [
                    r.get("table", ""),
                    r.get("number", ""),
                    r.get("gaia_dr4_id", ""),
                    r.get("tic", ""),
                    r.get("name", ""),
                    r.get("period_d", ""),
                    r.get("change", ""),
                ]
            )
        )
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("WROTE", out)

    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=I/355/gaiadr3&Source=452517621170612352&-out=Source,NSS,Plx,Gmag,RV&-out.max=3",
        CACHE / "vizier" / "gaia_dr3_249.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=I/355/gaiadr3&Source=1855731952724491520&-out=Source,NSS,Plx,Gmag,RV&-out.max=3",
        CACHE / "vizier" / "gaia_dr3_291.tsv",
    )
    fetch(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/355/gaiadr3&Source=1855731952724491520&-out=Source,NSS&-out.max=3",
        CACHE / "vizier" / "gaia_dr3_291_cfa.tsv",
    )


if __name__ == "__main__":
    main()
