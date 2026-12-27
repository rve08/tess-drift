import requests,json
T=[("441738417",259.09050,74.10991),("170185718",298.06383,37.00159),("387107961",283.90921,-62.48080),("176615103",87.54028,-0.61168),("187261476",72.66405,40.85792),("430002604",323.64904,58.86047),("431878376",120.20292,-19.55985)]
for tic,ra,dec in T:
    r=requests.get("https://mast.stsci.edu/tesscut/api/v0.1/sector",params={"ra":ra,"dec":dec},timeout=120)
    try: secs=sorted(int(x["sector"]) for x in r.json()["results"])
    except Exception as e: secs=repr(e)
    print(tic,secs)
