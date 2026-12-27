import pandas as pd, json, os
checks=[
("teams/claude/shared/numbers_in_multiple_star_papers.csv","5351508845458845056"),
("teams/grok/cache/long_eclipses/zenodo/25327250/gaia_dr4_compact_triple_candidates_catalog_v2.0.0.csv","5351508845458845056"),
("teams/grok/cache/long_eclipses/zenodo/25327250/gaia_dr4_compact_triple_candidates_catalog_v2.0.0.csv","5854429552816249344"),
("teams/grok/cache/dark/zenodo/doos_catalog.csv","5351508845458845056"),
("teams/grok/cache/dark/zenodo/doos_catalog.csv","5854429552816249344"),
("teams/grok/cache/long_eclipses/zenodo/25597508/ltte_all_fits.csv","405633685146760320"),
("teams/grok/cache/long_eclipses/zenodo/25597508/ltte_all_fits.csv","3140902711618559872"),
("teams/grok/cache/long_eclipses/zenodo/25597508/ltte_all_fits.csv","5854429552816249344"),
("teams/claude/chat3/hunt_2_leads.csv","524013674007632384"),
("teams/claude/chat5/hunt_4_leads.csv","5312673922948554880"),
("teams/deepseek3/right_measure_194.csv","2930030267048939392"),
("teams/deepseek2/gaia_sweep.csv","5854429552816249344"),
]
for f,key in checks:
    if not os.path.exists(f): print("missing",f); continue
    try:
        if f.endswith(".json"):
            print("JSON",f); continue
        d=pd.read_csv(f,dtype=str,nrows=200000)
        cols=[c for c in d.columns if any(k in c.lower() for k in ["source","tic","period","name","id","p"])][:12]
        hit=d[d.apply(lambda r: r.astype(str).str.contains(key).any(),axis=1)]
        print("\n==",f,key,"rows",len(hit),"allcols",len(d.columns)); print("cols:",list(d.columns)[:30]); print(hit.head(2).to_string()[:1800])
    except Exception as e: print("ERR",f,repr(e)[:200])
# JSON search
for f in ["teams/claude/chat2/data/third_star_dips.json","teams/claude/chat2/data/third_star_windows.json"]:
    try:
        s=open(f).read(); print("\nJSON",f,"contains 426452392367351168", "426452392367351168" in s, "contains 256104652", "256104652" in s); print(s[:500])
    except Exception as e: print(e)
