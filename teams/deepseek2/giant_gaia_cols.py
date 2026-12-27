import requests
T = "https://gea.esac.esa.int/tap-server/tap/sync"


def q(sql):
    r = requests.post(T, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql}, timeout=180)
    return r.text


for tab in ["gaiadr4.gaia_source", "gaiadr4.ap_chem", "gaiadr4.ap_class", "gaiadr4.ap_hot",
            "gaiadr4.ap_rvs", "gaiadr4.ap_xp", "gaiadr4.vari_long_period_variable",
            "gaiadr4.nss_masses", "gaiadr4.vari_summary"]:
    txt = q("SELECT column_name FROM TAP_SCHEMA.columns WHERE table_name = '%s'" % tab)
    cols = [x.strip() for x in txt.splitlines()[1:] if x and not x.startswith("<")]
    key = [c for c in cols if any(k in c.lower() for k in ("teff", "logg", "rad", "lum", "dist", "extin", "mh", "period", "amp", "mag", "rv", "mass", "epoch", "var"))]
    print("\n==", tab, len(cols), "columns; selected:")
    print(", ".join(key[:120]))
