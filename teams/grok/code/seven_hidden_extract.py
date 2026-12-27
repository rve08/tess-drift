"""Extract catalogue facts from seven-hidden cache. Short stdout."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "seven_hidden"
STARS = json.loads((CACHE / "stars.json").read_text(encoding="utf-8"))


def is_fail(text: str) -> bool:
    return text.startswith(
        ("HTTPError", "TimeoutError", "URLError", "InvalidURL", "gaierror", "OSError")
    )


def tsv_rows(path: Path) -> tuple[str, list[str]]:
    if not path.exists():
        return "MISSING", []
    text = path.read_text(encoding="utf-8", errors="replace")
    if is_fail(text):
        return "FAIL", []
    lines = [ln for ln in text.splitlines() if ln.strip() and not ln.startswith("#")]
    data = [ln for ln in lines if not ln.startswith("-") and "\t" in ln]
    # skip header-like first data line if it looks like column names
    return "OK", data


def first_data_rows(path: Path, keep: int = 4) -> str:
    status, rows = tsv_rows(path)
    if status != "OK":
        return status
    if len(rows) <= 1:
        return "EMPTY"
    body = rows[1 : 1 + keep]
    return " | ".join(r[:220] for r in body)


def gaia_rows(name: str) -> list:
    path = CACHE / "gaia" / name
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8", errors="replace")
    if is_fail(text) or not text.strip().startswith("{"):
        print("GAIA", name, "FAIL")
        return []
    payload = json.loads(text)
    return payload.get("data") or []


def ads_n(name: str) -> str:
    path = CACHE / "ads" / name
    if not path.exists():
        return "MISSING"
    rec = json.loads(path.read_text(encoding="utf-8"))
    if rec.get("error"):
        return "ERR"
    docs = rec.get("docs") or []
    titles = "; ".join(
        f"{d.get('year')} {(d.get('title') or '')[:70]}" for d in docs[:4]
    )
    return f"n={rec.get('numFound')} {titles}"


def html_names(path: Path) -> str:
    if not path.exists():
        return "MISSING"
    text = path.read_text(encoding="utf-8", errors="replace")
    if is_fail(text):
        return "FAIL"
    names = []
    for pat in [
        r"TIC\s*\d+",
        r"2MASS J\d+[+-]\d+",
        r"Gaia DR[234] \d+",
        r"TYC \d+-\d+-\d+",
        r"HD \d+",
        r"HIP \d+",
        r"UCAC4 \d+-\d+",
        r"WISEA? J[\d.]+[+-][\d.]+",
    ]:
        names.extend(re.findall(pat, text)[:3])
    return " ".join(dict.fromkeys(names))[:240] or f"OK {len(text)}B no-name-regex"


def main() -> None:
    print("== GAIA DR3 SRC ==")
    for i in range(3):
        for row in gaia_rows(f"dr3_src_{i}.json"):
            print("DR3", row)
    print("== GAIA DR3 NSS ==")
    for i in range(3):
        rows = gaia_rows(f"dr3_nss_{i}.json")
        print("DR3NSS batch", i, "n", len(rows), rows[:6])
    print("== GAIA DR3 EB ==")
    for i in range(3):
        for row in gaia_rows(f"dr3_eb_{i}.json"):
            print("DR3EB", row)
    print("== GAIA DR3 CLASS ==")
    for i in range(3):
        for row in gaia_rows(f"dr3_class_{i}.json"):
            print("DR3CL", row)
    print("== GAIA DR4 SRC ==")
    for i in range(3):
        for row in gaia_rows(f"dr4_src_{i}.json"):
            print("DR4", row)
    print("== GAIA DR4 NSS ==")
    for i in range(3):
        rows = gaia_rows(f"dr4_nss_{i}.json")
        print("DR4NSS batch", i, "n", len(rows), rows[:8])
    print("== GAIA DR4 EB ==")
    for i in range(3):
        for row in gaia_rows(f"dr4_eb_{i}.json"):
            print("DR4EB", row)
    print("== GAIA DR4 ACC ==")
    for i in range(3):
        rows = gaia_rows(f"dr4_acc_{i}.json")
        print("DR4ACC batch", i, "n", len(rows), rows[:6])

    for extra in [
        "dr3_nss_all.json",
        "dr4_nss_all.json",
        "dr3_nls.json",
        "dr4_nls.json",
        "dr4_acc_all.json",
        "dr3_acc.json",
        "dr3_nls_star.json",
    ]:
        rows = gaia_rows(extra)
        print("EXTRA", extra, "n", len(rows), rows[:12])

    print("\n== PER STAR ==")
    viz = CACHE / "vizier"
    for s in STARS:
        tic = s["tic"]
        print("\nSTAR", tic, s["gaia_dr4"])
        exo = CACHE / "exofop" / f"tic{tic}.json"
        print(" EXOFOP", html_names(exo) if exo.exists() else "MISSING")
        vsx = CACHE / "vsx" / f"tic{tic}.json"
        if vsx.exists():
            t = vsx.read_text(encoding="utf-8", errors="replace")
            print(" VSXAPI", "FAIL" if is_fail(t) else t[:180].replace("\n", " "))
        else:
            print(" VSXAPI MISSING")
        for label, names in [
            ("VSX", [f"vsx_{tic}.tsv", f"vsx2_{tic}.tsv", f"h_vsx_{tic}.tsv"]),
            ("ASASSN", [f"asassn_{tic}.tsv", f"asassn2_{tic}.tsv", f"h_asassn_{tic}.tsv"]),
            ("GCVS", [f"gcvs_{tic}.tsv", f"gcvs2_{tic}.tsv", f"h_gcvs_{tic}.tsv"]),
            ("WDS", [f"wds_{tic}.tsv", f"wds2_{tic}.tsv", f"h_wds_{tic}.tsv"]),
            ("SB9", [f"sb9_{tic}.tsv", f"sb92_{tic}.tsv", f"h_sb9_{tic}.tsv"]),
            ("TIC", [f"tic_{tic}.tsv"]),
            ("GDR3", [f"gaia_dr3_{tic}.tsv", f"gaia_dr3b_{tic}.tsv", f"h_gaia_{tic}.tsv"]),
            ("VEB", [f"gaia_veb_{tic}.tsv", f"gaia_veb2_{tic}.tsv", f"h_veb_{tic}.tsv"]),
            ("KEP", [f"kepler_etv_{tic}.tsv", f"kepler_etv2_{tic}.tsv", f"h_kepler_{tic}.tsv"]),
            ("OGLE", [f"ogle_etv_{tic}.tsv", f"ogle_etv2_{tic}.tsv", f"h_ogle_{tic}.tsv"]),
            ("TGV", [f"tess_tgv_{tic}.tsv", f"tess_tgv2_{tic}.tsv", f"h_tgv_{tic}.tsv"]),
            ("PRSA", [f"prsa_{tic}.tsv", f"prsa2_{tic}.tsv", f"h_prsa_{tic}.tsv"]),
            ("CZAV", [f"czav_{tic}.tsv", f"h_czav_{tic}.tsv"]),
            ("SB1", [f"dr3_sb1_{tic}.tsv", f"h_dr3sb1_{tic}.tsv"]),
            ("SB1B", [f"dr3_sb1b_{tic}.tsv", f"h_dr3sb1b_{tic}.tsv"]),
        ]:
            bits = []
            for name in names:
                p = viz / name
                if p.exists():
                    bits.append(name + ":" + first_data_rows(p, 2))
            print(" ", label, " || ".join(bits) if bits else "MISSING")
        cone = CACHE / "simbad" / f"cone_{tic}.tsv"
        print(" SIMBAD", first_data_rows(cone, 3) if cone.exists() else "MISSING")
        for hp in sorted((CACHE / "simbad").glob(f"*{tic}*")):
            if hp.name.startswith("cone_"):
                continue
            t = hp.read_text(encoding="utf-8", errors="replace")
            print(" SIMBADF", hp.name, "FAIL" if is_fail(t) else t[:160].replace("\n", " "))
        for pp in sorted((CACHE / "pages").glob(f"*{tic}*")):
            t = pp.read_text(encoding="utf-8", errors="replace")
            print(" PAGE", pp.name, "FAIL" if is_fail(t) else f"OK {len(t)}B")
        print(" ADS TIC", ads_n(f"tic_{tic}.json"))
        print(" ADS GAIA", ads_n(f"gaia_{tic}.json"))
        arx = CACHE / "arxiv" / f"tic_{tic}.xml"
        if arx.exists():
            t = arx.read_text(encoding="utf-8", errors="replace")
            n = t.count("<entry>")
            print(" ARXIV", n, "entries", "FAIL" if is_fail(t) else "")
        else:
            print(" ARXIV MISSING")

    print("\n== FULL TABLES ==")
    for p in sorted((CACHE / "vizier").glob("*full*")) + sorted(
        (CACHE / "vizier").glob("*202*")
    ) + sorted((CACHE / "vizier").glob("rowan*")) + sorted(
        (CACHE / "vizier").glob("hajdu*")
    ) + sorted((CACHE / "vizier").glob("borkovits*")) + sorted(
        (CACHE / "vizier").glob("czavalinga*")
    ) + sorted((CACHE / "vizier").glob("kostov*")) + sorted(
        (CACHE / "vizier").glob("shi*")
    ):
        text = p.read_text(encoding="utf-8", errors="replace")
        hits = [s["tic"] for s in STARS if s["tic"] in text]
        hits += [s["gaia_dr4"] for s in STARS if s["gaia_dr4"] in text]
        print(p.name, "FAIL" if is_fail(text) else f"{len(text)}B", "hits", hits or "none")

    print("\n== PAPER GREPS ==")
    for p in sorted((CACHE / "pages").iterdir()):
        if any(s["tic"] in p.name for s in STARS):
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        hits = [s["tic"] for s in STARS if s["tic"] in text]
        hits += [s["gaia_dr4"] for s in STARS if s["gaia_dr4"] in text]
        print(p.name, "FAIL" if is_fail(text) else f"{len(text)}B", "hits", hits or "none")

    print("\n== ADS LISTS ==")
    for name in ["dr4_triples_2026.json", "lamost_etv.json", "asassn_etv.json", "dr3_sb1_cat.json"]:
        print(name, ads_n(name))


if __name__ == "__main__":
    main()
