import pathlib,re
for tic in ["285339013","468997317"]:
    t=pathlib.Path(f"cache/odd_eclipses/tesseb_pages/{tic}.html").read_text(encoding="utf-8",errors="replace")
    print(tic, re.findall(r'href="([^"]*\.fits[^"]*)"',t)[:10])
    print([m for m in re.findall(r'href="([^"]+)"',t) if "lc_data" in m or "fits" in m.lower()][:10])
