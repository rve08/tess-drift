"""Short summaries of a4 cache files. Never print whole tables."""
from __future__ import annotations

import json
import re
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "second_disc_laps"
TICS = ["458740670", "271186951", "414475823", "466187603", "29046597"]
GID = "427087807010098048"


def head_kind(path: Path) -> str:
    if not path.exists():
        return "missing"
    raw = path.read_bytes()
    text = raw.decode("utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout", "timed out", "InvalidURL")):
        return "FAIL " + text.splitlines()[0][:80]
    if "404" in text[:200] and len(raw) < 400:
        return "short " + text[:80].replace("\n", " ")
    return f"ok {len(raw)}B"


def tsv_rows(path: Path) -> tuple[str, list[str], list[list[str]]]:
    if not path.exists():
        return "missing", [], []
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout", "timed out")):
        return "FAIL", [], []
    lines = [ln for ln in text.splitlines() if ln and not ln.startswith("#")]
    if not lines:
        return "empty", [], []
    header = None
    data = []
    for ln in lines:
        if ln.startswith("---"):
            continue
        cols = ln.split("\t")
        if header is None:
            header = cols
            continue
        if set(ln) <= {"-", "\t", " "}:
            continue
        data.append(cols)
    return "ok", header or [], data


def summarize_tsv(name: str) -> None:
    path = CACHE / "vizier" / name
    kind, header, data = tsv_rows(path)
    print(f"TSV {name}: {kind} rows={len(data)} cols={len(header)}")
    if header:
        print("  cols:", ",".join(header[:12]))
    for row in data[:4]:
        bits = []
        for h, v in zip(header, row):
            if v.strip() and h.lower() in {
                "name", "oid", "type", "period", "per", "source", "id", "tic",
                "gaia", "gaianame", "class", "freq", "nss", "plx", "gmag",
                "raj2000", "dej2000", "recno", "_r", "r", "h-alpha", "ha",
                "ewha", "ew_ha", "r_ha", "iphas", "vphas",
            } or any(k in h.lower() for k in ("name", "type", "period", "per", "class", "freq", "ha", "tic", "source")):
                bits.append(f"{h}={v.strip()}")
        if not bits:
            bits = [f"{h}={v.strip()}" for h, v in zip(header[:8], row[:8]) if v.strip()]
        print("  ", "; ".join(bits[:10]))


def summarize_json_gaia(name: str) -> None:
    path = CACHE / "gaia" / name
    print(f"GAIA {name}: {head_kind(path)}")
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.lstrip().startswith("{"):
        print("  ", text.splitlines()[0][:100])
        return
    rec = json.loads(text)
    cols = [c["name"] for c in rec.get("metadata", [])]
    data = rec.get("data", [])
    print("  rows", len(data), "cols", ",".join(cols))
    for row in data[:3]:
        print("  ", dict(zip(cols, row)))


def summarize_ads(name: str) -> None:
    path = CACHE / "ads" / f"{name}.json"
    print(f"ADS {name}: {head_kind(path)}")
    if not path.exists():
        return
    rec = json.loads(path.read_text(encoding="utf-8"))
    if rec.get("error"):
        print("  error", rec["error"][:120])
        return
    print("  numFound", rec.get("numFound"), "q", rec.get("q"))
    for d in rec.get("docs", [])[:8]:
        title = (d.get("title") or "")[:90]
        print("  ", d.get("year"), d.get("bibcode"), title)


def summarize_exofop(tic: str) -> None:
    path = CACHE / "exofop" / f"tic{tic}.json"
    print(f"EXOFOP {tic}: {head_kind(path)}")
    if not path.exists():
        return
    try:
        rec = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        print("  not json")
        return
    basic = rec.get("basic_info") or rec.get("coordinates") or {}
    ids = rec.get("identifiers") or {}
    print("  keys", ",".join(list(rec)[:12]))
    for key in ("tic_id", "twomass_id", "gaia_id", "star_name", "ra", "dec", "tess_mag"):
        if key in rec:
            print(f"  {key}={rec[key]}")
        elif isinstance(basic, dict) and key in basic:
            print(f"  {key}={basic[key]}")
    if isinstance(ids, dict):
        for k, v in list(ids.items())[:8]:
            print(f"  id {k}={v}")
    # common ExoFOP shape
    if "basic_info" in rec and isinstance(rec["basic_info"], dict):
        bi = rec["basic_info"]
        print("  basic", {k: bi.get(k) for k in ("tic_id", "ra", "dec", "star_name", "tess_mag") if k in bi})


def summarize_arxiv(name: str) -> None:
    path = CACHE / "arxiv" / f"{name}.xml"
    print(f"ARXIV {name}: {head_kind(path)}")
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    n = text.count("<entry>")
    titles = re.findall(r"<title>(.*?)</title>", text, flags=re.S)
    print("  entries", n, "titles", [t.strip().replace("\n", " ")[:70] for t in titles[1:4]])


def summarize_html(folder: str, name: str) -> None:
    path = CACHE / folder / name
    print(f"HTML {folder}/{name}: {head_kind(path)}")
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    low = text.lower()
    flags = []
    for needle in (
        "no variables found",
        "identifier not found",
        "no objects found",
        "asassn-v",
        "variable",
        "period",
        "error",
        "not found",
        "timeout",
    ):
        if needle in low:
            flags.append(needle)
    print("  flags", flags[:8], "len", len(text))
    # short ASAS-SN names
    names = re.findall(r"ASASSN-V J[0-9.+-]+", text)
    if names:
        print("  asassn", sorted(set(names))[:6])


def main() -> None:
    for name in (
        "disc_dr3_src.json",
        "disc_dr4_src.json",
        "disc_dr3_nss.json",
        "disc_dr4_nss.json",
        "disc_dr3_eb.json",
        "disc_dr4_eb.json",
        "disc_dr3_class.json",
        "disc_dr4_acc.json",
        "disc_dr4_nls.json",
    ):
        summarize_json_gaia(name)
    for name in (
        "disc_vsx.tsv",
        "disc_asassn.tsv",
        "disc_asassn60.tsv",
        "disc_gcvs.tsv",
        "disc_atlas.tsv",
        "disc_gaia_dr3.tsv",
        "disc_veb.tsv",
        "disc_iphas.tsv",
        "disc_vphas.tsv",
        "disc_lamost_dr5.tsv",
        "disc_lamost_dr7.tsv",
        "disc_ztf_chen.tsv",
        "disc_ztf_chen_parent.tsv",
        "disc_tic.tsv",
        "disc_i357.tsv",
    ):
        summarize_tsv(name)
    summarize_html("pages", "disc_asassn_cone.html")
    summarize_html("simbad", "disc_gaia.txt")
    summarize_html("simbad", "disc_harvard.html")
    summarize_html("simbad", "disc_strasbg.html")
    for name in (
        "disc_gaia",
        "disc_gaia_dr4name",
        "halpha_surveys",
        "disc_papers",
        "quad_authors",
        "quad_outer",
    ):
        summarize_ads(name)
    summarize_arxiv("disc_gaia")
    summarize_arxiv("disc_240_cas")
    for tic in TICS:
        summarize_exofop(tic)
        summarize_ads(f"tic_{tic}")
        summarize_tsv(f"tic_{tic}.tsv")
        summarize_arxiv(f"tic_{tic}")


if __name__ == "__main__":
    main()
