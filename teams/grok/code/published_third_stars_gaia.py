"""Match sample stars to Gaia DR4/DR3 and read NSS outer periods."""
from __future__ import annotations

import csv
import json
import math
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "published_third_stars" / "gaia"
CACHE.mkdir(parents=True, exist_ok=True)
POS = ROOT / "cache" / "published_third_stars" / "positions.csv"
SAMPLE = ROOT / "published_third_stars.csv"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
MATCH_OUT = ROOT / "cache" / "published_third_stars" / "gaia_matches.csv"


def tap(sql: str, dest: Path) -> dict | None:
    if dest.exists() and dest.read_text(encoding="utf-8", errors="replace").startswith("{"):
        return json.loads(dest.read_text(encoding="utf-8"))
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql}
    ).encode()
    last = None
    for attempt in range(6):
        try:
            req = urllib.request.Request(TAP, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=90) as resp:
                dest.write_bytes(resp.read())
            return json.loads(dest.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(2 + attempt * 2)
    dest.write_text(type(last).__name__ + ": " + str(last), encoding="utf-8")
    return None


def rows_of(payload: dict | None) -> list[dict]:
    if not payload:
        return []
    meta = [m["name"] for m in payload.get("metadata") or []]
    out = []
    for row in payload.get("data") or []:
        out.append({meta[i]: row[i] for i in range(min(len(meta), len(row)))})
    return out


def sep_arcsec(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    dra = (ra1 - ra2) * math.cos(math.radians(0.5 * (dec1 + dec2)))
    ddec = dec1 - dec2
    return 3600.0 * math.hypot(dra, ddec)


def cone_sql(release: str, batch: list[dict[str, str]]) -> str:
    parts = []
    for rec in batch:
        parts.append(
            "1=CONTAINS(POINT('ICRS', ra, dec), "
            f"CIRCLE('ICRS', {rec['ra']}, {rec['dec']}, 0.000555556))"
        )
    where = " OR ".join(parts)
    return (
        f"SELECT source_id, ra, dec, phot_g_mean_mag FROM {release}.gaia_source "
        f"WHERE {where}"
    )


def choose(cands: list[dict], rec: dict[str, str]) -> tuple[dict | None, str]:
    ra = float(rec["ra"])
    dec = float(rec["dec"])
    near = []
    for cand in cands:
        sep = sep_arcsec(ra, dec, float(cand["ra"]), float(cand["dec"]))
        if sep <= 2.0:
            item = dict(cand)
            item["sep"] = sep
            near.append(item)
    if not near:
        return None, "no Gaia source within 2 arcsec"
    mag = rec.get("paper_mag") or rec.get("g_paper") or ""
    kind = rec.get("mag_kind") or ("G" if rec.get("g_paper") else "")
    if mag and kind in {"G", "V", "Kp"}:
        try:
            target = float(mag)
        except ValueError:
            target = None
        if target is not None:
            fit = [
                c
                for c in near
                if c.get("phot_g_mean_mag") is not None
                and abs(float(c["phot_g_mean_mag"]) - target) <= 1.5
            ]
            if len(fit) == 1:
                return fit[0], f"brightness fit {kind}"
            if len(fit) > 1:
                fit.sort(key=lambda c: c["sep"])
                return fit[0], f"several brightness fits; nearest kept {kind}"
            if len(near) == 1:
                return None, f"brightness does not fit {kind} {target} vs G {near[0].get('phot_g_mean_mag')}"
            return None, "two Gaia sources within 2 arcsec and brightness cannot choose"
    near.sort(key=lambda c: c["sep"])
    if len(near) > 1:
        return None, "two Gaia sources within 2 arcsec and brightness unchecked"
    return near[0], "brightness unchecked"


def nss_sql(release: str, ids: list[str]) -> str:
    idlist = ",".join(ids)
    if release == "gaiadr3":
        return (
            "SELECT source_id, nss_solution_type AS solution_type, period, period_error "
            f"FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({idlist})"
        )
    return (
        "SELECT source_id, solution_type, period, period_error "
        f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({idlist})"
    )


def main() -> None:
    with POS.open(encoding="utf-8", newline="") as fh:
        positions = [r for r in csv.DictReader(fh) if r.get("ra") and not r.get("fail")]
    print("positions", len(positions), flush=True)

    matches: list[dict[str, str]] = []
    batches = [positions[i : i + 3] for i in range(0, len(positions), 3)]

    def do_cone(idx_batch):
        idx, batch = idx_batch
        payload = tap(cone_sql("gaiadr4", batch), CACHE / f"dr4_cone_{idx:04d}.json")
        return idx, batch, rows_of(payload), payload is None

    done = 0
    cone_rows: dict[int, tuple[list[dict[str, str]], list[dict], bool]] = {}
    with ThreadPoolExecutor(max_workers=2) as pool:
        futs = [pool.submit(do_cone, item) for item in enumerate(batches)]
        for fut in as_completed(futs):
            idx, batch, found, failed = fut.result()
            cone_rows[idx] = (batch, found, failed)
            done += 1
            if done % 20 == 0 or done == len(batches):
                print("dr4 cone", done, "/", len(batches), flush=True)

    for idx in range(len(batches)):
        batch, found, failed = cone_rows[idx]
        for rec in batch:
            out = {
                "star": rec["star"],
                "ra": rec["ra"],
                "dec": rec["dec"],
                "paper_mag": rec.get("paper_mag", ""),
                "mag_kind": rec.get("mag_kind", ""),
            }
            if failed:
                out["fail"] = "Gaia DR4 cone TAP failed"
                matches.append(out)
                continue
            chosen, why = choose(found, rec)
            if chosen is None:
                out["fail"] = why
                matches.append(out)
                continue
            out.update(
                {
                    "gaia_dr4": str(chosen["source_id"]),
                    "sep_arcsec": f"{chosen['sep']:.4f}",
                    "g_mag": "" if chosen.get("phot_g_mean_mag") is None else str(chosen["phot_g_mean_mag"]),
                    "match_note": why,
                }
            )
            matches.append(out)

    # DR3 cone for the same positions, needed to say first-time confirmation.
    def do_cone3(idx_batch):
        idx, batch = idx_batch
        payload = tap(cone_sql("gaiadr3", batch), CACHE / f"dr3_cone_{idx:04d}.json")
        return idx, batch, rows_of(payload), payload is None

    done = 0
    cone3: dict[int, tuple[list[dict[str, str]], list[dict], bool]] = {}
    with ThreadPoolExecutor(max_workers=2) as pool:
        futs = [pool.submit(do_cone3, item) for item in enumerate(batches)]
        for fut in as_completed(futs):
            idx, batch, found, failed = fut.result()
            cone3[idx] = (batch, found, failed)
            done += 1
            if done % 20 == 0 or done == len(batches):
                print("dr3 cone", done, "/", len(batches), flush=True)

    dr3_id = {}
    for idx in range(len(batches)):
        batch, found, failed = cone3[idx]
        for rec in batch:
            if failed:
                continue
            chosen, _why = choose(found, rec)
            if chosen is not None:
                dr3_id[rec["star"]] = str(chosen["source_id"])

    dr4_ids = [m["gaia_dr4"] for m in matches if m.get("gaia_dr4")]
    dr3_ids = [dr3_id[m["star"]] for m in matches if m["star"] in dr3_id]

    def fetch_nss(release: str, ids: list[str], prefix: str) -> dict[str, list[dict]]:
        out: dict[str, list[dict]] = {}
        chunks = [ids[i : i + 3] for i in range(0, len(ids), 3)]

        def one(item):
            idx, chunk = item
            payload = tap(nss_sql(release, chunk), CACHE / f"{prefix}_{idx:04d}.json")
            return rows_of(payload)

        done_n = 0
        with ThreadPoolExecutor(max_workers=2) as pool:
            futs = [pool.submit(one, item) for item in enumerate(chunks)]
            for fut in as_completed(futs):
                for row in fut.result():
                    out.setdefault(str(row["source_id"]), []).append(row)
                done_n += 1
                if done_n % 20 == 0 or done_n == len(chunks):
                    print(prefix, done_n, "/", len(chunks), flush=True)
        return out

    nss4 = fetch_nss("gaiadr4", dr4_ids, "dr4_nss")
    nss3 = fetch_nss("gaiadr3", dr3_ids, "dr3_nss")

    with SAMPLE.open(encoding="utf-8", newline="") as fh:
        sample = {r["star"]: r for r in csv.DictReader(fh)}

    fields = [
        "star",
        "gaia_dr4",
        "sep_arcsec",
        "g_mag",
        "match_note",
        "fail",
        "nss4",
        "nss3",
        "dr3_id",
    ]
    with MATCH_OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for rec in matches:
            rec = dict(rec)
            rec["dr3_id"] = dr3_id.get(rec["star"], "")
            rec["nss4"] = json.dumps(nss4.get(rec.get("gaia_dr4", ""), []))
            rec["nss3"] = json.dumps(nss3.get(rec.get("dr3_id", ""), []))
            writer.writerow({k: rec.get(k, "") for k in fields})
    print("DONE gaia", len(matches), "matched", sum(1 for m in matches if m.get("gaia_dr4")), flush=True)


if __name__ == "__main__":
    main()
