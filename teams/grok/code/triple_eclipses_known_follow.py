"""Retries, name searches, and triply-eclipsing papers for 59-grok-a. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "triple_eclipses_known"
for sub in ("ads", "arxiv", "gaia", "pages", "vizier", "simbad", "vsx", "extract"):
    (CACHE / sub).mkdir(parents=True, exist_ok=True)

UA = {"User-Agent": "tess-drift-grok/1.0"}
STARS = json.loads((CACHE / "stars.json").read_text(encoding="utf-8"))

PAPERS = [
    "2403.12041",
    "2510.04565",
    "2301.13810",
    "2610.31200",
    "2309.01639",
    "2204.02539",
    "2006.10449",
    "2605.20080",
    "2410.01711",
    "2111.10074",
    "2009.03378",
    "2502.09480",
    "2402.01486",
    "2205.03934",
    "2002.06902",
    "2612.32025",
    "2307.01621",
    "2202.01721",
    "2105.01231",
    "2301.13521",
    "2504.17298",
]

NAMES = {
    "421256472": ["TIC 421256472", "2MASS J14272201-8229553", "Gaia DR3 5772491919057111424"],
    "270848701": [
        "TIC 270848701",
        "2MASS J08482429-4723083",
        "Gaia DR3 5329503318496519680",
        "ASASSN-V J084824.33-472309.0",
        "GDS_J0848242-472308",
    ],
    "353151196": [
        "TIC 353151196",
        "DM Sge",
        "TYC 1603-363-1",
        "TYC 1603-00363-1",
        "2MASS J19150589+1825521",
        "Gaia DR3 4515264384911734016",
        "ASASSN-V J191505.91+182550.0",
    ],
    "322159738": ["TIC 322159738", "2MASS J05453137+5859219", "Gaia DR3 270031882460719360"],
    "170740143": [
        "TIC 170740143",
        "KIC 5039441",
        "KOI-6125",
        "KID05039441",
        "2MASS J19533836+4009244",
        "Gaia DR3 2073575717651114752",
        "ASASSN-V J195338.36+400924.3",
    ],
    "320829443": [
        "TIC 320829443",
        "NSVS 8133638",
        "2MASS J18065754+2741277",
        "Gaia DR3 4583434208889857152",
        "ASASSN-V J180657.68+274127.4",
    ],
    "57403673": [
        "TIC 57403673",
        "ASAS J112807-3454.8",
        "2MASS J11280679-3454488",
        "Gaia DR3 5399303172779467776",
        "ASASSN-V J112806.68-345448.7",
    ],
    "141875983": [
        "TIC 141875983",
        "NSVS 2729390",
        "TYC 3851-946-1",
        "TYC 3851-00946-1",
        "2MASS J13530699+5436299",
        "Gaia DR3 1561491847871239680",
        "ASASSN-V J135307.04+543630.0",
    ],
}


def bad(path: Path) -> bool:
    if not path.exists() or path.stat().st_size < 40:
        return True
    head = path.read_bytes()[:80]
    text = path.read_text(encoding="utf-8", errors="replace")[:400]
    if head.startswith((b"HTTPError", b"URLError", b"Timeout", b"InvalidURL", b"OSError")):
        return True
    if "Error=The database is not currently reachable" in text:
        return True
    if "Couldn't connect with server" in text:
        return True
    return False


def fetch(url: str, dest: Path, timeout: int = 50, force: bool = False) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not force and dest.exists() and not bad(dest):
        print("GET", dest.name, "skip", dest.stat().st_size, flush=True)
        return
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, flush=True)


def ads(q: str, name: str, rows: int = 15) -> None:
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not token:
        raise SystemExit("ADS_TOKEN is missing")
    dest = CACHE / "ads" / f"{name}.json"
    if dest.exists() and dest.stat().st_size > 40:
        rec = json.loads(dest.read_text(encoding="utf-8"))
        if not rec.get("error"):
            print("ADS", name, "skip", rec.get("numFound"), flush=True)
            return
    params = urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,year,author,identifier,abstract", "rows": rows, "start": 0}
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
                }
                for d in payload.get("response", {}).get("docs", [])
            ],
        }
    except Exception as exc:  # noqa: BLE001
        rec = {"q": q, "error": type(exc).__name__ + ": " + str(exc)}
    dest.write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print("ADS", name, rec.get("numFound"), rec.get("error"), flush=True)
    time.sleep(0.35)


def vizier(host: str, source: str, extra: str, name: str) -> None:
    url = f"https://{host}/viz-bin/asu-tsv?-source={source}&{extra}&-out.max=20"
    fetch(url, CACHE / "vizier" / f"{name}.tsv", timeout=45, force=True)
    time.sleep(0.25)


def papers() -> None:
    ads('title:"triply eclipsing" AND year:2020-2026', "title_triply", rows=40)
    ads('object:"DM Sge"', "obj_dm_sge", rows=20)
    ads('full:"DM Sge" AND (abs:eclips OR abs:binary OR abs:variable)', "full_dm_sge", rows=20)
    ads('object:"KIC 5039441" OR object:"KOI-6125" OR full:"KIC 5039441"', "obj_kic5039441", rows=15)
    ads('object:"NSVS 8133638" OR full:"NSVS 8133638"', "obj_nsvs8133638", rows=10)
    ads('object:"NSVS 2729390" OR full:"NSVS 2729390"', "obj_nsvs2729390", rows=10)
    ads('object:"ASAS J112807-3454.8" OR full:"ASAS J112807-3454.8"', "obj_asas112807", rows=10)
    ads('full:"GDS_J0848242-472308" OR object:"GDS J0848242-472308"', "obj_gds0848", rows=10)
    ads('year:2020-2026 AND (abs:"W UMa" OR abs:"contact binary" OR abs:EW) AND (abs:"triply eclipsing" OR abs:"third-body eclipse")', "wuma_te", rows=20)
    ads("identifier:\"2025RNAAS...9..152B\"", "banerjee_rnaas", rows=5)
    for arx in PAPERS:
        fetch(f"https://arxiv.org/html/{arx}", CACHE / "arxiv" / f"{arx}.html", timeout=70)
        fetch(f"https://arxiv.org/pdf/{arx}", CACHE / "arxiv" / f"{arx}.pdf", timeout=80)
        fetch(f"https://arxiv.org/abs/{arx}", CACHE / "arxiv" / f"{arx}_abs.html", timeout=40)
        time.sleep(0.4)
    fetch(
        "https://iopscience.iop.org/article/10.3847/2515-5172/ade853",
        CACHE / "pages" / "banerjee_rnaas.html",
        timeout=40,
    )
    fetch(
        "https://ui.adsabs.harvard.edu/abs/2025RNAAS...9..152B",
        CACHE / "pages" / "banerjee_ads.html",
        timeout=40,
    )


def retries() -> None:
    hosts = ["vizier.cds.unistra.fr", "vizier.cfa.harvard.edu"]
    simbad_hosts = [
        "https://simbad.u-strasbg.fr/simbad/sim-id",
        "https://simbad.cds.unistra.fr/simbad/sim-id",
        "https://simbad.harvard.edu/simbad/sim-id",
    ]
    for s in STARS:
        tic = s["tic"]
        ra = s.get("ra") or ""
        dec = s.get("dec") or ""
        gaia = s.get("gaia_dr3") or ""
        for ident in NAMES[tic]:
            q = urllib.parse.quote(ident)
            fetch(
                f"https://www.aavso.org/vsx/index.php?view=api.object&ident={q}&format=json",
                CACHE / "vsx" / f"name_{tic}_{ident.replace(' ', '_').replace('/', '_')}.json",
                timeout=30,
                force=True,
            )
            for host in simbad_hosts:
                tag = host.split("/")[2].split(".")[1]
                fetch(
                    f"{host}?Ident={q}&output.format=ASCII",
                    CACHE / "simbad" / f"{tag}_{tic}_{ident.replace(' ', '_')}.txt",
                    timeout=25,
                    force=True,
                )
                dest = CACHE / "simbad" / f"{tag}_{tic}_{ident.replace(' ', '_')}.txt"
                if dest.exists() and not bad(dest) and dest.stat().st_size > 200:
                    break
            ads(f'full:"{ident}"', f"name_{tic}_{ident.replace(' ', '_').replace('/', '_')}", rows=10)
        if ra and dec:
            cone = f"-c={ra}%20{dec}&-c.rs=20"
            for host in hosts:
                tag = "cds" if "unistra" in host else "cfa"
                vizier(host, "B/vsx/vsx", cone, f"{tag}_vsx_{tic}")
                if not bad(CACHE / "vizier" / f"{tag}_vsx_{tic}.tsv"):
                    break
            for host in hosts:
                tag = "cds" if "unistra" in host else "cfa"
                vizier(host, "II/366/catalog", cone, f"{tag}_asassn_{tic}")
                if not bad(CACHE / "vizier" / f"{tag}_asassn_{tic}.tsv"):
                    break
            for host in hosts:
                tag = "cds" if "unistra" in host else "cfa"
                vizier(host, "B/gcvs/gcvs_cat", cone, f"{tag}_gcvs_{tic}")
                if not bad(CACHE / "vizier" / f"{tag}_gcvs_{tic}.tsv"):
                    break
            for host in hosts:
                tag = "cds" if "unistra" in host else "cfa"
                vizier(host, "B/wds/wds", cone, f"{tag}_wds_{tic}")
                if not bad(CACHE / "vizier" / f"{tag}_wds_{tic}.tsv"):
                    break
            for host in hosts:
                tag = "cds" if "unistra" in host else "cfa"
                vizier(host, "J/ApJS/249/18/table2", cone, f"{tag}_ztf_{tic}")
                if not bad(CACHE / "vizier" / f"{tag}_ztf_{tic}.tsv"):
                    break
            for host in hosts:
                tag = "cds" if "unistra" in host else "cfa"
                vizier(host, "II/246/out", cone, f"{tag}_twomass_{tic}")
                if not bad(CACHE / "vizier" / f"{tag}_twomass_{tic}.tsv"):
                    break
            for host in hosts:
                tag = "cds" if "unistra" in host else "cfa"
                vizier(host, "J/A+A/670/A75", cone, f"{tag}_czav_{tic}")
                if not bad(CACHE / "vizier" / f"{tag}_czav_{tic}.tsv"):
                    break
        for host in hosts:
            tag = "cds" if "unistra" in host else "cfa"
            vizier(host, "J/ApJS/258/16", f"TIC={tic}", f"{tag}_prsa_{tic}")
            if not bad(CACHE / "vizier" / f"{tag}_prsa_{tic}.tsv"):
                break
        if gaia:
            for host in hosts:
                tag = "cds" if "unistra" in host else "cfa"
                vizier(host, "I/355/gaiadr3", f"Source={gaia}", f"{tag}_gaia_dr3_{tic}")
                if not bad(CACHE / "vizier" / f"{tag}_gaia_dr3_{tic}.tsv"):
                    break
            for host in hosts:
                tag = "cds" if "unistra" in host else "cfa"
                vizier(host, "I/357", f"Source={gaia}", f"{tag}_i357_{tic}")
                if not bad(CACHE / "vizier" / f"{tag}_i357_{tic}.tsv"):
                    break
        fetch(
            "https://zenodo.org/api/records?" + urllib.parse.urlencode({"q": tic, "size": 10}),
            CACHE / "pages" / f"zenodo_{tic}.json",
            timeout=40,
            force=True,
        )


def asas_pages() -> None:
    pages = {
        "353151196": "https://asas-sn.osu.edu/variables/ea57e5a3-1c40-59b0-98a1-48c877ea2767",
        "270848701": "https://asas-sn.osu.edu/variables/0d7594b4-4e27-5997-93f0-a7badcb492c2",
        "170740143": "https://asas-sn.osu.edu/variables/07a910c9-8c9f-5138-b6b6-a25f032eef8a",
        "320829443": "https://asas-sn.osu.edu/variables/dc4521f1-cd8f-5f59-90e5-bc5f24c0ea49",
        "57403673": "https://asas-sn.osu.edu/variables/7d79ffa7-cf75-5ca2-91ac-4517ba1bbcb7",
        "141875983": "https://asas-sn.osu.edu/variables/1d500b76-2d28-5758-a7dc-2e74a92877ac",
    }
    for tic, url in pages.items():
        fetch(url, CACHE / "pages" / f"asassn_var_{tic}.html", timeout=40, force=True)


def main() -> None:
    print("start follow", flush=True)
    papers()
    asas_pages()
    retries()
    print("done follow", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
