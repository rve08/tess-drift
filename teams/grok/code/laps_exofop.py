"""ExoFOP TIC pages for 2MASS / ASAS-SN names, job 4-laps-novelty."""
from __future__ import annotations

import csv
import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "laps" / "exofop"
CACHE.mkdir(parents=True, exist_ok=True)
CSV_PATH = Path(__file__).resolve().parents[3] / "teams" / "claude" / "shared" / "quad_laps.csv"


def tics() -> list[str]:
    out = []
    seen = set()
    with CSV_PATH.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["tic"] in seen:
                continue
            seen.add(row["tic"])
            if not (row.get("published_outer_period_d") or "").strip():
                out.append(row["tic"])
    return out


def fetch(url: str) -> tuple[int | None, str]:
    last = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "tess-drift-grok"})
            with urllib.request.urlopen(req, timeout=40) as resp:
                body = resp.read().decode("utf-8", errors="replace")
                code = resp.status
            time.sleep(0.35)
            return code, body
        except Exception as exc:  # noqa: BLE001
            last = type(exc).__name__ + ": " + str(exc)
            time.sleep(1 + attempt)
    return None, last or "fail"


def main() -> None:
    summary = {}
    for tic in tics():
        url = f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json"
        code, body = fetch(url)
        dest = CACHE / f"{tic}.json"
        dest.write_text(body, encoding="utf-8")
        twomass = None
        aliases = []
        try:
            payload = json.loads(body)
            basic = payload.get("basic_info") or payload.get("coordinates") or {}
            twomass = (
                payload.get("twomass_id")
                or basic.get("twomass_id")
                or payload.get("tid")
            )
            aliases = payload.get("aliases") or payload.get("stellar_aliases") or []
            # keep a compact dump of keys
            summary[tic] = {
                "code": code,
                "keys": sorted(payload.keys())[:40],
                "twomass": twomass,
                "aliases": aliases[:20] if isinstance(aliases, list) else aliases,
            }
        except Exception as exc:  # noqa: BLE001
            summary[tic] = {"code": code, "error": str(exc), "preview": body[:200]}
        print(tic, code, summary[tic].get("twomass"), summary[tic].get("keys"))
    (CACHE / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("wrote", CACHE / "summary.json")


if __name__ == "__main__":
    main()
