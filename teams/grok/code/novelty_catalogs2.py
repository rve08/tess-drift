"""Catalogue lookups for job 3-novelty-sweep. Records only returned data."""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "novelty"
CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "tess-drift-grok-novelty/1.0 (academic literature check)"}

STARS = [
    {"tic": 165310952, "gaia": "2137780359106512640", "ra": 299.242957, "dec": 54.799551, "names": ["V548 Cyg", "V548 Cygni", "HD 189371", "BD+54 2255"]},
    {"tic": 358018610, "gaia": "1149198218934709632", "ra": 126.191590, "dec": 84.013188, "names": []},
    {"tic": 350622185, "gaia": "4765834696783378816", "ra": 87.540954, "dec": -56.806209, "names": ["ASAS J055010-5648.4", "HU 1395"]},
    {"tic": 298264838, "gaia": "1429924904966731392", "ra": 247.698139, "dec": 54.901002, "names": ["WISE J163047.5+545403"]},
    {"tic": 177118376, "gaia": "", "ra": 104.303159, "dec": -66.280067, "names": ["WISE J065712.7-661648"]},
    {"tic": 55746262, "gaia": "4761540210523636608", "ra": 74.904424, "dec": -60.954092, "names": []},
    {"tic": 26542657, "gaia": "2130107726449834496", "ra": 291.906075, "dec": 50.423939, "names": ["KIC 12013550"]},
    {"tic": 102929927, "gaia": "1121970222221461120", "ra": 131.928810, "dec": 71.260147, "names": ["BD+71 475"]},
    {"tic": 280321964, "gaia": "542114173716096000", "ra": 41.574241, "dec": 70.718893, "names": []},
    {"tic": 141685465, "gaia": "5265856885329446400", "ra": 90.404335, "dec": -73.474785, "names": []},
    {"tic": 260502102, "gaia": "5482799600458794624", "ra": 96.515544, "dec": -59.016248, "names": []},
    {"tic": 373915220, "gaia": "4658630187093313664", "ra": 81.752593, "dec": -67.994387, "names": []},
    {"tic": 32000625, "gaia": "4642053155197039104", "ra": 55.988009, "dec": -71.478952, "names": ["TYC 9155-22-1"]},
    {"tic": 377278259, "gaia": "2213047255786256000", "ra": 343.163145, "dec": 67.178380, "names": []},
    {"tic": 289722957, "gaia": "2148619138570994816", "ra": 274.180404, "dec": 53.246536, "names": ["AK Dra", "AK Draconis"]},
    {"tic": 159298033, "gaia": "1724059113100593920", "ra": 229.489577, "dec": 83.859443, "names": ["TY UMi", "TY Ursae Minoris"]},
]
EXTRA_GAIA = ["4761540214820969216", "1149198218934709632", "2213047255786256000"]


def fetch(url: str, dest: Path, timeout: int = 30, data: bytes | None = None, headers: dict | None = None):
    dest.parent.mkdir(parents=True, exist_ok=True)
    hdrs = dict(UA)
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, data=data, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            dest.write_bytes(raw)
            return resp.status, raw.decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        dest.write_text(f"HTTP {exc.code}\n{body[:4000]}", encoding="utf-8")
        return exc.code, body
    except Exception as exc:  # noqa: BLE001
        msg = type(exc).__name__ + ": " + str(exc)
        dest.write_text(msg, encoding="utf-8")
        return None, msg


def vizier(host: str, source: str, params: dict, dest: Path) -> dict:
    q = {"-source": source, "-out.max": "30"}
    q.update(params)
    url = f"https://{host}/viz-bin/asu-tsv?" + urllib.parse.urlencode(q)
    status, text = fetch(url, dest, timeout=35)
    ok = status == 200 and "Too many requests" not in text and not text.startswith("HTTP") and "Page unavailable" not in text
    return {"url": url, "status": status, "ok": ok, "head": text[:400], "nlines": text.count("\n")}


def simbad(ident: str, dest: Path) -> dict:
    urls = [
        "https://simbad.cds.unistra.fr/simbad/sim-id?" + urllib.parse.urlencode({"Ident": ident, "output.format": "ASCII"}),
        "https://simbad.harvard.edu/simbad/sim-id?" + urllib.parse.urlencode({"Ident": ident, "output.format": "ASCII"}),
        "http://simbad.u-strasbg.fr/simbad/sim-id?" + urllib.parse.urlencode({"Ident": ident, "output.format": "ASCII"}),
    ]
    tries = []
    for i, url in enumerate(urls):
        status, text = fetch(url, dest.with_name(dest.stem + f"_{i}.txt"), timeout=25)
        tries.append({"url": url, "status": status, "head": text[:300]})
        if status == 200 and "Identifier" in text or (status == 200 and "No known" in text) or (status == 200 and ident.split()[0] in text):
            if "timeout" not in text.lower() and "Page unavailable" not in text:
                return {"ident": ident, "ok": True, "tries": tries, "text": text}
        time.sleep(0.3)
    return {"ident": ident, "ok": False, "tries": tries}


def gaia_batch(ids: list[str], dest: Path) -> dict:
    idlist = ",".join(ids)
    query = (
        "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, parallax, radial_velocity, "
        "non_single_star, astrometric_excess_noise "
        f"FROM gaiadr3.gaia_source WHERE source_id IN ({idlist})"
    )
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": query}
    ).encode()
    status, text = fetch(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        dest,
        timeout=50,
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    return {"ids": ids, "status": status, "head": text[:500]}


def gaia_cone(ra: float, dec: float, dest: Path, radius_arcsec: float = 12.0) -> dict:
    radius_deg = radius_arcsec / 3600.0
    query = (
        "SELECT TOP 8 source_id, ra, dec, phot_g_mean_mag, ruwe, "
        f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra}, {dec})) AS dist "
        "FROM gaiadr3.gaia_source "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {radius_deg})) "
        "ORDER BY dist"
    )
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": query}
    ).encode()
    status, text = fetch(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        dest,
        timeout=50,
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    return {"ra": ra, "dec": dec, "status": status, "head": text[:500]}


def vsx_coord(ra: float, dec: float, tag: str) -> dict:
    url = "https://www.aavso.org/vsx/index.php?" + urllib.parse.urlencode(
        {"view": "results.get", "coords": f"{ra} {dec}", "format": "d", "size": "180"}
    )
    dest = CACHE / "vsx2" / f"{tag}.html"
    status, text = fetch(url, dest, timeout=25)
    return {"tag": tag, "url": url, "status": status, "len": len(text), "head": text[:300]}


def mast_tic(tic: int) -> dict:
    url = f"https://catalogs.mast.stsci.edu/api/v0.1/tic?ID={tic}&format=json"
    dest = CACHE / "mast_tic" / f"{tic}.json"
    status, text = fetch(url, dest, timeout=30)
    return {"tic": tic, "status": status, "head": text[:400]}


def main() -> None:
    report: dict = {
        "harvard": [],
        "simbad": [],
        "gaia": [],
        "gaia_cone": [],
        "vsx": [],
        "mast": [],
        "failed": [],
    }

    # SIMBAD retry first, as the job asked.
    for star in STARS:
        idents = [f"TIC {star['tic']}"] + star["names"]
        if star["gaia"]:
            idents.append(f"Gaia DR3 {star['gaia']}")
        for ident in idents:
            rec = simbad(ident, CACHE / "simbad2" / f"{star['tic']}_{ident.replace(' ', '_').replace('/', '_')}.txt")
            report["simbad"].append({k: v for k, v in rec.items() if k != "text"})
            print("simbad", ident, rec["ok"], rec["tries"][0]["status"] if rec["tries"] else None)
            time.sleep(0.25)

    for star in STARS:
        rec = mast_tic(star["tic"])
        report["mast"].append(rec)
        print("mast", star["tic"], rec["status"])
        time.sleep(0.2)

    catalogs = [
        ("IV/39/tic82", "TIC"),
        ("B/vsx/vsx", "TIC"),
        ("J/ApJS/258/16/table2", "TIC"),
        ("J/ApJS/279/50/catalog", "TIC"),
        ("II/366/catalog", None),
    ]
    for star in STARS:
        for source, key in catalogs:
            dest = CACHE / "harvard" / f"{star['tic']}_{source.replace('/', '_')}.tsv"
            if key:
                rec = vizier("vizier.cfa.harvard.edu", source, {key: str(star["tic"])}, dest)
            else:
                rec = vizier(
                    "vizier.cfa.harvard.edu",
                    source,
                    {"-c": f"{star['ra']} {star['dec']}", "-c.rs": "30"},
                    dest,
                )
            rec["tic"] = star["tic"]
            rec["source"] = source
            report["harvard"].append({k: v for k, v in rec.items() if k != "url"} | {"url": rec["url"]})
            print("harvard", star["tic"], source, rec["ok"], rec["status"])
            time.sleep(0.35)

    for gid in EXTRA_GAIA:
        dest = CACHE / "harvard" / f"gaia_{gid}_veb.tsv"
        rec = vizier("vizier.cfa.harvard.edu", "I/358/veb", {"Source": gid}, dest)
        rec["gaia"] = gid
        rec["source"] = "I/358/veb"
        report["harvard"].append(rec)
        dest2 = CACHE / "harvard" / f"gaia_{gid}_vsx.tsv"
        rec2 = vizier("vizier.cfa.harvard.edu", "B/vsx/vsx", {"GaiaDR3": gid}, dest2)
        rec2["gaia"] = gid
        rec2["source"] = "B/vsx/vsx"
        report["harvard"].append(rec2)
        print("harvard gaia", gid, rec["ok"], rec2["ok"])
        time.sleep(0.35)

    gaia_ids = [s["gaia"] for s in STARS if s["gaia"]] + EXTRA_GAIA
    # unique, preserve order
    seen = set()
    uniq = []
    for gid in gaia_ids:
        if gid not in seen:
            seen.add(gid)
            uniq.append(gid)
    for i in range(0, len(uniq), 3):
        batch = uniq[i : i + 3]
        rec = gaia_batch(batch, CACHE / "gaia2" / f"batch_{i}.json")
        report["gaia"].append(rec)
        print("gaia", batch, rec["status"])
        time.sleep(0.6)

    for star in STARS:
        rec = gaia_cone(star["ra"], star["dec"], CACHE / "gaia2" / f"cone_{star['tic']}.json")
        rec["tic"] = star["tic"]
        report["gaia_cone"].append(rec)
        print("cone", star["tic"], rec["status"])
        time.sleep(0.6)

    # VSX: one try per star. Previous HTML queries returned HTTP 504.
    for star in STARS:
        rec = vsx_coord(star["ra"], star["dec"], str(star["tic"]))
        report["vsx"].append(rec)
        print("vsx", star["tic"], rec["status"], rec["len"])
        time.sleep(0.4)

    (CACHE / "catalogs2.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main()
