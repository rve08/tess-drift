"""VSX, ExoFOP, SIMBAD and Gaia lookups for job 5-clocks-novelty."""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "clocks"
for sub in ("vsx", "exofop", "simbad", "gaia"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

UA = {"User-Agent": "tess-drift-grok"}


def get(url: str, timeout: int = 40) -> tuple[int | None, str]:
    last = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                body = resp.read().decode("utf-8", errors="replace")
                code = resp.status
            time.sleep(0.4)
            return code, body
        except Exception as exc:  # noqa: BLE001
            last = type(exc).__name__ + ": " + str(exc)
            time.sleep(2 + attempt * 2)
    return None, last or "fail"


def save(path: Path, body: str) -> None:
    path.write_text(body, encoding="utf-8")


def main() -> None:
    summary = []

    vsx_queries = {
        "bd70": "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx&Name=BD%2B70%201123&-out.max=20",
        "hd136709": "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx&Name=HD%20136709&-out.max=20",
        "tic255921197": "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx&Name=TIC%20255921197&-out.max=20",
        "tic202490797": "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx&Name=TIC%20202490797&-out.max=20",
        "tic377278259": "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx&Name=TIC%20377278259&-out.max=20",
        "tic55746262": "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx&Name=TIC%2055746262&-out.max=20",
        "gaia476": "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx&Name=Gaia%20DR3%204761540214820969216&-out.max=20",
    }
    for name, url in vsx_queries.items():
        code, body = get(url)
        save(CACHE / "vsx" / f"{name}.tsv", body)
        summary.append({"kind": "vsx", "name": name, "code": code, "bytes": len(body)})
        print("vsx", name, code, len(body))

    for tic in ("255921197", "202490797", "377278259", "55746262"):
        url = f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json"
        code, body = get(url)
        save(CACHE / "exofop" / f"{tic}.json", body)
        summary.append({"kind": "exofop", "name": tic, "code": code, "bytes": len(body)})
        print("exofop", tic, code, len(body))

    simbad_ids = [
        "BD+70 1123",
        "HD 136709",
        "TIC 255921197",
        "TIC 202490797",
        "TIC 377278259",
        "TIC 55746262",
        "Gaia DR3 4761540214820969216",
    ]
    for ident in simbad_ids:
        url = "https://simbad.cds.unistra.fr/simbad/sim-id?Ident=" + urllib.parse.quote(ident) + "&output.format=ASCII"
        code, body = get(url, timeout=30)
        safe = "".join(ch if ch.isalnum() else "_" for ch in ident)
        save(CACHE / "simbad" / f"{safe}.txt", body)
        summary.append({"kind": "simbad", "name": ident, "code": code, "bytes": len(body)})
        print("simbad", ident, code, len(body))

    (CACHE / "catalog_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
