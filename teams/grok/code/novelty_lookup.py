"""Look up TIC, Gaia, VSX, VizieR and ExoFOP rows. Records only returned data."""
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

TICS = [
    165310952, 358018610, 350622185, 298264838, 177118376, 55746262,
    26542657, 102929927, 280321964, 141685465, 260502102, 373915220,
    32000625, 377278259, 289722957, 159298033,
]


def fetch(url: str, dest: Path, timeout: int = 35, data: bytes | None = None, headers: dict | None = None):
    dest.parent.mkdir(parents=True, exist_ok=True)
    hdrs = dict(UA)
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, data=data, headers=hdrs)
    last = ""
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
                dest.write_bytes(raw)
                return resp.status, raw.decode("utf-8", errors="replace")
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            dest.write_text(f"HTTP {exc.code}\n{body[:4000]}", encoding="utf-8")
            last = f"HTTP {exc.code}"
            if exc.code in (429, 500, 502, 503, 504):
                time.sleep(2 + 2 * attempt)
                continue
            return exc.code, body
        except Exception as exc:  # noqa: BLE001
            last = type(exc).__name__ + ": " + str(exc)
            time.sleep(1 + attempt)
    dest.write_text(last, encoding="utf-8")
    return None, last


def vizier(source: str, key: str, value: str, dest: Path) -> dict:
    urls = [
        "https://vizier.cds.unistra.fr/viz-bin/asu-tsv?"
        + urllib.parse.urlencode({"-source": source, key: value, "-out.max": "20"}),
        "http://vizier.u-strasbg.fr/viz-bin/asu-tsv?"
        + urllib.parse.urlencode({"-source": source, key: value, "-out.max": "20"}),
    ]
    out = {"source": source, "key": key, "value": value, "tries": []}
    for i, url in enumerate(urls):
        status, text = fetch(url, dest.with_name(dest.stem + f"_{i}.tsv"), timeout=30)
        out["tries"].append({"status": status, "head": text[:250]})
        if status == 200 and "Too many requests" not in text and not text.startswith("HTTP"):
            out["ok"] = True
            out["text"] = text
            dest.write_text(text, encoding="utf-8")
            break
        time.sleep(0.3)
    return out


def exofop(tic: int) -> dict:
    url = f"https://exofop.ipac.caltech.edu/tess/gototicid.php?target={tic}&jsonext"
    dest = CACHE / "exofop" / f"{tic}.json"
    status, text = fetch(url, dest, timeout=30)
    rec = {"tic": tic, "status": status}
    if status == 200:
        try:
            rec["json"] = json.loads(text)
        except json.JSONDecodeError:
            rec["head"] = text[:300]
    else:
        rec["head"] = text[:300]
    return rec


def vsx_coord(ra: float, dec: float, tag: str) -> dict:
    url = "https://vsx.aavso.org/index.php?" + urllib.parse.urlencode(
        {"view": "results.get", "coords": f"{ra} {dec}", "format": "d", "size": "180"}
    )
    dest = CACHE / "vsx" / f"{tag}.html"
    status, text = fetch(url, dest, timeout=40)
    return {"tag": tag, "status": status, "len": len(text), "head": text[:400]}


def gaia_id(source_id: str) -> dict:
    query = (
        "SELECT source_id, ra, dec, phot_g_mean_mag, ruwe, parallax "
        f"FROM gaiadr3.gaia_source WHERE source_id = {source_id}"
    )
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": query}
    ).encode()
    dest = CACHE / "gaia" / f"{source_id}.json"
    status, text = fetch(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        dest,
        timeout=50,
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    return {"source_id": source_id, "status": status, "head": text[:500]}


def main() -> None:
    report = {"exofop": [], "tic": [], "vsx_b": [], "gaia_eb": [], "prsa": [], "kostov": []}
    for tic in TICS:
        rec = exofop(tic)
        report["exofop"].append(rec)
        print("exofop", tic, rec.get("status"))
        time.sleep(0.2)
    # TIC catalogue
    for tic in TICS:
        rec = vizier("IV/39/tic82", "TIC", str(tic), CACHE / "tic" / f"{tic}.tsv")
        report["tic"].append({k: v for k, v in rec.items() if k != "text"})
        print("tic", tic, rec.get("ok"), rec["tries"][0]["status"] if rec["tries"] else None)
        time.sleep(0.25)
    (CACHE / "lookup_partial.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    # VSX by ExoFOP coords
    for rec in report["exofop"]:
        js = rec.get("json") or {}
        params = (js.get("ticid_params") or [{}])[0]
        ra = params.get("ra_deg_j2015.5")
        dec = params.get("dec_deg_j2015.5")
        if ra is None:
            continue
        vsx = vsx_coord(float(ra), float(str(dec).replace("+", "")), str(rec["tic"]))
        print("vsx", rec["tic"], vsx["status"], vsx["len"])
        time.sleep(0.4)

    # Gaia EB and VSX VizieR by Gaia id when available
    for rec in report["exofop"]:
        js = rec.get("json") or {}
        gaia = (js.get("summary") or {}).get("GaiaDR3")
        if not gaia:
            continue
        g = gaia_id(str(gaia))
        print("gaia", rec["tic"], g["status"])
        eb = vizier("I/358/veb", "Source", str(gaia), CACHE / "gaia_eb" / f"{rec['tic']}.tsv")
        vsx = vizier("B/vsx/vsx", "GaiaDR3", str(gaia), CACHE / "vsx_vizier" / f"{rec['tic']}.tsv")
        print("  veb", eb.get("ok"), "vsx", vsx.get("ok"))
        time.sleep(0.25)

    extra_gaia = ["1149198218934709632", "4761540214820969216", "2213047255786256000"]
    for gid in extra_gaia:
        print("gaia extra", gid, gaia_id(gid)["status"])
        vizier("I/358/veb", "Source", gid, CACHE / "gaia_eb" / f"{gid}.tsv")
        vizier("B/vsx/vsx", "GaiaDR3", gid, CACHE / "vsx_vizier" / f"{gid}.tsv")

    for tic in TICS:
        vizier("J/ApJS/258/16/eb", "TIC", str(tic), CACHE / "prsa" / f"{tic}.tsv")
        vizier("J/ApJS/279/50/catalog", "TIC", str(tic), CACHE / "kostov" / f"{tic}.tsv")
        print("catalogs", tic)

    (CACHE / "lookup_done.json").write_text(json.dumps({"tics": TICS, "n_exofop": len(report["exofop"])}, indent=2), encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main()
