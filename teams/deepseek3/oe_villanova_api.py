import requests,re
t=requests.get("https://tessebs.villanova.edu/",timeout=60).text
for pat in ["api","json","fetch","ajax","xml","datatables","search_results","page="]:
    ms=[m.start() for m in re.finditer(pat,t,flags=re.I)]
    print(pat,len(ms));
    for st in ms[:5]: print("  ",t[max(0,st-120):st+160].replace("\n"," ")[:280])
