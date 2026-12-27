"""Short summaries of a4 follow-up cache. Never print whole tables."""
from __future__ import annotations

import json
import re
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "second_disc_laps"
TICS = ["458740670", "271186951", "414475823", "466187603", "29046597"]
NEEDLES = TICS + [
    "5351127310598407680",
    "5329659041142860032",
    "5880732619728164736",
    "5240486208614271488",
    "5328736825763543680",
    "V0339",
    "284435532",
    "427087807010098048",
]


def gaia(name: str) -> None:
    path = CACHE / "gaia" / name
    print("GAIA", name, path.stat().st_size if path.exists() else "missing")
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.lstrip().startswith("{"):
        print(" ", text.splitlines()[0][:120])
        return
    rec = json.loads(text)
    cols = [c["name"] for c in rec.get("metadata", [])]
    data = rec.get("data", [])
    print("  rows", len(data))
    for row in data:
        print(" ", dict(zip(cols, row)))


def tsv_data(path: Path):
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout")) or "Error=Table" in text[:400]:
        return "FAIL", [], []
    lines = [ln for ln in text.splitlines() if ln and not ln.startswith("#")]
    header = None
    rows = []
    for ln in lines:
        if ln.startswith("---") or set(ln) <= {"-", "\t", " "}:
            continue
        cols = [c.strip() for c in ln.split("\t")]
        if header is None:
            header = cols
            continue
        if cols and cols[0] in header:
            continue
        if cols and cols[0] in {"deg", "d", "mag"}:
            continue
        rows.append(cols)
    return "ok", header or [], rows


def show_tsv(name: str, keys: tuple[str, ...] | None = None) -> None:
    path = CACHE / "vizier" / name
    print("TSV", name, path.stat().st_size if path.exists() else "missing")
    if not path.exists():
        return
    kind, header, rows = tsv_data(path)
    print(" ", kind, "nrows", len(rows), "ncols", len(header))
    if kind != "ok":
        print(" ", path.read_text(encoding="utf-8", errors="replace").split("Error=")[-1][:80] if "Error=" in path.read_text(encoding="utf-8", errors="replace") else "")
        return
    for row in rows[:6]:
        rec = dict(zip(header, row))
        if keys:
            print(" ", {k: rec.get(k) for k in keys if k in rec})
        else:
            print(" ", {k: rec.get(k) for k in header[:8]})


def grep_file(path: Path, needles: list[str]) -> None:
    print("GREP", path.name, path.stat().st_size if path.exists() else "missing")
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout")):
        print("  FAIL", text.splitlines()[0][:80])
        return
    hits = {n: text.count(n) for n in needles if n in text}
    print("  hits", hits or "none")


def ads(name: str) -> None:
    path = CACHE / "ads" / f"{name}.json"
    print("ADS", name)
    if not path.exists():
        print("  missing")
        return
    rec = json.loads(path.read_text(encoding="utf-8"))
    if rec.get("error"):
        print("  error", rec["error"][:120])
        return
    print("  numFound", rec.get("numFound"))
    for d in rec.get("docs", [])[:8]:
        print(" ", d.get("year"), d.get("bibcode"), (d.get("title") or "")[:90])


def html_flags(folder: str, name: str) -> None:
    path = CACHE / folder / name
    print("HTML", folder, name, path.stat().st_size if path.exists() else "missing")
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.startswith(("HTTPError", "URLError", "Timeout")):
        print("  FAIL", text.splitlines()[0][:90])
        return
    low = text.lower()
    flags = [n for n in ("uxor", "period", "disc", "disk", "h-alpha", "halpha", "emission", "variable", "eclipse") if n in low]
    print("  flags", flags, "len", len(text))


def main() -> None:
    for name in (
        "disc_dr4_nls2.json",
        "disc_dr3_class3.json",
        "disc_dr4_eb2.json",
        "quad_dr3_nss.json",
        "quad_dr4_nss.json",
        "quad_dr3_src.json",
        "quad_dr3_acc.json",
        "quad_dr4_acc.json",
        "quad_dr3_eb.json",
        "quad_dr4_eb.json",
    ):
        gaia(name)

    show_tsv("disc_vclass.tsv")
    show_tsv("disc_lamost_v164.tsv")
    show_tsv("disc_lamost_dr8.tsv")
    show_tsv("disc_lamost_dr9.tsv")
    show_tsv("disc_ztf_ofek.tsv")
    show_tsv("disc_ztf_graham.tsv")
    show_tsv("kostov2022_full.tsv")
    show_tsv("kostov2024_targets_full.tsv")
    show_tsv("kostov2024_bincomp_full.tsv")
    show_tsv("kostov2026_t2_full.tsv")
    show_tsv("kostov2026_t1_full.tsv")

    for tic in TICS:
        show_tsv(f"vsx_{tic}.tsv", ("Name", "Type", "Period"))
        show_tsv(f"asassn_{tic}.tsv", ("ASASSN-V", "Per", "Type", "TIC"))
        show_tsv(f"gcvs_{tic}.tsv", ("GCVS", "VarType", "Period"))
        show_tsv(f"k22tic_{tic}.tsv")
        show_tsv(f"k24tic_{tic}.tsv")
        show_tsv(f"k26tic_{tic}.tsv")
        grep_file(CACHE / "vizier" / f"i357_{tic}.tsv", [tic])
        ads(f"gaia_{tic}")
        ads(f"tm_{tic}")
        grep_file(CACHE / "arxiv" / f"gaia_{tic}.xml", [tic])

    for name in (
        "kostov2022_full.tsv",
        "kostov2024_targets_full.tsv",
        "kostov2024_bincomp_full.tsv",
        "kostov2026_t2_full.tsv",
        "kostov2026_t1_full.tsv",
    ):
        grep_file(CACHE / "vizier" / name, TICS)

    for name in (
        "kostov2022.html",
        "kostov2022_ar5iv.html",
        "kostov2024.html",
        "kostov2024b.html",
        "kostov2026.html",
        "zasche2022.html",
        "zasche2025.html",
        "powell2025.html",
        "pribulla2023.html",
        "vsx_vizier_v0339.html",
        "ibvs4906.pdf",
    ):
        grep_file(CACHE / "pages" / name, NEEDLES)

    html_flags("vsx", "v0339.html")
    html_flags("pages", "vsx_vizier_v0339.html")
    html_flags("simbad", "v0339_cds.html")
    html_flags("simbad", "v0339_harvard.html")

    for name in (
        "name_v0339b",
        "name_v339cas",
        "ztf_disc",
        "ticdisc_bare",
        "gaia_disc_bare",
        "cite_ibvs4906",
        "zasche_vaessen_adam",
        "uxor_cas",
    ):
        ads(name)

    # Kostov 2022 comments near each TIC
    html = (CACHE / "pages" / "kostov2022_ar5iv.html").read_text(encoding="utf-8", errors="replace")
    for tic in TICS:
        i = html.find(f">{tic}<")
        print("K22CTX", tic, "idx", i)
        if i >= 0:
            snippet = re.sub("<[^>]+>", " ", html[i : i + 1800])
            snippet = re.sub(r"\s+", " ", snippet)
            print(" ", snippet[:400])


if __name__ == "__main__":
    main()
