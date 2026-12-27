"""Follow-up novelty search for TIC 135917659."""
from __future__ import annotations

import json
import os
import tarfile
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "dark_disc"
UA = {"User-Agent": "tess-drift-grok/1.0"}
TIC = "135917659"
GAIA = "5404908173836312448"
RA = "150.6917"
DEC = "-52.3028"


def ads(q: str, name: str, rows: int = 20) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author,identifier,abstract,citation_count", "rows": rows, "start": 0}
    )
    req = urllib.request.Request(
        "https://api.adsabs.harvard.edu/v1/search/query?" + params,
        headers={"Authorization": f"Bearer {token}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        rec = {
            "q": q,
            "numFound": payload.get("response", {}).get("numFound"),
            "docs": [
                {
                    "bibcode": d.get("bibcode"),
                    "title": (d.get("title") or [None])[0],
                    "year": d.get("year"),
                    "author": (d.get("author") or [None])[0],
                    "identifier": d.get("identifier"),
                    "abstract": d.get("abstract"),
                    "citation_count": d.get("citation_count"),
                }
                for d in payload.get("response", {}).get("docs", [])
            ],
        }
    except Exception as exc:  # noqa: BLE001
        rec = {"q": q, "error": type(exc).__name__ + ": " + str(exc)}
    (CACHE / "ads" / f"{name}.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"))
    time.sleep(0.35)


def fetch(url: str, dest: Path, timeout: int = 90) -> None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, str(exc)[:160])


def unpack_src(src: Path, dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    raw = src.read_bytes()[:8]
    try:
        if raw.startswith(b"\x1f\x8b") or src.suffix == ".src":
            try:
                with tarfile.open(src, "r:*") as tar:
                    tar.extractall(dest)
                print("UNPACK tar", src.name, "ok")
                return
            except tarfile.TarError:
                pass
        if zipfile.is_zipfile(src):
            with zipfile.ZipFile(src) as zf:
                zf.extractall(dest)
            print("UNPACK zip", src.name, "ok")
            return
        print("UNPACK", src.name, "unknown format", raw)
    except Exception as exc:  # noqa: BLE001
        print("UNPACK", src.name, "FAIL", type(exc).__name__, str(exc)[:160])


def grep_tree(root: Path, needles: list[str], out: Path) -> None:
    hits = []
    if not root.exists():
        out.write_text("missing " + str(root), encoding="utf-8")
        print("GREP", root.name, "missing")
        return
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".pdf", ".fits", ".gz"} and path.suffix.lower() != ".gz":
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for needle in needles:
            if needle in text:
                hits.append(f"{path.relative_to(root)}\t{needle}")
    out.write_text("\n".join(hits) + ("\n" if hits else "NO_HITS\n"), encoding="utf-8")
    print("GREP", root.name, "hits", len(hits))


def main() -> None:
    fetch(
        "https://asas-sn.osu.edu/variables/1c8d1731-0f57-505d-99a4-eba7bf40e078",
        CACHE / "pages" / "asassn_detail.html",
    )
    fetch(
        f"https://exofop.ipac.caltech.edu/tess/target.php?id={TIC}&json",
        CACHE / "exofop" / f"tic{TIC}_json.json",
    )
    fetch(
        f"https://simbad.u-strasbg.fr/simbad/sim-id?Ident=TIC+{TIC}&output.format=ASCII",
        CACHE / "simbad" / "tic_u.txt",
    )
    fetch(
        f"https://simbad.cds.unistra.fr/simbad/sim-basic?Ident=Gaia+DR3+{GAIA}&submit=SIMBAD+search",
        CACHE / "simbad" / "gaia.html",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/vsx/vsx&Name=ASASSN-V%20J100246.00-521810.3&-out.max=10",
        CACHE / "vizier" / "vsx_asassn_name.tsv",
    )
    fetch(
        f"https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=B/vsx/vsx&-c={RA}%20{DEC}&-c.rs=60&-out.max=20",
        CACHE / "vizier" / "vsx_cone60.tsv",
    )
    fetch(
        f"https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/366/catv2021&-c={RA}%20{DEC}&-c.rs=60&-out.max=20",
        CACHE / "vizier" / "asassn_cone60.tsv",
    )
    fetch(
        f"https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/366/catv2021&TIC={TIC}&-out.max=5",
        CACHE / "vizier" / "asassn_tic.tsv",
    )
    fetch(
        "https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/366/catv2021&ASASSN-V=J100246.00-521810.3&-out.max=5",
        CACHE / "vizier" / "asassn_name.tsv",
    )
    fetch(
        f"https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=I/355/gaiadr3&Source={GAIA}&-out=Source,NSS,Plx,Gmag,RV,VarFlag&-out.max=3",
        CACHE / "vizier" / "gaia_dr3.tsv",
    )
    fetch(
        f"https://vizier.idia.ac.za/viz-bin/asu-tsv?-source=II/264/var&-c={RA}%20{DEC}&-c.rs=60&-out.max=20",
        CACHE / "vizier" / "asas3_var60.tsv",
    )
    fetch(
        f"https://www.astrouw.edu.pl/asas/?page=aasc&catsrc=asas3&ra={RA}&dec={DEC}&radius=1",
        CACHE / "asas" / "asas3_search.html",
    )
    fetch(
        "https://www.astrouw.edu.pl/asas/?page=catalogs",
        CACHE / "asas" / "asas3_catalogs.html",
    )
    fetch(
        "https://asas-sn.osu.edu/variables?name=ASASSN-V+J100246.00-521810.3",
        CACHE / "pages" / "asassn_name.html",
    )
    fetch(
        "https://arxiv.org/html/2612.21476",
        CACHE / "pages" / "wolk2026.html",
    )
    fetch(
        "https://ar5iv.labs.arxiv.org/html/2612.21476",
        CACHE / "pages" / "wolk2026_ar5iv.html",
    )

    ads("citations(bibcode:2026OJAp....956224J)", "cite_ojap_19594")
    ads("citations(bibcode:2025OJAp....8E.114F)", "cite_ojap_03080")
    ads("citations(bibcode:2025OJAp....8E.113F)", "cite_ojap_03080b")
    ads('full:"ASASSN-V J100246.00-521810.3" OR full:"J100246.00-521810.3"', "asassn_name")
    ads('full:"GDS_J1002463-521810" OR full:"GDS J1002463-521810"', "gds_name")
    ads('full:"2MASS J10024601-5218100"', "twomass")
    ads('full:"JoHantgen" AND year:2025-2026', "johantgen")
    ads('full:"Forés-Toribio" AND full:"occultation" AND year:2025-2026', "fores_occ")
    ads(f'full:"{TIC}" OR identifier:"TIC {TIC}"', "tic_id")
    ads('bibcode:2026OJAp....956224J', "ojap_19594")
    ads('bibcode:2025OJAp....8E.114F', "ojap_03080")

    unpack_src(CACHE / "arxiv" / "2507.19594.src", CACHE / "arxiv" / "src_19594")
    unpack_src(CACHE / "arxiv" / "2507.03080.src", CACHE / "arxiv" / "src_03080")
    needles = [
        TIC,
        GAIA,
        "100246",
        "J100246",
        "ASASSN-V J100246",
        "150.691",
        "-52.302",
        "52.3028",
        "GDS_J1002463",
        "583.5",
        "581.5",
    ]
    grep_tree(CACHE / "arxiv" / "src_19594", needles, CACHE / "arxiv" / "grep_19594.txt")
    grep_tree(CACHE / "arxiv" / "src_03080", needles, CACHE / "arxiv" / "grep_03080.txt")
    grep_tree(CACHE / "pages", needles, CACHE / "arxiv" / "grep_pages.txt")


if __name__ == "__main__":
    main()
