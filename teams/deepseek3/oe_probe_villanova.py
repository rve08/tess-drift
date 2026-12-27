import requests
for u in ["https://tessebs.villanova.edu/","https://tessebs.villanova.edu/download","https://tessebs.villanova.edu/tess-ebs.csv","https://tessebs.villanova.edu/catalog","https://tessebs.villanova.edu/data","https://tessebs.villanova.edu/api"]:
    try:
        r=requests.get(u,timeout=40,headers={"User-Agent":"Mozilla/5.0"}); print(u,r.status_code,len(r.content),r.headers.get("content-type"),r.text[:120].replace("\n"," "))
    except Exception as e: print(u,"ERR",repr(e)[:120])
