"""Remaining catalogue lookups after novelty_retry.py: SIMBAD TAP, VSX names, Gaia leftovers."""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "novelty"
UA = {"User-Agent": "tess-drift-grok-novelty/1.0 (academic literature check)"}

NAMES = [
    "TIC 165310952",
    "V548 Cyg",
    "HD 189371",
    "TIC 358018610",
    "Gaia DR3 1149198218934709632",
    "TIC 350622185",
    "ASAS J055010-5648.4",
    "HU 1395",
    "TIC 298264838",
    "WISE J163047.5+545403",
    "TIC 177118376",
    "WISE J065712.7-661648",
    "TIC 55746262",
    "Gaia DR3 4761540214820969216",
    "TIC 26542657",
    "KIC 12013550",
    "TIC 102929927",
    "BD+71 475",
    "TIC 280321964",
    "TIC 141685465",
    "TYC 9176-485-1",
    "TIC 260502102",
    "TIC 373915220",
    "TIC 32000625",
    "TYC 9155-22-1",
    "TIC 377278259",
    "TIC 289722957",
    "AK Dra",
    "TIC 159298033",
    "TY UMi",
]

VSX_NAMES = [
    "V548 Cyg",
    "AK Dra",
    "TY UMi",
    "BD+71 475",
    "KIC 12013550",
    "ASAS J055010-5648.4",
    "WISE J163047.5+545403",
    "WISE J065712.7-661648",
    "HU 1395",
    "TYC 9176-485-1",
    "TYC 9155-22-1",
    "Gaia DR3 1149198218934709632",
    "Gaia DR3 4761540214820969216",
]

CONES = [
    (289722957, 274.180404, 53.246536),
    (159298033, 229.489577, 83.859443),
    (102929927, 131.928810, 71.260147),
    (280321964, 41.574241, 70.718893),
    (141685465, 90.404335, -73.474785),
    (260502102, 96.515544, -59.016248),
    (373915220, 81.752593, -67.994387),
    (26542657, 291.906075, 50.423939),
    (55746262, 74.904101, -60.955220),
]

GAIA_EB_DR3 = [
    ["1121970222221461120", "542114173716096000", "5265856885329446400"],
    ["5482799600458794624", "4658630187093313664", "4642053155197039104"],
    ["1429924904966731392", "4761540210523636608", "2130107726449834496"],
    ["5282020775706772736", "5282020775704984960", "4761540214820236032"],
]
GAIA_EB_DR4 = [
    ["1121970222221461120", "542114173716096000", "5265856885329446400"],
    ["5482799600458794624", "4658630187093313664", "4642053155197039104"],
    ["1429924904966731392", "4761540210523636608", "2130107726449834496"],
    ["4761540214820969216", "5282020775706772736", "1149198218934709632"],
]
GAIA_NSS = [
    ["1121970222221461120", "542114173716096000", "5265856885329446400"],
    ["5482799600458794624", "4658630187093313664", "4642053155197039104"],
    ["2137780359106512640", "2130107726449834496", "2213047255786256000"],
]


def fetch(url, dest, timeout=30, data=None, headers=None):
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
        raw = exc.read() if exc.fp else b""
        dest.write_bytes(raw)
        return exc.code, raw.decode("utf-8", errors="replace")
    except Exception as exc:
        dest.write_text(f"{type(exc).__name__}: {exc}", encoding="utf-8")
        return None, f"{type(exc).__name__}: {exc}"


def simbad_tap(ident, dest):
    q = (
        "SELECT TOP 8 b.main_id, b.otype, i.id "
        "FROM ident AS i JOIN basic AS b ON i.oidref = b.oid "
        f"WHERE i.id = '{ident.replace(chr(39), '')}'"
    )
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": q}
    ).encode()
    last = (None, "")
    for host in ("simbad.harvard.edu", "simbad.cds.unistra.fr"):
        status, text = fetch(
            f"https://{host}/simbad/sim-tap/sync",
            dest,
            timeout=25,
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        last = (status, text)
        if status == 200 and "Page unavailable" not in text and "TimeoutError" not in text:
            return status, text
        time.sleep(0.4)
    return last


def gaia_tap(query, dest):
    data = urllib.parse.urlencode(
        {
            "REQUEST": "doQuery",
            "LANG": "ADQL",
            "FORMAT": "json",
            "QUERY": query,
        }
    ).encode()
    return fetch(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        dest,
        timeout=40,
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )


def main():
    report = {"simbad": [], "vsx": [], "gaia": []}

    for ident in NAMES:
        dest = CACHE / "simbad_left" / f"{ident.replace(' ', '_').replace('*', 'x').replace('+', 'p')}.json"
        status, text = simbad_tap(ident, dest)
        report["simbad"].append({"ident": ident, "status": status, "head": text[:300]})
        print("simbad", ident, status, text[:80].replace("\n", " "))
        time.sleep(0.3)

    for name in VSX_NAMES:
        dest = CACHE / "vsx_left" / f"name_{name.replace(' ', '_').replace('+', 'p')}.tsv"
        url = (
            "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx"
            f"&Name={urllib.parse.quote(name)}&-out.max=10"
        )
        status, text = fetch(url, dest, timeout=30)
        report["vsx"].append({"name": name, "status": status, "head": text[:250]})
        print("vsx name", name, status)
        time.sleep(0.4)

    for tic, ra, dec in CONES:
        dest = CACHE / "vsx_left" / f"cone60_{tic}.tsv"
        url = (
            "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx"
            f"&-c={ra}+{dec}&-c.rs=60&-out.max=20"
        )
        status, text = fetch(url, dest, timeout=30)
        report["vsx"].append({"cone": tic, "status": status, "head": text[:250]})
        print("vsx cone", tic, status)
        time.sleep(0.4)

    for i, ids in enumerate(GAIA_EB_DR3):
        q = (
            "SELECT source_id, frequency FROM gaiadr3.vari_eclipsing_binary "
            f"WHERE source_id IN ({','.join(ids)})"
        )
        status, text = gaia_tap(q, CACHE / "gaia_left" / f"eb3_retry_{i}.json")
        report["gaia"].append({"q": "dr3eb", "i": i, "status": status, "head": text[:250]})
        print("gaia dr3 eb", i, status)
        time.sleep(1.0)

    for i, ids in enumerate(GAIA_EB_DR4):
        q = (
            "SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary "
            f"WHERE source_id IN ({','.join(ids)})"
        )
        status, text = gaia_tap(q, CACHE / "gaia_left" / f"eb4_retry_{i}.json")
        report["gaia"].append({"q": "dr4eb", "i": i, "status": status, "head": text[:250]})
        print("gaia dr4 eb", i, status)
        time.sleep(1.0)

    for i, ids in enumerate(GAIA_NSS):
        q = (
            "SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit "
            f"WHERE source_id IN ({','.join(ids)})"
        )
        status, text = gaia_tap(q, CACHE / "gaia_left" / f"nss3_retry_{i}.json")
        report["gaia"].append({"q": "dr3nss", "i": i, "status": status, "head": text[:250]})
        print("gaia dr3 nss", i, status)
        time.sleep(1.0)

    (CACHE / "left.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main()
