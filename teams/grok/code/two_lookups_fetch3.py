"""Retry Gaia NSS/EB, Zenodo records, TTS-0074, remaining papers."""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\two_lookups")
UA = "tess-drift-grok/62 (research lookup)"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def fetch(url: str, dest: Path, timeout: int = 90) -> dict:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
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
            return {"ok": True, "bytes": dest.stat().st_size, "url": query[:80]}
    except Exception as exc:
        dest.write_text(json.dumps({"query": query, "error": str(exc)}), encoding="utf-8")
        return {"ok": False, "error": str(exc), "url": query[:80]}


def main() -> None:
    log = []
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
                "SELECT source_id, solution_type, period, period_error "
                f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({batch})",
                CACHE / "gaia" / f"dr4_nss_retry_{n}.json",
            )
            log.append(rec)
            if rec.get("ok"):
                break
            time.sleep(2)
        time.sleep(0.5)
        for attempt in range(3):
            rec = tap(
                "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
                f"WHERE source_id IN ({batch})",
                CACHE / "gaia" / f"dr4_eb_retry_{n}.json",
            )
            log.append(rec)
            if rec.get("ok"):
                break
            time.sleep(2)
        time.sleep(0.5)
        rec = tap(
            "SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source "
            f"WHERE source_id IN ({batch})",
            CACHE / "gaia" / f"dr4_source_retry_{n}.json",
        )
        log.append(rec)
        time.sleep(0.5)

    # Zenodo record pages named on the opened GitHub README, plus HTML search.
    recids = [
        "25568330",
        "25583146",
        "25579775",
        "25574989",
        "25582547",
        "25579676",
        "25580018",
        "25579816",
        "25582520",
        "25584926",
        "25584858",
        "25584518",
        "25584213",
        "25583960",
        "25583065",
        "25582764",
        "25582477",
        "25582358",
        "25582220",
        "25581469",
        "25580582",
        "25579030",
        "25579263",
        "25583127",
        "25578263",
        "25568477",
        "25582395",
        "25568712",
    ]
    for recid in recids:
        log.append(fetch(f"https://zenodo.org/api/records/{recid}", CACHE / "zenodo" / f"record_{recid}.json"))
        time.sleep(0.25)
        log.append(fetch(f"https://zenodo.org/records/{recid}", CACHE / "zenodo" / f"record_{recid}.html"))
        time.sleep(0.25)

    for q in ("Canli", "quantavane", "TTS-0074", "TIC 396654438", "DM Sge", "Transit Trials"):
        safe = "".join(ch if ch.isalnum() else "_" for ch in q)
        log.append(fetch("https://zenodo.org/search?" + urllib.parse.urlencode({"q": q}), CACHE / "zenodo" / f"html_{safe}.html"))
        time.sleep(0.3)

    # TTS-0074 pages that may exist.
    for url, name in [
        ("https://zenodo.org/search?q=TTS-0074", "zenodo_tts_search.html"),
        ("https://github.com/search?q=TTS-0074&type=code", "github_tts0074.html"),
        ("https://github.com/search?q=%22Transit+Trials%22&type=repositories", "github_transit_trials.html"),
        ("https://arxiv.org/search/?query=TTS-0074&searchtype=all", "arxiv_tts0074.html"),
    ]:
        log.append(fetch(url, CACHE / "pages" / name))
        time.sleep(0.3)

    # Remaining triply eclipsing papers from the 59 list, HTML only.
    for aid in (
        "2002.06902",
        "2006.10449",
        "2205.03934",
        "2309.14200",
        "2410.01711",
        "2510.04565",
        "2605.20080",
        "2609.25332",
    ):
        log.append(fetch(f"https://arxiv.org/html/{aid}", CACHE / "arxiv" / f"{aid}.html", timeout=120))
        time.sleep(0.4)

    # ASAS-SN retry for 441738417.
    log.append(
        fetch(
            "https://asas-sn.osu.edu/variables?ra=259.09049984153&dec=74.1099101591243&radius=1.0",
            CACHE / "asassn" / "cone_441738417.html",
        )
    )

    (CACHE / "fetch3_log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    ok = sum(1 for row in log if row.get("ok"))
    print(f"fetch3 done: {ok}/{len(log)} ok")


if __name__ == "__main__":
    main()
