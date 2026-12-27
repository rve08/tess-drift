"""Short Gaia TAP and remaining cone summaries."""
from __future__ import annotations

import json
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "new_hidden"


def tap_rows(name: str) -> list[dict]:
    path = CACHE / "gaia" / f"{name}.json"
    if not path.exists():
        return [{"_missing": True}]
    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.startswith("{") and not text.startswith("["):
        return [{"_error": text[:90]}]
    payload = json.loads(text)
    meta = [m.get("name") for m in payload.get("metadata") or []]
    out = []
    for row in payload.get("data") or []:
        out.append({meta[i]: row[i] for i in range(min(len(meta), len(row)))})
    return out


def parse_tsv(path: Path) -> tuple[list[str], list[list[str]]]:
    if not path.exists():
        return [], []
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout")):
        return ["FAIL"], [[text[:80]]]
    header = None
    rows: list[list[str]] = []
    after_dash = False
    for ln in text.splitlines():
        if ln.startswith("#") or not ln.strip():
            continue
        parts = ln.split("\t")
        if header is None:
            header = parts
            continue
        if not after_dash:
            if parts and set("".join(parts)) <= {"-"}:
                after_dash = True
            continue
        if parts and set("".join(parts)) <= {"-"}:
            continue
        rows.append(parts)
    return header or [], rows


def col(header: list[str], row: list[str], name: str) -> str:
    if name not in header:
        return ""
    i = header.index(name)
    return row[i].strip() if i < len(row) else ""


def main() -> None:
    for path in sorted((CACHE / "gaia").glob("*.json")):
        rows = tap_rows(path.stem)
        print("TAP", path.stem, "n", len(rows))
        for r in rows:
            keep = {
                k: r.get(k)
                for k in (
                    "source_id",
                    "nss_solution_type",
                    "solution_type",
                    "period",
                    "frequency",
                    "best_class_name",
                    "non_single_star",
                    "phot_variable_flag",
                    "phot_g_mean_mag",
                    "_error",
                    "_missing",
                )
                if k in r
            }
            print(" ", keep)

    stars = json.loads((CACHE / "stars.json").read_text(encoding="utf-8"))
    for s in stars:
        tic = s["tic"]
        print("STAR", tic, s.get("gaia_dr3"), (s.get("names") or "")[:120])
        for prefix in ("vsx", "asassn", "gcvs", "atlas", "gaia_veb", "i357", "gaia_dr3", "czav", "ticout"):
            path = CACHE / "vizier" / f"{prefix}_{tic}.tsv"
            header, rows = parse_tsv(path)
            if header == ["FAIL"]:
                print(" ", prefix, rows[0][0])
                continue
            print(" ", prefix, "nrows", len(rows))
            for row in rows[:2]:
                bits = []
                for name in header:
                    if name.lower() in {
                        "name",
                        "asassn-v",
                        "gcvs",
                        "atoid",
                        "type",
                        "period",
                        "per",
                        "vartype",
                        "source",
                        "gaiadr3",
                        "nss",
                        "period",
                        "freq",
                        "class",
                        "id",
                        "gaia",
                        "twomass",
                        "tyc",
                        "fp-period",
                        "fp-lngfitper",
                        "nss_solution_type",
                    } or name in {"Period", "NSS", "SolType", "Class", "VarFlag"}:
                        val = col(header, row, name)
                        if val:
                            bits.append(f"{name}={val}")
                if bits:
                    print("   ", " | ".join(bits[:12]))

    print("--- ADS ---")
    for path in sorted((CACHE / "ads").glob("*.json")):
        rec = json.loads(path.read_text(encoding="utf-8"))
        docs = rec.get("docs") or []
        titles = "; ".join(f"{d.get('year')} {(d.get('title') or '')[:65]}" for d in docs[:3])
        print(path.name, rec.get("numFound"), rec.get("error"), titles)

    print("--- ARXIV ---")
    import re

    for path in sorted((CACHE / "arxiv").glob("*.xml")):
        text = path.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"<opensearch:totalResults>(\d+)</opensearch:totalResults>", text)
        titles = [t for t in re.findall(r"<title>([^<]+)</title>", text) if not t.startswith("arXiv Query")]
        print(path.name, m.group(1) if m else "?", "; ".join(t[:70] for t in titles[:3]), "bytes", path.stat().st_size)


if __name__ == "__main__":
    main()
