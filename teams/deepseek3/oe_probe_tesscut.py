import requests, json
for u in ["https://mast.stsci.edu/tesscut/api/v0.1/openapi.json", "https://mast.stsci.edu/tesscut/openapi.json"]:
    r = requests.get(u, timeout=60); print(u, r.status_code, len(r.content))
    if r.status_code == 200:
        j = r.json(); print(list(j.get('paths', {}).keys())[:20])
        for p in j.get('paths', {}):
            if 'astrocut' in p:
                print(p, json.dumps(j['paths'][p], indent=1)[:3000])
