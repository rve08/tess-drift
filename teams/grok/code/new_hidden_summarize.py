"""Short summaries of new_hidden cache. Never print whole tables."""
from __future__ import annotations

import json
import re
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "new_hidden"
STARS = json.loads((CACHE / "stars.json").read_text(encoding="utf-8"))


def head(path: Path, n: int = 80) -> str:
    if not path.exists():
        return "missing"
    text = path.read_text(encoding="utf-8", errors="replace")
    return text[:n].replace("\n", " | ")


def tsv_rows(path: Path) -> list[str]:
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout", "InvalidURL", "OSError")):
        return [text.splitlines()[0][:80]]
    rows = []
    started = False
    for ln in text.splitlines():
        if ln.startswith("#") or not ln.strip():
            continue
        if not started:
            if "\t" in ln and not ln.startswith("-"):
                started = True
            continue
        if ln.startswith("-") or set(ln.replace("\t", "")) <= {"-"}:
            continue
        if ln.lower().startswith(("deg", "h:m:s", "d:m:s", "---")):
            continue
        rows.append(ln)
    return rows


def tap_rows(name: str) -> list:
    path = CACHE / "gaia" / f"{name}.json"
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.startswith("{") and not text.startswith("["):
        return [{"error": text[:80]}]
    try:
        payload = json.loads(text)
    except json.JSONDecodeError:
        return [{"error": "bad json"}]
    data = payload.get("data") or []
    meta = payload.get("metadata") or []
    names = [m.get("name") for m in meta]
    out = []
    for row in data:
        out.append({names[i]: row[i] for i in range(min(len(names), len(row)))})
    return out


def main() -> None:
    print("stars", len(STARS))
    for s in STARS:
        print("STAR", s.get("tic"), s.get("ra"), s.get("dec"), s.get("gaia_dr3"), s.get("tmag"))

    print("--- TAP ---")
    for path in sorted((CACHE / "gaia").glob("*.json")):
        rows = tap_rows(path.stem)
        print(path.stem, "n", len(rows), rows[:6])

    print("--- VIZIER ---")
    for path in sorted((CACHE / "vizier").glob("*.tsv")):
        rows = tsv_rows(path)
        fail = rows[0] if rows and rows[0].startswith(("HTTP", "URL", "Timeout", "Invalid", "OSError")) else ""
        if fail:
            print(path.name, "FAIL", fail)
        else:
            print(path.name, "rows", len(rows), (rows[0][:160] if rows else "empty"))

    print("--- ADS ---")
    for path in sorted((CACHE / "ads").glob("*.json")):
        try:
            rec = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            print(path.name, "bad json")
            continue
        docs = rec.get("docs") or []
        titles = "; ".join(
            f"{d.get('year')} {(d.get('title') or '')[:70]}" for d in docs[:4]
        )
        print(path.name, "n", rec.get("numFound"), rec.get("error"), titles)

    print("--- ARXIV ---")
    for path in sorted((CACHE / "arxiv").glob("*.xml")):
        text = path.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"<opensearch:totalResults>(\d+)</opensearch:totalResults>", text)
        titles = re.findall(r"<title>([^<]+)</title>", text)
        titles = [t for t in titles if not t.startswith("arXiv Query")]
        print(path.name, "n", m.group(1) if m else "?", "; ".join(t[:70] for t in titles[:3]))

    print("--- SIMBAD/PAGES ---")
    for folder in ("simbad", "pages", "vsx", "exofop"):
        d = CACHE / folder
        if not d.exists():
            continue
        for path in sorted(d.iterdir()):
            print(folder, path.name, path.stat().st_size, head(path, 70))


if __name__ == "__main__":
    main()
