import requests,time,pathlib
for attempt in range(4):
    try:
        r=requests.get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx&-out=Name,Type,Period,RAJ2000,DEJ2000",timeout=180)
        print(attempt,r.status_code,len(r.content),r.text[:200].encode("ascii","replace").decode().replace("\n"," "),flush=True)
        if len(r.content)>10000:
            pathlib.Path("cache/odd_eclipses/lit/vsx_all.tsv").write_bytes(r.content); break
    except Exception as e: print("err",repr(e)[:120])
    time.sleep(10)
