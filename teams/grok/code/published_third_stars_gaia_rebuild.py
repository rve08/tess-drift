"""Retry failed Gaia TAP files and rebuild gaia_matches.csv."""
from __future__ import annotations

import csv
import json
from pathlib import Path

from concurrent.futures import ThreadPoolExecutor, as_completed

from published_third_stars_gaia import (
    CACHE,
    MATCH_OUT,
    POS,
    choose,
    cone_sql,
    nss_sql,
    rows_of,
    tap,
)

EXTRA = {
    "OGLE-BLG-ECL-000065",
    "OGLE-BLG-ECL-000072",
    "OGLE-BLG-ECL-000074",
    "OGLE-BLG-ECL-000106",
}


def retry_failed(prefix: str) -> int:
    n = 0
    for path in sorted(CACHE.glob(f"{prefix}_*.json")):
        text = path.read_text(encoding="utf-8", errors="replace")
        if text.startswith("{"):
            continue
        path.unlink()
        n += 1
    return n


def load_positions() -> list[dict[str, str]]:
    with POS.open(encoding="utf-8", newline="") as fh:
        return [r for r in csv.DictReader(fh) if r.get("ra") and not r.get("fail")]


def cone_rows(release: str, prefix: str, positions: list[dict[str, str]]) -> dict[int, tuple]:
    batches = [positions[i : i + 3] for i in range(0, len(positions), 3)]
    out = {}
    for idx, batch in enumerate(batches):
        payload = tap(cone_sql(release, batch), CACHE / f"{prefix}_{idx:04d}.json")
        out[idx] = (batch, rows_of(payload), payload is None)
        if (idx + 1) % 50 == 0 or idx + 1 == len(batches):
            print(prefix, idx + 1, "/", len(batches), flush=True)
    return out


def nss_by_id(release: str, ids: list[str], prefix: str) -> dict[str, list[dict]]:
    cache_dir = CACHE / f"{prefix}_by_id"
    cache_dir.mkdir(parents=True, exist_ok=True)
    out: dict[str, list[dict]] = {}
    chunks = [ids[i : i + 3] for i in range(0, len(ids), 3)]

    def one(item):
        idx, chunk = item
        dest = cache_dir / f"{idx:04d}.json"
        if dest.exists() and not dest.read_text(encoding="utf-8", errors="replace").startswith("{"):
            dest.unlink()
        payload = tap(nss_sql(release, chunk), dest)
        return rows_of(payload)

    done = 0
    with ThreadPoolExecutor(max_workers=2) as pool:
        futs = [pool.submit(one, item) for item in enumerate(chunks)]
        for fut in as_completed(futs):
            for row in fut.result():
                out.setdefault(str(row["source_id"]), []).append(row)
            done += 1
            if done % 50 == 0 or done == len(chunks):
                print(prefix, done, "/", len(chunks), flush=True)
    return out


def main() -> None:
    print("retry failed files", flush=True)
    for prefix in ("dr4_cone", "dr3_cone", "dr4_nss", "dr3_nss"):
        print(prefix, retry_failed(prefix), flush=True)

    positions = [r for r in load_positions() if r["star"] not in EXTRA]
    print("positions", len(positions), flush=True)
    cone4 = cone_rows("gaiadr4", "dr4_cone", positions)
    cone3 = cone_rows("gaiadr3", "dr3_cone", positions)

    matches = []
    dr3_id = {}
    batches = [positions[i : i + 3] for i in range(0, len(positions), 3)]
    for idx in range(len(batches)):
        batch, found, failed = cone4[idx]
        for rec in batch:
            out = {
                "star": rec["star"],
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
        batch3, found3, failed3 = cone3[idx]
        if failed3:
            continue
        for rec in batch3:
            chosen, _why = choose(found3, rec)
            if chosen is not None:
                dr3_id[rec["star"]] = str(chosen["source_id"])

    dr4_ids = [m["gaia_dr4"] for m in matches if m.get("gaia_dr4")]
    dr3_ids = [dr3_id[m["star"]] for m in matches if m["star"] in dr3_id]
    nss4 = nss_by_id("gaiadr4", dr4_ids, "dr4_nss")
    nss3 = nss_by_id("gaiadr3", dr3_ids, "dr3_nss")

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
    print("DONE rebuild", len(matches), "matched", sum(1 for m in matches if m.get("gaia_dr4")), flush=True)


if __name__ == "__main__":
    main()
