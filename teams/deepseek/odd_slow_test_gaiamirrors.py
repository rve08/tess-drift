import requests, io, time, pandas as pd, sys
sys.path.insert(0, r"teams/deepseek/pylibs_wronglaps")
d = pd.read_csv("teams/deepseek/cache/odd_slow/eligible_pre_tics.csv")
n = pd.read_parquet("teams/deepseek/cache/wrong_laps/nss_in_eb.parquet",
                    columns=["source_id", "period", "ra", "dec"])
sl = n.sort_values(["source_id", "period"]).groupby("source_id").tail(1)
d = d.merge(sl[["source_id", "ra", "dec"]], on="source_id", how="left")
ids = d[d.ra.isna()].source_id.astype("int64").head(5).tolist()
print(ids)
idstr = ",".join(str(x) for x in ids)
tests = [
 ("official-dr4", "https://gea.esac.esa.int/tap-server/tap/sync",
  f"SELECT source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax FROM gaiadr4.gaia_source WHERE source_id IN ({idstr})"),
 ("ari-dr3", "https://gaia.ari.uni-heidelberg.de/tap/sync",
  f"SELECT source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax FROM gaiadr3.gaia_source WHERE source_id IN ({idstr})"),
 ("vizier-dr3", "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync",
  f'SELECT Source,RAJ2000,DEJ2000,Gmag,BP-RP,Plx FROM "I/355/gaiadr3" WHERE Source IN ({idstr})'),
]
for name, url, q in tests:
    t0 = time.time()
    try:
        r = requests.get(url, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
                                      "QUERY": q}, timeout=90)
        print(name, r.status_code, round(time.time() - t0, 1), len(r.text), r.text[:300].replace("\n", " | "))
    except Exception as e:
        print(name, "FAIL", repr(e)[:150], round(time.time() - t0, 1))
