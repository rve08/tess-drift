"""Catalogue and name lookups for the novelty sweep. Records only returned rows."""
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
    165310952,
    358018610,
    350622185,
    298264838,
    177118376,
    55746262,
    26542657,
    102929927,
    280321964,
    141685465,
    260502102,
    373915220,
    32000625,
    377278259,
    289722957,  # AK Dra from Mkrtichian table
    159298033,  # TY UMi from Mkrtichian table
]

GAIA_IDS = [
    "1149198218934709632",
    "4761540214820969216",
    "2213047255786256000",
]


def fetch(url: str, dest: Path, timeout: int = 50, data: bytes | None = None, headers: dict | None = None):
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
            dest.write_text(f"HTTP {exc.code}\n{body[:6000]}", encoding="utf-8")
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


def tic_vizier(tic: int) -> dict:
    urls = [
        (
            "cds",
            "http://vizier.cds.unistra.fr/viz-bin/asu-tsv?"
            + urllib.parse.urlencode(
                {
                    "-source": "IV/39/tic82",
                    "TIC": str(tic),
                    "-out": "TIC,GAIA,RAJ2000,DEJ2000,TWOMASS,TYC,UCAC4,HIP,KIC,Bmag,Vmag,Tmag,plx",
                    "-out.max": "5",
                }
            ),
        ),
        (
            "cfa",
            "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?"
            + urllib.parse.urlencode(
                {
                    "-source": "IV/39/tic82",
                    "TIC": str(tic),
                    "-out": "TIC,GAIA,RAJ2000,DEJ2000,TWOMASS,TYC,UCAC4,HIP,KIC,Bmag,Vmag,Tmag,plx",
                    "-out.max": "5",
                }
            ),
        ),
    ]
    out = {"tic": tic, "tries": []}
    for name, url in urls:
        dest = CACHE / "tic" / f"{tic}_{name}.tsv"
        status, text = fetch(url, dest, timeout=40)
        out["tries"].append({"name": name, "status": status, "head": text[:400]})
        if status == 200 and "TIC" in text and "Too many requests" not in text:
            out["ok"] = name
            out["tsv"] = text
            break
        time.sleep(0.4)
    return out


def gaia_cone(source_id: str) -> dict:
    query = (
        "SELECT TOP 5 source_id, ra, dec, phot_g_mean_mag, ruwe, parallax "
        f"FROM gaiadr3.gaia_source WHERE source_id = {source_id}"
    )
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": query}
    ).encode()
    dest = CACHE / "gaia" / f"{source_id}.json"
    status, text = fetch(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        dest,
        timeout=60,
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    return {"source_id": source_id, "status": status, "text": text[:2000]}


def vsx(ident: str) -> dict:
    url = "https://www.aavso.org/vsx/index.php?" + urllib.parse.urlencode(
        {"view": "api.object", "ident": ident, "format": "json"}
    )
    safe = "".join(ch if ch.isalnum() else "_" for ch in ident)[:60]
    dest = CACHE / "vsx" / f"{safe}.json"
    status, text = fetch(url, dest, timeout=40)
    return {"ident": ident, "status": status, "head": text[:800]}


def simbad_ascii(ident: str) -> dict:
    urls = [
        "http://simbad.harvard.edu/simbad/sim-id?"
        + urllib.parse.urlencode({"Ident": ident, "output.format": "ASCII"}),
        "https://simbad.cds.unistra.fr/simbad/sim-id?"
        + urllib.parse.urlencode({"Ident": ident, "output.format": "ASCII"}),
        "http://simbad.u-strasbg.fr/simbad/sim-id?"
        + urllib.parse.urlencode({"Ident": ident, "output.format": "ASCII"}),
    ]
    safe = "".join(ch if ch.isalnum() else "_" for ch in ident)[:60]
    out = {"ident": ident, "tries": []}
    for i, url in enumerate(urls):
        dest = CACHE / "simbad" / f"{safe}_{i}.txt"
        status, text = fetch(url, dest, timeout=35)
        out["tries"].append({"url": url.split("?")[0], "status": status, "head": text[:300]})
        if status == 200 and ("Identifier" in text or "Object" in text or "Coord" in text or "main_id" in text.lower() or "Gaia" in text):
            out["ok"] = url.split("?")[0]
            out["text"] = text
            break
        time.sleep(0.3)
    return out


def kostov_vizier(tic: int) -> dict:
    url = "http://vizier.cds.unistra.fr/viz-bin/asu-tsv?" + urllib.parse.urlencode(
        {"-source": "J/ApJS/279/50", "TIC": str(tic), "-out.max": "5"}
    )
    dest = CACHE / "kostov" / f"{tic}.tsv"
    status, text = fetch(url, dest, timeout=40)
    return {"tic": tic, "status": status, "head": text[:500]}


def prsa_vizier(tic: int) -> dict:
    url = "http://vizier.cds.unistra.fr/viz-bin/asu-tsv?" + urllib.parse.urlencode(
        {"-source": "J/ApJS/258/16", "TIC": str(tic), "-out.max": "5"}
    )
    dest = CACHE / "prsa" / f"{tic}.tsv"
    status, text = fetch(url, dest, timeout=40)
    return {"tic": tic, "status": status, "head": text[:500]}


def main() -> None:
    report = {"tic": [], "gaia": [], "vsx": [], "simbad": [], "kostov": [], "prsa": [], "probes": {}}
    # probes
    report["probes"]["simbad_v548"] = {
        k: v for k, v in simbad_ascii("V* V548 Cyg").items() if k != "text"
    }
    if "text" in simbad_ascii.__defaults__ or True:
        s = simbad_ascii("V548 Cyg")
        report["probes"]["simbad_v548_plain"] = {k: v for k, v in s.items() if k != "text"}
        if s.get("text"):
            (CACHE / "simbad" / "V548_Cyg_ok.txt").write_text(s["text"], encoding="utf-8")
    report["probes"]["vsx_v548"] = vsx("V548 Cyg")
    report["probes"]["tic_v548"] = {k: v for k, v in tic_vizier(165310952).items() if k != "tsv"}
    t = tic_vizier(165310952)
    if t.get("tsv"):
        (CACHE / "tic" / "165310952_ok.tsv").write_text(t["tsv"], encoding="utf-8")
    report["probes"]["kostov_26542657"] = kostov_vizier(26542657)
    report["probes"]["prsa_350622185"] = prsa_vizier(350622185)
    (CACHE / "catalog_probe.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report["probes"], indent=2)[:5000])


if __name__ == "__main__":
    main()
