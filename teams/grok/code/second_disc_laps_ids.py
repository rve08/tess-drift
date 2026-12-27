"""Extract identifiers and nearest catalogue rows. Short stdout."""
from __future__ import annotations

import json
import math
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "second_disc_laps"
TICS = ["458740670", "271186951", "414475823", "466187603", "29046597"]
RA0, DEC0 = 9.490718, 60.373201
GID = "427087807010098048"


def angsep_arcsec(ra1, dec1, ra2, dec2) -> float:
    dra = (ra1 - ra2) * math.cos(math.radians((dec1 + dec2) / 2.0))
    ddec = dec1 - dec2
    return 3600.0 * math.hypot(dra, ddec)


def tsv(path: Path):
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = [ln for ln in text.splitlines() if ln and not ln.startswith("#")]
    header = None
    rows = []
    for ln in lines:
        if ln.startswith("---") or set(ln) <= {"-", "\t", " "}:
            continue
        cols = ln.split("\t")
        if header is None:
            header = cols
            continue
        rows.append(dict(zip(header, cols)))
    return header or [], rows


def main() -> None:
    for tic in TICS:
        rec = json.loads((CACHE / "exofop" / f"tic{tic}.json").read_text(encoding="utf-8"))
        bi = rec.get("basic_info") or {}
        co = rec.get("coordinates") or {}
        print("TIC", tic)
        for k in (
            "tic_id",
            "star_name",
            "twomass_id",
            "gaia_id",
            "gaia_dr2_id",
            "gaia_dr3_id",
            "tess_mag",
            "ra",
            "dec",
        ):
            if k in bi:
                print(" ", k, bi.get(k))
        if co:
            print("  coord", {k: co.get(k) for k in list(co)[:8]})
        mags = rec.get("magnitudes") or {}
        if isinstance(mags, dict):
            print("  magkeys", list(mags)[:8])

    print("--- TIC cone nearest to disc ---")
    _, rows = tsv(CACHE / "vizier" / "disc_tic.tsv")
    scored = []
    for row in rows:
        try:
            ra = float(row.get("RAJ2000") or row.get("_RAJ2000") or "nan")
            dec = float(row.get("DEJ2000") or row.get("_DEJ2000") or "nan")
        except ValueError:
            continue
        sep = angsep_arcsec(ra, dec, RA0, DEC0)
        scored.append((sep, row.get("TIC"), row.get("GAIA"), row.get("2MASS"), row.get("TYC")))
    for item in sorted(scored)[:6]:
        print(" ", round(item[0], 2), "arcsec", item[1:])

    print("--- IPHAS nearest ---")
    _, rows = tsv(CACHE / "vizier" / "disc_iphas.tsv")
    scored = []
    for row in rows:
        try:
            ra = float(row.get("RAJ2000"))
            dec = float(row.get("DEJ2000"))
        except (TypeError, ValueError):
            continue
        sep = angsep_arcsec(ra, dec, RA0, DEC0)
        scored.append((sep, row.get("IPHAS"), row.get("r"), row.get("ha"), row.get("i")))
    for item in sorted(scored)[:6]:
        print(" ", round(item[0], 2), "arcsec", item[1:])

    print("--- VSX rows ---")
    _, rows = tsv(CACHE / "vizier" / "disc_vsx.tsv")
    for row in rows:
        print(
            " ",
            row.get("Name"),
            row.get("Type"),
            row.get("Period"),
            row.get("RAJ2000"),
            row.get("DEJ2000"),
            "sep",
            round(
                angsep_arcsec(float(row["RAJ2000"]), float(row["DEJ2000"]), RA0, DEC0),
                2,
            )
            if row.get("RAJ2000")
            else None,
        )

    print("--- ASAS-SN row keys ---")
    _, rows = tsv(CACHE / "vizier" / "disc_asassn.tsv")
    for row in rows:
        keep = {
            k: row.get(k)
            for k in row
            if k
            in {
                "ASASSN-V",
                "Per",
                "Type",
                "TIC",
                "Gaia",
                "2MASS",
                "Vmag",
                "Amp",
                "OtherName",
                "Name",
            }
            or "name" in k.lower()
            or k in {"ASASSN-V", "Per", "Type"}
        }
        print(" ", keep)

    print("--- ZTF row ---")
    _, rows = tsv(CACHE / "vizier" / "disc_ztf_chen.tsv")
    for row in rows:
        print(" ", {k: row.get(k) for k in ("ID", "Per", "Type", "gmag", "rmag", "Per-g", "Per-r")})

    print("--- ATLAS row ---")
    _, rows = tsv(CACHE / "vizier" / "disc_atlas.tsv")
    for row in rows:
        print(
            " ",
            {
                k: row.get(k)
                for k in (
                    "ATOID",
                    "Class",
                    "fp-period",
                    "fp-lngfitper",
                    "RAJ2000",
                    "DEJ2000",
                )
            },
        )


if __name__ == "__main__":
    main()
