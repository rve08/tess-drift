"""Harvard VizieR TIC lookup for 2MASS names, job 4-laps-novelty."""
from __future__ import annotations

import csv
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "laps" / "tic"
CACHE.mkdir(parents=True, exist_ok=True)
CSV_PATH = Path(__file__).resolve().parents[3] / "teams" / "claude" / "shared" / "quad_laps.csv"
BASE = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"


def fetch(url: str) -> tuple[int | None, str]:
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "tess-drift-grok"})
            with urllib.request.urlopen(req, timeout=40) as resp:
                body = resp.read().decode("utf-8", errors="replace")
                code = resp.status
            time.sleep(0.4)
            return code, body
        except Exception as exc:  # noqa: BLE001
            last = type(exc).__name__ + ": " + str(exc)
            time.sleep(2 + attempt * 2)
    return None, last or "fail"


def stars() -> list[str]:
    tics = []
    seen = set()
    with CSV_PATH.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["tic"] in seen:
                continue
            seen.add(row["tic"])
            if not (row.get("published_outer_period_d") or "").strip():
                tics.append(row["tic"])
    return tics


def main() -> None:
    summary = []
    for tic in stars():
        params = urllib.parse.urlencode(
            {
                "-source": "IV/39/tic82",
                "TIC": tic,
                "-out": "TIC,GAIA,TWOMASS,RAJ2000,DEJ2000,Tmag,plx,Dist,Bmag,Vmag",
                "-out.max": "5",
            }
        )
        url = f"{BASE}?{params}"
        code, body = fetch(url)
        dest = CACHE / f"{tic}.tsv"
        dest.write_text(body, encoding="utf-8")
        summary.append({"tic": tic, "code": code, "preview": body[:400]})
        print(tic, code, body.splitlines()[0][:80] if body else "")
        for line in body.splitlines():
            if line.startswith(tic) or (line[:1].isdigit() and tic in line[:20]):
                print("  ", line[:200])
    (CACHE / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("wrote", CACHE / "summary.json")


if __name__ == "__main__":
    main()
