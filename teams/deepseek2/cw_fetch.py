"""66-ds2-a data fetch: MAST TESS products, Gaia photometry, ground photometry.

All raw downloads are cached under teams/deepseek2/cache/contact_weight.
The script is restartable and logs every HTTP request.
"""
from __future__ import annotations
import io, json, pathlib, time
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "contact_weight"
OUT.mkdir(parents=True, exist_ok=True)
LOG = OUT / "requests.log"
TIC = 322159738
GAIA = "270031882460719360"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
S = requests.Session()
S.headers.update({"User-Agent": "tess-drift-deepseek2/1.0 (contact_weight; research)"})

def log(msg):
    s = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as h:
        h.write(s + "\n")

def get(url, *, params=None, dest=None, timeout=(25,240), retries=4, headers=None):
    if dest is not None and pathlib.Path(dest).exists() and pathlib.Path(dest).stat().st_size > 40:
        log(f"cached {dest}")
        return pathlib.Path(dest).read_bytes()
    last = None
    for k in range(retries):
        try:
            r = S.get(url, params=params, timeout=timeout, headers=headers)
            log(f"GET {url} {r.status_code} {len(r.content)} {params if params is not None else ''}")
            if r.status_code == 200 and len(r.content) > 20:
                if dest is not None:
                    pathlib.Path(dest).parent.mkdir(parents=True, exist_ok=True)
                    pathlib.Path(dest).write_bytes(r.content)
                return r.content
            last = f"HTTP {r.status_code} {r.text[:160]}"
        except Exception as exc:
            last = repr(exc)
            log(f"ERR {last[:220]}")
        time.sleep(4 * (k + 1))
    log(f"FAILED {url}: {last}")
    return None

def gaia_query(sql, name):
    dest = OUT / name
    if dest.exists() and dest.stat().st_size > 30:
        log(f"cached {name}")
        return pd.read_csv(dest)
    r = get(TAP, params={"REQUEST":"doQuery", "LANG":"ADQL", "FORMAT":"csv", "QUERY":sql},
            dest=dest, timeout=(30,300))
    if r:
        return pd.read_csv(io.BytesIO(r))
    return None

def main():
    # --- Gaia source astrometry and broad-band photometry
    cols = ("source_id, ra, dec, ra_error, dec_error, parallax, parallax_error, "
            "pmra, pmra_error, pmdec, pmdec_error, phot_g_mean_mag, phot_g_mean_flux, "
            "phot_g_mean_flux_error, phot_bp_mean_mag, phot_bp_mean_flux, phot_bp_mean_flux_error, "
            "phot_rp_mean_mag, phot_rp_mean_flux, phot_rp_mean_flux_error, bp_rp, bp_g, g_rp, "
            "ruwe, phot_bp_rp_excess_factor, ra_dec_corr, ra_parallax_corr, dec_parallax_corr")
    for tab in ("gaiadr4.gaia_source", "gaiadr3.gaia_source"):
        try:
            d = gaia_query(f"SELECT * FROM {tab} WHERE source_id={GAIA}", f"{tab.split('.')[0]}_source.csv")
            if d is not None:
                log(f"{tab}: {d.shape}")
        except Exception as exc:
            log(f"{tab} ERR {exc}")

    # --- TIC basic data (includes 2MASS and maybe WISE identifiers)
    try:
        d = gaia_query(f"SELECT TOP 1 * FROM gaiadr4.gaia_source WHERE source_id={GAIA}", "gaia4_one.csv")
    except Exception:
        pass

    # --- MAST TESS time series through the public API (no auth)
    # query cone around the DR4 coordinates; TIC name is supplied as object name to avoid SkyCoord dep.
    mast = OUT / "mast_products.csv"
    if not mast.exists() or mast.stat().st_size < 100:
        q = {"service":"Mast.Caom.Filtered", "format":"json", "pagesize":2000,
             "params":json.dumps({"columns":"obs_collection,obs_id,target_name,ra,dec,dataproduct_type,provenance_name,sequence_number,dataURL,t_exptime,instrument_name,project",
                                  "filters":[{"paramName":"target_name","values":[str(TIC)]}]})}
        r = get("https://mast.stsci.edu/api/v0/invoke", params=q, dest=mast, timeout=(30,240))
    if mast.exists() and mast.stat().st_size > 100:
        try:
            j = json.loads(mast.read_text())
            rows = j.get("data", [])
            log(f"MAST rows {len(rows)} keys {list(rows[0].keys()) if rows else []}")
            pd.DataFrame(rows).to_csv(OUT / "mast_products_flat.csv", index=False)
        except Exception as exc:
            log(f"MAST parse ERR {exc}")

if __name__ == "__main__":
    main()
