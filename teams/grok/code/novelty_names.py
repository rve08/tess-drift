"""Collect identifiers and coordinates for the novelty-sweep stars.
Never invents names: only records what SIMBAD, Sesame, VizieR or Gaia return.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "novelty"
CACHE.mkdir(parents=True, exist_ok=True)

STARS = [
    {"id": "V548Cyg", "queries": ["V548 Cyg", "TIC 165310952"]},
    {"id": "358018610", "queries": ["TIC 358018610", "Gaia DR3 1149198218934709632"]},
    {"id": "350622185", "queries": ["TIC 350622185", "ASAS J055010-5648.4", "HU 1395"]},
    {"id": "298264838", "queries": ["TIC 298264838", "WISE J163047.5+545403"]},
    {"id": "177118376", "queries": ["TIC 177118376", "WISE J065712.7-661648"]},
    {"id": "55746262n", "queries": ["Gaia DR3 4761540214820969216", "TIC 55746262"]},
    {"id": "26542657", "queries": ["TIC 26542657", "KIC 12013550"]},
    {"id": "102929927", "queries": ["TIC 102929927", "BD+71 475"]},
    {"id": "280321964", "queries": ["TIC 280321964"]},
    {"id": "141685465", "queries": ["TIC 141685465"]},
    {"id": "260502102", "queries": ["TIC 260502102"]},
    {"id": "373915220", "queries": ["TIC 373915220"]},
    {"id": "32000625", "queries": ["TIC 32000625", "TYC 9155-22-1"]},
    {"id": "377278259", "queries": ["TIC 377278259", "Gaia DR3 2213047255786256000"]},
    {"id": "AKDra", "queries": ["AK Dra"]},
    {"id": "TYUMi", "queries": ["TY UMi"]},
]

UA = {"User-Agent": "tess-drift-grok-novelty/1.0 (academic literature check)"}


def fetch(url: str, dest: Path, timeout: int = 45) -> tuple[int | None, str]:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers=UA)
    last = ""
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = resp.read()
                dest.write_bytes(data)
                return resp.status, data.decode("utf-8", errors="replace")
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            dest.write_text(f"HTTP {exc.code}\n{body[:4000]}", encoding="utf-8")
            last = f"HTTP {exc.code}"
            if exc.code in (429, 500, 502, 503, 504):
                time.sleep(2 + attempt * 2)
                continue
            return exc.code, body
        except Exception as exc:  # noqa: BLE001
            last = type(exc).__name__ + ": " + str(exc)
            time.sleep(1 + attempt)
    dest.write_text(last, encoding="utf-8")
    return None, last


def sesame(name: str) -> dict:
    q = urllib.parse.quote(name)
    urls = [
        f"https://cds.unistra.fr/cgi-bin/nph-sesame/-oxp/SNV?{q}",
        f"https://cds.u-strasbg.fr/cgi-bin/nph-sesame/-oxp/SNV?{q}",
        f"http://simbad.u-strasbg.fr/simbad/sim-id?Ident={q}&output.format=ASCII",
    ]
    out = {"name": name, "tries": []}
    for i, url in enumerate(urls):
        dest = CACHE / "sesame" / f"{name.replace(' ', '_').replace('/', '_')}_{i}.txt"
        status, text = fetch(url, dest, timeout=30)
        rec = {"url": url, "status": status, "len": len(text), "head": text[:500]}
        out["tries"].append(rec)
        if status == 200 and ("jpos" in text.lower() or "%J" in text or "Identifier" in text or "Object" in text):
            out["ok_url"] = url
            out["text"] = text
            break
        time.sleep(0.3)
    return out


def simbad_tap(ident: str) -> dict:
    adql = (
        "SELECT TOP 5 b.main_id, b.ra, b.dec, b.otype, i.ids "
        "FROM ident AS i JOIN basic AS b ON i.oidref = b.oid "
        f"WHERE i.id = '{ident.replace(chr(39), '')}'"
    )
    params = urllib.parse.urlencode(
        {
            "request": "doQuery",
            "lang": "adql",
            "format": "json",
            "query": adql,
        }
    )
    urls = [
        "https://simbad.cds.unistra.fr/simbad/sim-tap/sync?" + params,
        "https://simbad.u-strasbg.fr/simbad/sim-tap/sync?" + params,
    ]
    out = {"ident": ident, "tries": []}
    for i, url in enumerate(urls):
        dest = CACHE / "simbad_tap" / f"{ident.replace(' ', '_').replace('/', '_')}_{i}.json"
        status, text = fetch(url, dest, timeout=40)
        rec = {"url": url.split("?")[0], "status": status, "head": text[:400]}
        out["tries"].append(rec)
        if status == 200 and text.strip().startswith("{"):
            out["ok"] = True
            out["json"] = json.loads(text)
            break
        time.sleep(0.3)
    return out


def main() -> None:
    report = {"simbad_probe": None, "stars": []}
    probe = simbad_tap("V* V548 Cyg")
    report["simbad_probe"] = {
        "ok": probe.get("ok"),
        "tries": probe["tries"],
        "json_head": json.dumps(probe.get("json", {}))[:800],
    }
    sesame_probe = sesame("V548 Cyg")
    report["sesame_probe"] = {
        "ok_url": sesame_probe.get("ok_url"),
        "tries": sesame_probe["tries"],
    }
    (CACHE / "names_probe.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2)[:4000])


if __name__ == "__main__":
    main()
