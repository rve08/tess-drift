"""Gaia DR3/DR4 TAP for shortlist2. Short timeouts. Writes cache/round5/gaia.json."""
from __future__ import annotations

import json
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "round5"
CACHE.mkdir(parents=True, exist_ok=True)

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
# extra DR2/DR4 ids noted earlier
EXTRA = [5288509401840954496, 572053398603065728]

SESSION = requests.Session()
SESSION.headers["User-Agent"] = "tess-drift-grok-round5/1.0"


def tap(url, query, timeout=25):
    try:
        r = SESSION.post(
            url,
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": query},
            timeout=timeout,
        )
        if r.status_code != 200:
            return {"error": f"HTTP {r.status_code}", "text": r.text[:500]}
        try:
            return r.json()
        except Exception:
            return {"raw": r.text[:3000]}
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}"}


def main():
    ids = ",".join(str(v) for v in list(GAIA.values()) + EXTRA)
    out = {}
    esa = "https://gea.esac.esa.int/tap-server/tap/sync"
    ari = "https://gaia.ari.uni-heidelberg.de/tap/sync"

    print("DR3 source ESA", flush=True)
    out["dr3_source"] = tap(
        esa,
        "SELECT source_id, ra, dec, parallax, phot_g_mean_mag, bp_rp, ruwe, "
        "ipd_frac_multi_peak, ipd_gof_harmonic_amplitude, non_single_star, "
        "radial_velocity, radial_velocity_error, teff_gspphot "
        f"FROM gaiadr3.gaia_source WHERE source_id IN ({ids})",
    )
    print("DR3 NSS ESA", flush=True)
    out["dr3_nss"] = tap(
        esa,
        "SELECT source_id, nss_solution_type, period, eccentricity, significance "
        f"FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({ids})",
    )
    out["dr3_acc"] = tap(
        esa,
        "SELECT source_id, solution_type FROM gaiadr3.nss_acceleration_astro "
        f"WHERE source_id IN ({ids})",
    )

    print("DR4 ARI NSS", flush=True)
    out["dr4_nss_ari"] = tap(
        ari,
        "SELECT source_id, nss_solution_type, period, period_error, eccentricity, significance "
        f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids})",
        timeout=30,
    )
    print("DR4 ARI acc", flush=True)
    out["dr4_acc_ari"] = tap(
        ari,
        "SELECT source_id, solution_type, significance FROM gaiadr4.nss_acceleration_astro "
        f"WHERE source_id IN ({ids})",
        timeout=30,
    )
    print("DR4 ARI source", flush=True)
    out["dr4_source_ari"] = tap(
        ari,
        "SELECT source_id, ruwe, ipd_frac_multi_peak, non_single_star, radial_velocity "
        f"FROM gaiadr4.gaia_source WHERE source_id IN ({ids})",
        timeout=30,
    )

    print("DR4 ESA NSS", flush=True)
    out["dr4_nss_esa"] = tap(
        esa,
        "SELECT source_id, nss_solution_type, period, period_error, eccentricity, significance "
        f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids})",
        timeout=30,
    )

    (CACHE / "gaia.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("wrote gaia.json", flush=True)
    for k, v in out.items():
        if isinstance(v, dict) and "error" in v:
            print(k, v["error"])
        elif isinstance(v, dict) and "data" in v:
            print(k, "rows", len(v["data"]))
        else:
            print(k, type(v), str(v)[:120])


if __name__ == "__main__":
    main()
