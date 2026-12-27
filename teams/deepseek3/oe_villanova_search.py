import requests,re
t=requests.get("https://tessebs.villanova.edu/",timeout=60).text
for pat in [r'.{0,80}\.csv.{0,80}',r'.{0,80}\.json.{0,80}',r'.{0,80}\.zip.{0,80}',r'.{0,80}download.{0,80}',r'.{0,80}/search.{0,120}',r'<form.{0,500}']:
    for m in re.findall(pat,t,flags=re.I)[:8]: print("PAT",m[:300])
r=requests.get("https://tessebs.villanova.edu/search_results?tic=&page=1",timeout=60); print("search",r.status_code,len(r.text),r.text[:200].replace("\n"," "))
