"""Retries and name searches for 37-grok-novelty-ten. ADS_TOKEN never printed."""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "novelty_ten"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "tess-drift-grok/1.0"}
HOST = "vizier.cfa.harvard.edu"
GIANT = "5593826360487373696"
GIANT_RA = "117.09764124322305"
GIANT_DEC = "-34.384836204895265"
STARS = json.loads((CACHE / "stars.json").read_text(encoding="utf-8"))


def fetch(url: str, dest: Path, timeout: int = 45) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 80:
        head = dest.read_text(encoding="utf-8", errors="replace")[:80]
        if not head.startswith(("HTTPError", "URLError", "Timeout", "InvalidURL", "OSError")):
            print("GET", dest.name, "skip", dest.stat().st_size, flush=True)
            return True
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dest.write_bytes(resp.read())
        print("GET", dest.name, dest.stat().st_size, flush=True)
        return True
    except Exception as exc:  # noqa: BLE001
        dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
        print("GET", dest.name, "FAIL", type(exc).__name__, flush=True)
        return False


def tap(sql: str, name: str) -> bool:
    dest = CACHE / "gaia" / f"{name}.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.read_text(encoding="utf-8", errors="replace").lstrip().startswith("{"):
        print("TAP", name, "skip", flush=True)
        return True
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=90) as resp:
                dest.write_bytes(resp.read())
            print("TAP", name, "ok", dest.stat().st_size, flush=True)
            time.sleep(0.8)
            return True
        except Exception as exc:  # noqa: BLE001
            last = exc
            print("TAP", name, "retry", attempt, type(exc).__name__, flush=True)
            time.sleep(3 + attempt * 3)
    dest.write_text(type(last).__name__ + ": " + str(last), encoding="utf-8")
    print("TAP", name, "FAIL", flush=True)
    return False


def ads(q: str, name: str, rows: int = 12) -> None:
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


def vizier(source: str, extra: str, name: str) -> None:
    url = f"https://{HOST}/viz-bin/asu-tsv?-source={source}&{extra}&-out.max=20"
    fetch(url, CACHE / "vizier" / f"{name}.tsv", timeout=40)
    time.sleep(0.2)


def chunks(items: list[str], n: int) -> list[list[str]]:
    return [items[i : i + n] for i in range(0, len(items), n)]


def gaia_batch(ids: str, tag: str) -> None:
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, parallax, non_single_star, "
        "radial_velocity, teff_gspphot, phot_variable_flag FROM gaiadr3.gaia_source "
        f"WHERE source_id IN ({ids})",
        f"dr3_src_{tag}",
    )
    tap(
        "SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit "
        f"WHERE source_id IN ({ids})",
        f"dr3_nss_{tag}",
    )
    tap(
        "SELECT source_id, frequency FROM gaiadr3.vari_eclipsing_binary "
        f"WHERE source_id IN ({ids})",
        f"dr3_eb_{tag}",
    )
    tap(
        "SELECT source_id, best_class_name FROM gaiadr3.vari_classifier_result "
        f"WHERE source_id IN ({ids})",
        f"dr3_class_{tag}",
    )
    tap(
        "SELECT source_id, nss_solution_type FROM gaiadr3.nss_non_linear_spectro "
        f"WHERE source_id IN ({ids})",
        f"dr3_nls_{tag}",
    )
    tap(
        "SELECT source_id, solution_type FROM gaiadr3.nss_acceleration_astro "
        f"WHERE source_id IN ({ids})",
        f"dr3_acc_{tag}",
    )
    tap(
        "SELECT source_id, solution_type, period, eccentricity, inclination "
        "FROM gaiadr4.nss_two_body_orbit "
        f"WHERE source_id IN ({ids})",
        f"dr4_nss_{tag}",
    )
    tap(
        "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
        f"WHERE source_id IN ({ids})",
        f"dr4_eb_{tag}",
    )
    tap(
        "SELECT source_id, solution_type FROM gaiadr4.nss_acceleration_astro "
        f"WHERE source_id IN ({ids})",
        f"dr4_acc_{tag}",
    )
    tap(
        "SELECT source_id, solution_type FROM gaiadr4.nss_non_linear_spectro "
        f"WHERE source_id IN ({ids})",
        f"dr4_nls_{tag}",
    )


def main() -> None:
    print("start novelty_ten_follow", flush=True)
    gaia_ids = [s["gaia_dr3"] for s in STARS]
    for i, batch in enumerate(chunks(gaia_ids, 3)):
        gaia_batch(",".join(batch), str(i))
    gaia_batch(GIANT, "giant")
    tap(
        "SELECT source_id, ra, dec, phot_g_mean_mag, parallax FROM gaiadr4.gaia_source "
        f"WHERE source_id = {GIANT}",
        "dr4_src_giant",
    )
    tap(
        "SELECT table_name FROM tap_schema.tables WHERE table_name LIKE 'gaiadr4.vari%'",
        "dr4_vari_tables",
    )
    tap(
        "SELECT source_id, best_class_name FROM gaiadr4.vari_classifier_result "
        f"WHERE source_id = {GIANT}",
        "dr4_class_giant",
    )

    vizier("V/133/kic", "KIC=9842072", "kic_9842072")
    vizier("J/ApJS/208/4/table1", "KIC=9842072", "kirk_9842072")
    vizier("B/kepler/catalog", "KIC=9842072", "kepler_cat_9842072")

    cone = f"-c={GIANT_RA}%20{GIANT_DEC}&-c.rs=30"
    vizier("B/vsx/vsx", cone, "vsx_giant")
    vizier("II/366/catv2021", cone, "asassn_giant")
    vizier("B/gcvs/gcvs_cat", cone, "gcvs_giant")
    vizier("II/246/out", cone, "twomass_giant")
    vizier("IV/38/tic", f"GAIA={GIANT}", "tic_giant")
    vizier("I/355/gaiadr3", f"Source={GIANT}", "gaia_dr3_giant")
    fetch(
        f"https://asas-sn.osu.edu/variables?ra={GIANT_RA}&dec={GIANT_DEC}&radius=1.0",
        CACHE / "pages" / "asassn_cone_giant.html",
        timeout=30,
    )
    fetch(
        f"https://simbad.cds.unistra.fr/simbad/sim-id?Ident=Gaia+DR3+{GIANT}&output.format=ASCII",
        CACHE / "simbad" / "cds_giant.txt",
        timeout=30,
    )
    fetch(
        f"https://simbad.harvard.edu/simbad/sim-id?Ident=Gaia+DR3+{GIANT}&submit=submit+id",
        CACHE / "simbad" / "harvard_gaia_giant.html",
        timeout=40,
    )
    fetch(
        f"https://simbad.harvard.edu/simbad/sim-coo?Coord={GIANT_RA}+{GIANT_DEC}&Radius=30&Radius.unit=arcsec&submit=submit+query",
        CACHE / "simbad" / "harvard_coo_giant.html",
        timeout=40,
    )

    names = {
        "272082148": ['"KIC 9842072"', '"ZTF J194435.36+463706.6"', '"ASASSN-V J194435.34+463706.9"'],
        "63219967": ['"ASASSN-V J102909.70+170116.9"'],
        "383190695": ['"ASAS J093020+0416.8"', '"TYC 0238-00235-1"', '"ASASSN-V J093019.53+041649.7"'],
        "419472072": ['"ZTF J211002.34+292625.5"'],
        "24077360": ['"BX CrB"', '"ASASSN-V J160229.64+373330.9"'],
        "288549085": ['"ASAS J124720-1148.6"', '"TYC 5538-01442-1"', '"ASASSN-V J124720.02-114835.7"'],
        "263306118": ['"ASAS J153639-6816.6"', '"TYC 9260-01227-1"', '"ASASSN-V J153639.17-681636.6"'],
        "243569925": ['"ASASSN-V J203947.12+192251.3"'],
        "450338244": ['"ZTF J131937.77+230113.9"', '"ASASSN-V J131937.75+230113.7"'],
        "26271720": ['"ASAS J145231-0939.1"', '"ASASSN-V J145230.64-093906.9"'],
        "51172131": ['"TYC 3781-172-1"', '"TYC 3781-00172-1"', '"ASASSN-V J072016.39+541329.0"'],
        "77259751": ['"ZTF J024326.75+354502.9"', '"ASASSN-V J024326.90+354500.5"'],
        "192818571": ['"2MASS J17411812-2956168"'],
        "429045307": ['"TYC 2709-00425-1"'],
        "422252417": ['"ASAS J125630+0849.3"', '"TYC 0883-00364-1"', '"ASASSN-V J125629.48+084920.4"'],
        "20573436": ['"TYC 2230-01237-1"'],
        "245131999": ['"WISE J131237.4-483029"', '"TYC 8251-01557-1"', '"ASASSN-V J131237.41-483029.8"'],
        "210037094": ['"ROTSE1 J223452.37+175210.5"', '"ASASSN-V J223452.33+175212.0"'],
    }

    for s in STARS:
        tic = s["tic"]
        gaia = s["gaia_dr3"]
        ra = s["ra"]
        dec = s["dec"]
        vsx = CACHE / "vizier" / f"vsx_{tic}.tsv"
        text = vsx.read_text(encoding="utf-8", errors="replace") if vsx.exists() else ""
        if "B/vsx/vsx" not in text or text.startswith(("HTTPError", "URLError", "Timeout")):
            vizier("B/vsx/vsx", f"-c={ra}%20{dec}&-c.rs=30", f"vsx_{tic}")
        fetch(
            f"https://simbad.cds.unistra.fr/simbad/sim-id?Ident=TIC+{tic}&output.format=ASCII",
            CACHE / "simbad" / f"cds_tic_{tic}.txt",
            timeout=30,
        )
        fetch(
            f"https://simbad.harvard.edu/simbad/sim-id?Ident=TIC+{tic}&submit=submit+id",
            CACHE / "simbad" / f"harvard_tic_{tic}.html",
            timeout=40,
        )
        fetch(
            f"https://simbad.harvard.edu/simbad/sim-id?Ident=Gaia+DR3+{gaia}&submit=submit+id",
            CACHE / "simbad" / f"harvard_gaia_{tic}.html",
            timeout=40,
        )
        cone_html = CACHE / "pages" / f"asassn_cone_{tic}.html"
        if (not cone_html.exists()) or cone_html.read_text(encoding="utf-8", errors="replace").startswith(
            ("HTTPError", "URLError", "Timeout")
        ):
            fetch(
                f"https://asas-sn.osu.edu/variables?ra={ra}&dec={dec}&radius=1.0",
                cone_html,
                timeout=30,
            )
        vizier("J/A+A/670/A75", f"GaiaDR3={gaia}", f"czav_{tic}")
        for i, name in enumerate(names.get(tic, [])):
            ads(f"full:{name}", f"name_{tic}_{i}")
        arxiv_fail = CACHE / "arxiv" / f"tic_{tic}.xml"
        if arxiv_fail.exists() and arxiv_fail.read_text(encoding="utf-8", errors="replace").startswith(
            ("HTTPError", "URLError", "Timeout")
        ):
            fetch(
                "https://export.arxiv.org/api/query?"
                + urllib.parse.urlencode({"search_query": f'all:"{tic}"', "start": 0, "max_results": 8}),
                arxiv_fail,
                timeout=40,
            )
            time.sleep(3.0)

    ads('full:"BX CrB" OR full:"BX CrB"', "name_bxcrb")
    ads('full:"KIC 9842072"', "name_kic9842072")
    ads('full:"5593826360487373696"', "gaia_giant")
    print("done novelty_ten_follow", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
