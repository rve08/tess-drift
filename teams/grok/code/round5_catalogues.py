"""Catalogue lookups for Round 5. Writes cache/round5/*.json."""
from __future__ import annotations

import json
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "round5"
CACHE.mkdir(parents=True, exist_ok=True)

# Gaia DR3 ids from ExoFOP pages fetched this round
GAIA = {
    32000625: 4642053155197039104,
    396486931: 572053398600959872,
    33834253: 4653416302929032960,
    335265326: 2203102516722685184,
    55652785: 4665190388836439040,
    165310952: 2137780359106512640,
    268404844: 2303364679941284224,
    270204401: 6383172599951113088,
    387901176: 2269988420365978112,
    198076334: 4681673648683533568,
    349835367: 5288509406139941888,
    33862174: 4627523418274306176,
    167304040: 5280249737354083200,
    236714379: 1642755240451485312,
    160472514: 1696341077798417408,
    278861826: 5484778171633161088,
}

SESSION = requests.Session()
SESSION.headers["User-Agent"] = "tess-drift-grok-round5/1.0"


def tap(url, query, timeout=45):
    last = None
    for i in range(3):
        try:
            r = SESSION.post(
                url,
                data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": query},
                timeout=timeout,
            )
            if r.status_code == 200:
                try:
                    return r.json()
                except Exception:
                    return {"raw": r.text[:4000]}
            last = f"HTTP {r.status_code} {r.text[:200]}"
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
        time.sleep(1.2 * (i + 1))
    return {"error": last}


def simbad_tap(query, timeout=40):
    last = None
    url = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
    for i in range(3):
        try:
            r = SESSION.post(
                url,
                data={"request": "doQuery", "lang": "adql", "format": "json", "query": query},
                timeout=timeout,
            )
            if r.status_code == 200:
                try:
                    return r.json()
                except Exception:
                    return {"raw": r.text[:4000]}
            last = f"HTTP {r.status_code} {r.text[:200]}"
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
        time.sleep(1.2 * (i + 1))
    return {"error": last}


def main():
    ids = ",".join(str(v) for v in GAIA.values())
    out = {}

    print("Gaia DR3 gaia_source", flush=True)
    out["dr3_source"] = tap(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        "SELECT source_id, ra, dec, parallax, phot_g_mean_mag, bp_rp, ruwe, "
        "ipd_frac_multi_peak, ipd_gof_harmonic_amplitude, non_single_star, "
        "radial_velocity, radial_velocity_error, teff_gspphot, logg_gspphot "
        f"FROM gaiadr3.gaia_source WHERE source_id IN ({ids})",
    )

    print("Gaia DR3 NSS", flush=True)
    out["dr3_nss"] = tap(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        "SELECT source_id, nss_solution_type, period, eccentricity "
        f"FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({ids})",
    )
    out["dr3_acc"] = tap(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        f"SELECT source_id, solution_type FROM gaiadr3.nss_acceleration_astro WHERE source_id IN ({ids})",
    )
    out["dr3_eb"] = tap(
        "https://gea.esac.esa.int/tap-server/tap/sync",
        "SELECT source_id, frequency, model_type FROM gaiadr3.vari_eclipsing_binary "
        f"WHERE source_id IN ({ids})",
    )

    print("Gaia DR4 NSS Heidelberg", flush=True)
    out["dr4_nss"] = tap(
        "https://gaia.ari.uni-heidelberg.de/tap/sync",
        "SELECT source_id, solution_type, period, period_error, eccentricity, significance "
        f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids})",
        timeout=60,
    )
    out["dr4_acc"] = tap(
        "https://gaia.ari.uni-heidelberg.de/tap/sync",
        "SELECT source_id, solution_type, significance FROM gaiadr4.nss_acceleration_astro "
        f"WHERE source_id IN ({ids})",
        timeout=60,
    )
    out["dr4_source"] = tap(
        "https://gaia.ari.uni-heidelberg.de/tap/sync",
        "SELECT source_id, ruwe, ipd_frac_multi_peak, non_single_star "
        f"FROM gaiadr4.gaia_source WHERE source_id IN ({ids})",
        timeout=60,
    )

    print("SIMBAD Harvard TAP", flush=True)
    simbad = {}
    for tic, gid in GAIA.items():
        q_ids = (
            "SELECT b.main_id, i.id FROM ident AS i "
            "JOIN ident AS i2 ON i.oidref = i2.oidref "
            "JOIN basic AS b ON b.oid = i.oidref "
            f"WHERE i2.id = 'TIC {tic}'"
        )
        q_refs = (
            "SELECT r.bibcode, r.title FROM ident AS i "
            "JOIN has_ref AS h ON h.oidref = i.oidref "
            "JOIN ref AS r ON r.oidbib = h.oidbibref "
            f"WHERE i.id = 'TIC {tic}'"
        )
        print(" SIMBAD", tic, flush=True)
        simbad[str(tic)] = {"ids": simbad_tap(q_ids), "refs": simbad_tap(q_refs)}
        time.sleep(0.3)
    out["simbad"] = simbad

    print("VizieR VSX", flush=True)
    vsx = {}
    for tic, gid in GAIA.items():
        q = (
            "SELECT Name, Type, Period, RAJ2000, DEJ2000 FROM \"B/vsx/vsx\" "
            f"WHERE RAJ2000 BETWEEN 0 AND 360 AND 1=CONTAINS(POINT('ICRS', RAJ2000, DEJ2000), "
            f"CIRCLE('ICRS', (SELECT ra FROM gaiadr3.gaia_source WHERE source_id={gid}), "
            f"(SELECT dec FROM gaiadr3.gaia_source WHERE source_id={gid}), 0.01))"
        )
        # simpler: query by Gaia id if present; fallback later
        vsx[str(tic)] = tap(
            "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync",
            f"SELECT * FROM \"B/vsx/vsx\" WHERE \"Gaia\" = {gid} OR \"GAIADR3\" = {gid}",
            timeout=30,
        )
        time.sleep(0.2)
    out["vsx"] = vsx

    (CACHE / "catalogues.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("wrote", CACHE / "catalogues.json")


if __name__ == "__main__":
    main()
