"""Match the four Hajdu stars added after the main Gaia run started."""
from __future__ import annotations

import csv
import json
from pathlib import Path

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

STARS = [
    "OGLE-BLG-ECL-000065",
    "OGLE-BLG-ECL-000072",
    "OGLE-BLG-ECL-000074",
    "OGLE-BLG-ECL-000106",
]


def main() -> None:
    with POS.open(encoding="utf-8", newline="") as fh:
        positions = {r["star"]: r for r in csv.DictReader(fh)}
    batch = [positions[s] for s in STARS[:3]]
    extra = [positions[STARS[3]]]
    found4 = rows_of(tap(cone_sql("gaiadr4", batch), CACHE / "dr4_cone_extra0.json"))
    found4 += rows_of(tap(cone_sql("gaiadr4", extra), CACHE / "dr4_cone_extra1.json"))
    found3 = rows_of(tap(cone_sql("gaiadr3", batch), CACHE / "dr3_cone_extra0.json"))
    found3 += rows_of(tap(cone_sql("gaiadr3", extra), CACHE / "dr3_cone_extra1.json"))

    new_rows = []
    dr4_ids = []
    dr3_ids = []
    dr3_id = {}
    for star in STARS:
        rec = positions[star]
        out = {
            "star": star,
            "paper_mag": rec.get("paper_mag", ""),
            "mag_kind": rec.get("mag_kind", ""),
        }
        chosen, why = choose(found4, rec)
        if chosen is None:
            out["fail"] = why
        else:
            out.update(
                {
                    "gaia_dr4": str(chosen["source_id"]),
                    "sep_arcsec": f"{chosen['sep']:.4f}",
                    "g_mag": "" if chosen.get("phot_g_mean_mag") is None else str(chosen["phot_g_mean_mag"]),
                    "match_note": why,
                }
            )
            dr4_ids.append(str(chosen["source_id"]))
        chosen3, _ = choose(found3, rec)
        if chosen3 is not None:
            dr3_id[star] = str(chosen3["source_id"])
            dr3_ids.append(str(chosen3["source_id"]))
        new_rows.append(out)

    nss4 = {}
    nss3 = {}
    if dr4_ids:
        for i in range(0, len(dr4_ids), 3):
            chunk = dr4_ids[i : i + 3]
            for row in rows_of(tap(nss_sql("gaiadr4", chunk), CACHE / f"dr4_nss_extra{i}.json")):
                nss4.setdefault(str(row["source_id"]), []).append(row)
    if dr3_ids:
        for i in range(0, len(dr3_ids), 3):
            chunk = dr3_ids[i : i + 3]
            for row in rows_of(tap(nss_sql("gaiadr3", chunk), CACHE / f"dr3_nss_extra{i}.json")):
                nss3.setdefault(str(row["source_id"]), []).append(row)

    with MATCH_OUT.open(encoding="utf-8", newline="") as fh:
        existing = list(csv.DictReader(fh))
        fields = list(existing[0].keys()) if existing else [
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
    have = {r["star"] for r in existing}
    for rec in new_rows:
        if rec["star"] in have:
            continue
        rec["dr3_id"] = dr3_id.get(rec["star"], "")
        rec["nss4"] = json.dumps(nss4.get(rec.get("gaia_dr4", ""), []))
        rec["nss3"] = json.dumps(nss3.get(rec.get("dr3_id", ""), []))
        existing.append(rec)
    with MATCH_OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows({k: rec.get(k, "") for k in fields} for rec in existing)
    print("added", [r["star"] for r in new_rows], flush=True)


if __name__ == "__main__":
    main()
