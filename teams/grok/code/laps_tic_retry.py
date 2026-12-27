"""Retry Harvard VizieR TIC lookups that returned VOTable, and parse 2MASS names."""
from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "laps" / "tic"
BASE = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
NS = {"v": "http://www.ivoa.net/xml/VOTable/v1.2"}


def fetch(url: str) -> tuple[int | None, str]:
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "tess-drift-grok", "Accept": "text/plain"},
            )
            with urllib.request.urlopen(req, timeout=40) as resp:
                body = resp.read().decode("utf-8", errors="replace")
                code = resp.status
            time.sleep(0.5)
            return code, body
        except Exception as exc:  # noqa: BLE001
            last = type(exc).__name__ + ": " + str(exc)
            time.sleep(2 + attempt * 2)
    return None, last or "fail"


def parse_votable(text: str) -> list[str]:
    rows = []
    try:
        root = ET.fromstring(text)
    except ET.ParseError:
        return rows
    for tr in root.findall(".//v:TR", NS) or root.findall(".//{http://www.ivoa.net/xml/VOTable/v1.2}TR"):
        cells = [((td.text or "").strip()) for td in list(tr)]
        if cells:
            rows.append("\t".join(cells))
    if not rows:
        for tr in root.iter():
            if tr.tag.endswith("TR"):
                cells = [((td.text or "").strip()) for td in list(tr)]
                if cells:
                    rows.append("\t".join(cells))
    return rows


def main() -> None:
    names = {}
    for path in sorted(CACHE.glob("*.tsv")):
        tic = path.stem
        text = path.read_text(encoding="utf-8", errors="replace")
        if "VOTable" in text or text.startswith("Content-Type"):
            params = urllib.parse.urlencode(
                {
                    "-source": "IV/39/tic82",
                    "TIC": tic,
                    "-out": "TIC,GAIA,TWOMASS,RAJ2000,DEJ2000,Tmag,plx,Dist,Bmag,Vmag",
                    "-out.max": "5",
                    "-out.form": "tsv",
                }
            )
            code, body = fetch(f"{BASE}?{params}")
            path.write_text(body, encoding="utf-8")
            text = body
            print("retry", tic, code, body.splitlines()[0][:60] if body else "")
        twomass = None
        gaia = None
        for line in text.splitlines():
            if tic in line and not line.startswith("TIC") and "---" not in line:
                parts = re.split(r"\s+", line.strip())
                if len(parts) >= 3:
                    gaia = parts[1]
                    twomass = parts[2]
        if twomass is None and "<VOTABLE" in text:
            rows = parse_votable(text)
            print("votable rows", tic, rows[:2])
        names[tic] = {"twomass": twomass, "gaia": gaia, "preview": text[:180]}
        print(tic, twomass, gaia)
    (CACHE / "names.json").write_text(json.dumps(names, indent=2), encoding="utf-8")
    print("wrote", CACHE / "names.json")


if __name__ == "__main__":
    main()
