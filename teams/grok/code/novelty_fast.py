"""Fast remaining lookups: SIMBAD one-shot, MAST TIC, Gaia TAP, VSX ident."""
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

STARS = [
    (165310952, "2137780359106512640", 299.242957, 54.799551, ["V548 Cyg", "HD 189371"]),
    (358018610, "1149198218934709632", 126.191590, 84.013188, []),
    (350622185, "4765834696783378816", 87.540954, -56.806209, ["ASAS J055010-5648.4"]),
    (298264838, "1429924904966731392", 247.698139, 54.901002, ["WISE J163047.5+545403"]),
    (177118376, "", 104.303159, -66.280067, ["WISE J065712.7-661648"]),
    (55746262, "4761540210523636608", 74.904424, -60.954092, []),
    (26542657, "2130107726449834496", 291.906075, 50.423939, ["KIC 12013550"]),
    (102929927, "1121970222221461120", 131.928810, 71.260147, ["BD+71 475"]),
    (280321964, "542114173716096000", 41.574241, 70.718893, []),
    (141685465, "5265856885329446400", 90.404335, -73.474785, []),
    (260502102, "5482799600458794624", 96.515544, -59.016248, []),
    (373915220, "4658630187093313664", 81.752593, -67.994387, []),
    (32000625, "4642053155197039104", 55.988009, -71.478952, ["TYC 9155-22-1"]),
    (377278259, "2213047255786256000", 343.163145, 67.178380, []),
    (289722957, "2148619138570994816", 274.180404, 53.246536, ["AK Dra"]),
    (159298033, "1724059113100593920", 229.489577, 83.859443, ["TY UMi"]),
]
EXTRA = ["4761540214820969216"]


def fetch(url, dest, timeout=18, data=None, headers=None):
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
        dest.write_text(f"HTTP {exc.code}\n{body[:3000]}", encoding="utf-8")
        return exc.code, body
    except Exception as exc:  # noqa: BLE001
        msg = type(exc).__name__ + ": " + str(exc)
        dest.write_text(msg, encoding="utf-8")
        return None, msg


def gaia_tap(query, dest):
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": query}
    ).encode()
    return fetch(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        dest,
        timeout=45,
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )


def main():
    report = {"simbad": [], "mast": [], "gaia": [], "gaia_eb": [], "vsx": [], "sesame": []}

    # SIMBAD: one try per identifier on CDS, then Harvard if CDS fails.
    for tic, gaia, ra, dec, names in STARS:
        idents = [f"TIC {tic}"] + names
        if gaia:
            idents.append(f"Gaia DR3 {gaia}")
        for ident in idents:
            rec = {"ident": ident, "tries": []}
            for host in ("simbad.cds.unistra.fr", "simbad.harvard.edu"):
                url = f"https://{host}/simbad/sim-id?" + urllib.parse.urlencode(
                    {"Ident": ident, "output.format": "ASCII"}
                )
                dest = CACHE / "simbad3" / f"{tic}_{host.split('.')[1]}_{ident.replace(' ', '_')}.txt"
                status, text = fetch(url, dest, timeout=12)
                rec["tries"].append({"host": host, "status": status, "head": text[:250]})
                if status == 200 and "Page unavailable" not in text and "timed out" not in text.lower():
                    rec["ok"] = True
                    rec["text_head"] = text[:1500]
                    break
            rec.setdefault("ok", False)
            report["simbad"].append(rec)
            print("simbad", ident, rec["ok"], rec["tries"][-1]["status"])
            time.sleep(0.15)

        url = "https://cds.unistra.fr/cgi-bin/nph-sesame/-oxp/SNV?" + urllib.parse.quote(f"TIC {tic}")
        status, text = fetch(url, CACHE / "sesame" / f"{tic}.xml", timeout=12)
        report["sesame"].append({"tic": tic, "status": status, "head": text[:400]})
        print("sesame", tic, status)

        status, text = fetch(
            f"https://catalogs.mast.stsci.edu/api/v0.1/tic?ID={tic}&format=json",
            CACHE / "mast_tic" / f"{tic}.json",
            timeout=20,
        )
        report["mast"].append({"tic": tic, "status": status, "head": text[:500]})
        print("mast", tic, status)

        # VSX HTML previously returned HTTP 504; skip here and retry in the browser.

    ids = [s[1] for s in STARS if s[1]] + EXTRA
    for i in range(0, len(ids), 3):
        batch = ids[i : i + 3]
        idlist = ",".join(batch)
        q = (
            "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, parallax, radial_velocity, non_single_star "
            f"FROM gaiadr3.gaia_source WHERE source_id IN ({idlist})"
        )
        status, text = gaia_tap(q, CACHE / "gaia3" / f"src_{i}.json")
        report["gaia"].append({"batch": batch, "status": status, "head": text[:600]})
        print("gaia src", batch, status)
        q2 = (
            "SELECT source_id, freq, period, derived_primary_ecl_depth, derived_secondary_ecl_depth "
            f"FROM gaiadr3.vari_eclipsing_binary WHERE source_id IN ({idlist})"
        )
        status2, text2 = gaia_tap(q2, CACHE / "gaia3" / f"eb_{i}.json")
        report["gaia_eb"].append({"batch": batch, "status": status2, "head": text2[:600]})
        print("gaia eb", batch, status2)
        time.sleep(0.5)

    # 177118376 has no ExoFOP Gaia id: cone search.
    q = (
        "SELECT TOP 8 source_id, ra, dec, phot_g_mean_mag, ruwe, "
        "DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', 104.303159, -66.280067)) AS dist "
        "FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), "
        "CIRCLE('ICRS', 104.303159, -66.280067, 0.004))"
    )
    status, text = gaia_tap(q, CACHE / "gaia3" / "cone_177118376.json")
    report["gaia"].append({"cone": 177118376, "status": status, "head": text[:800]})
    print("cone 177118376", status)

    q = (
        "SELECT TOP 8 source_id, ra, dec, phot_g_mean_mag, ruwe, "
        "DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', 74.904424, -60.954092)) AS dist "
        "FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), "
        "CIRCLE('ICRS', 74.904424, -60.954092, 0.003))"
    )
    status, text = gaia_tap(q, CACHE / "gaia3" / "cone_55746262.json")
    report["gaia"].append({"cone": 55746262, "status": status, "head": text[:800]})
    print("cone 55746262", status)

    (CACHE / "fast.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main()
