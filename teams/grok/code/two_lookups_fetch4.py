"""Download Canli Zenodo files, Transit Trials, remaining papers, Gaia DR3, ADS names."""
from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\two_lookups")
UA = "tess-drift-grok/62 (research lookup)"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
TOKEN = os.environ.get("ADS_TOKEN", "").strip()


def fetch(url: str, dest: Path, timeout: int = 90, headers: dict | None = None) -> dict:
    dest.parent.mkdir(parents=True, exist_ok=True)
    hdrs = {"User-Agent": UA}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
            return {"ok": True, "bytes": dest.stat().st_size, "url": url}
    except Exception as exc:
        dest.write_text(json.dumps({"url": url, "error": str(exc)}), encoding="utf-8")
        return {"ok": False, "error": str(exc), "url": url}


def tap(query: str, dest: Path) -> dict:
    data = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": query}).encode()
    req = urllib.request.Request(TAP, data=data, headers={"User-Agent": UA, "Content-Type": "application/x-www-form-urlencoded"})
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            dest.write_bytes(resp.read())
            return {"ok": True, "bytes": dest.stat().st_size, "url": query[:90]}
    except Exception as exc:
        dest.write_text(json.dumps({"query": query, "error": str(exc)}), encoding="utf-8")
        return {"ok": False, "error": str(exc), "url": query[:90]}


def ads(q: str, dest: Path) -> dict:
    if not TOKEN:
        dest.write_text(json.dumps({"q": q, "error": "ADS_TOKEN missing"}), encoding="utf-8")
        return {"ok": False, "error": "ADS_TOKEN missing"}
    url = "https://api.adsabs.harvard.edu/v1/search/query?" + urllib.parse.urlencode(
        {"q": q, "fl": "bibcode,title,author,year,identifier,doi,arxiv_class,publisher", "rows": 20}
    )
    return fetch(url, dest, headers={"Authorization": f"Bearer {TOKEN}"})


def main() -> None:
    log = []

    # Retry Gaia DR4 source batch 1.
    for attempt in range(4):
        rec = tap(
            "SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source "
            "WHERE source_id IN (5329503318496519680,2073575717651114752,1655316649698547456)",
            CACHE / "gaia" / "dr4_source_retry_1b.json",
        )
        log.append(rec)
        if rec.get("ok"):
            break
        time.sleep(2)

    ids = [
        "5786621090154074240",
        "4515264384911734016",
        "270031882460719360",
        "5329503318496519680",
        "2073575717651114752",
        "1655316649698547456",
        "2071793203160079488",
        "6439558201924841600",
        "3218288096622787712",
        "200346136869087616",
        "2179412645344498944",
        "5714116987015726464",
    ]
    for i in range(0, len(ids), 3):
        batch = ",".join(ids[i : i + 3])
        n = i // 3
        for attempt in range(3):
            rec = tap(
                "SELECT source_id, nss_solution_type, period, period_error "
                f"FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({batch})",
                CACHE / "gaia" / f"dr3_nss_{n}.json",
            )
            log.append(rec)
            if rec.get("ok"):
                break
            time.sleep(2)
        time.sleep(0.4)

    # Zenodo files for every opened Canli record.
    rec_dir = CACHE / "zenodo"
    file_dir = CACHE / "zenodo" / "files"
    file_dir.mkdir(parents=True, exist_ok=True)
    for rec_path in sorted(rec_dir.glob("record_*.json")):
        try:
            rec = json.loads(rec_path.read_text(encoding="utf-8"))
        except Exception as exc:
            log.append({"ok": False, "error": str(exc), "url": str(rec_path)})
            continue
        recid = rec.get("recid") or rec.get("id")
        for item in rec.get("files") or []:
            key = item.get("key")
            link = ((item.get("links") or {}).get("self")) or f"https://zenodo.org/api/records/{recid}/files/{urllib.parse.quote(key)}/content"
            dest = file_dir / f"{recid}_{key}"
            if dest.exists() and dest.stat().st_size > 20:
                log.append({"ok": True, "bytes": dest.stat().st_size, "url": link, "cached": True})
                continue
            log.append(fetch(link, dest, timeout=180))
            time.sleep(0.2)

    # Zenodo author search.
    for q, name in [
        ('creators.name:"Canli, Arhan"', "zenodo_author_canli.json"),
        ("quantavane", "zenodo_quantavane.json"),
        ('"Transit Trials"', "zenodo_transit_trials.json"),
        ("TTS-0074", "zenodo_tts0074.json"),
    ]:
        url = "https://zenodo.org/api/records?" + urllib.parse.urlencode({"q": q, "size": 50, "page": 1})
        log.append(fetch(url, CACHE / "zenodo" / name))
        time.sleep(0.3)

    # Transit Trials GitHub.
    log.append(fetch("https://github.com/derek/transit-trials", CACHE / "pages" / "github_derek_transit_trials.html"))
    time.sleep(0.3)
    log.append(
        fetch(
            "https://github.com/derek/transit-trials/archive/refs/heads/main.zip",
            CACHE / "github" / "transit-trials-main.zip",
            timeout=180,
        )
    )
    time.sleep(0.3)
    log.append(
        fetch(
            "https://api.github.com/repos/derek/transit-trials",
            CACHE / "pages" / "github_derek_transit_trials_api.json",
        )
    )

    # Remaining TE papers.
    for aid in (
        "2009.03378",
        "2111.10074",
        "2204.02539",
        "2301.13521",
        "2301.13810",
        "2309.01639",
        "2403.12041",
        "2608.13034",
        "2610.31200",
        "2504.17298",
        "2101.03433",
        "2612.04623",
        "2612.04293",
        "2612.07386",
    ):
        dest = CACHE / "arxiv" / f"{aid}.html"
        if dest.exists() and dest.stat().st_size > 1000:
            log.append({"ok": True, "bytes": dest.stat().st_size, "url": f"cached {aid}"})
            continue
        log.append(fetch(f"https://arxiv.org/html/{aid}", dest, timeout=120))
        time.sleep(0.4)

    # ADS name searches.
    ads_queries = {
        "gaia_396.json": 'full:"5786621090154074240"',
        "gaia_441.json": 'full:"1655316649698547456"',
        "gaia_170.json": 'full:"2071793203160079488"',
        "gaia_387.json": 'full:"6439558201924841600"',
        "gaia_176.json": 'full:"3218288096622787712"',
        "gaia_187.json": 'full:"200346136869087616"',
        "gaia_430.json": 'full:"2179412645344498944"',
        "gaia_431.json": 'full:"5714116987015726464"',
        "kic_1472024.json": 'full:"KIC 1472024" OR full:"KIC1472024"',
        "cd62.json": 'full:"CD-62 1257" OR full:"CD-62-1257" OR full:"CD62 1257"',
        "gsc_441.json": 'full:"GSC 04427-01152" OR full:"TYC 4427-01152-1"',
        "asas_387.json": 'full:"ASAS J185538-6228.9"',
        "wise_170.json": 'full:"WISE J195215.3+370005"',
        "tts0074_exact.json": 'full:"TTS-0074"',
        "transit_trials_title.json": 'title:"Transit Trials" OR abs:"Transit Trials"',
        "canli_arhan_author.json": 'author:"Canli, A" OR author:"Canli, Arhan"',
        "tic_396_2mass.json": 'full:"2MASS J14184428-7731535"',
        "tic_170_2mass.json": 'full:"2MASS J19521532+3700059"',
        "tic_441_2mass.json": 'full:"2MASS J17162173+7406357"',
        "tic_387_2mass.json": 'full:"2MASS J18553818-6228503"',
        "tic_176_2mass.json": 'full:"2MASS J05500966-0036420"',
        "tic_187_2mass.json": 'full:"2MASS J04503935+4051287"',
        "tic_430_2mass.json": 'full:"2MASS J21343578+5851378"',
        "tic_431_2mass.json": 'full:"2MASS J08004870-1933354"',
    }
    for name, q in ads_queries.items():
        log.append(ads(q, CACHE / "ads" / name))
        time.sleep(0.25)

    # ASAS-SN CSV cones, smaller and easier to parse.
    asas = {
        "396654438": (214.68442258758299, -77.531611945299801),
        "441738417": (259.09049984153, 74.1099101591243),
        "170185718": (298.06383645246802, 37.0015951494507),
        "387107961": (283.909199659048, -62.4807855401171),
        "176615103": (87.5402815256718, -0.61168113481687),
        "187261476": (72.6640422256556, 40.857925279564),
        "430002604": (323.649043058348, 58.8604775709805),
        "431878376": (120.202924216758, -19.5598487546442),
        "170740143": (298.409827264589, 40.1567609082864),
    }
    for tic, (ra, dec) in asas.items():
        url = (
            "https://asas-sn.osu.edu/variables.csv?"
            + urllib.parse.urlencode({"ra": ra, "dec": dec, "radius": 0.05})
        )
        log.append(fetch(url, CACHE / "asassn" / f"cone_{tic}.csv"))
        time.sleep(0.4)

    # VizieR remaining catalogues for the lookup stars.
    viz = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
    stars = {
        "396654438": (214.68442258758299, -77.531611945299801),
        "441738417": (259.09049984153, 74.1099101591243),
        "170185718": (298.06383645246802, 37.0015951494507),
        "387107961": (283.909199659048, -62.4807855401171),
        "176615103": (87.5402815256718, -0.61168113481687),
        "187261476": (72.6640422256556, 40.857925279564),
        "430002604": (323.649043058348, 58.8604775709805),
        "431878376": (120.202924216758, -19.5598487546442),
    }
    cats = [
        ("II/366/catv2021", 30),
        ("B/gcvs/gcvs_cat", 30),
        ("B/wds/wds", 30),
        ("B/sb9/main", 30),
        ("J/ApJS/258/16/tess_ebs", 20),
        ("J/MNRAS/520/2386", 20),
        ("J/A+A/664/A96", 20),
        ("J/ApJS/259/66/table1", 20),
        ("J/MNRAS/527/3995/targets", 20),
        ("J/AJ/171/29/table2", 20),
        ("J/MNRAS/455/4136/table2", 20),
    ]
    for tic, (ra, dec) in stars.items():
        for cat, rs in cats:
            safe = cat.replace("/", "_")
            url = f"{viz}?-source={urllib.parse.quote(cat)}&-c={ra}+{dec}&-c.rs={rs}"
            dest = CACHE / "vizier" / f"{safe}_{tic}.tsv"
            if dest.exists() and dest.stat().st_size > 50:
                continue
            log.append(fetch(url, dest, timeout=60))
            time.sleep(0.15)

    # TIC by number for the seven plus 396.
    for tic in list(stars) + ["170740143"]:
        url = f"{viz}?-source=IV/38/tic&TIC={tic}"
        dest = CACHE / "vizier" / f"tic_{tic}.tsv"
        if dest.exists() and dest.stat().st_size > 50:
            continue
        log.append(fetch(url, dest, timeout=60))
        time.sleep(0.15)

    # SIMBAD retries.
    for ident, name in [
        ("TIC 396654438", "simbad_396.html"),
        ("TIC 170185718", "simbad_170.html"),
        ("TIC 441738417", "simbad_441.html"),
        ("TIC 387107961", "simbad_387.html"),
        ("CD-62 1257", "simbad_cd62.html"),
        ("KIC 1472024", "simbad_kic147.html"),
    ]:
        url = "https://simbad.cds.unistra.fr/simbad/sim-id?" + urllib.parse.urlencode({"Ident": ident, "output.format": "ASCII"})
        log.append(fetch(url, CACHE / "pages" / name, timeout=40))
        time.sleep(0.3)

    (CACHE / "fetch4_log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    ok = sum(1 for row in log if row.get("ok"))
    print(f"fetch4 done: {ok}/{len(log)} ok")


if __name__ == "__main__":
    main()
