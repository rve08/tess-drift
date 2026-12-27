import requests,re
t=requests.get("https://tessebs.villanova.edu/",timeout=60).text
for m in re.finditer(r'<a[^>]*href="([^"]+)"[^>]*>([^<]*)</a>',t):
    if any(x in m.group(2) for x in ["0000091961","0000101462"]): print(m.group(0)[:300])
# find search form fields
for m in re.finditer(r'<form.*?</form>',t,flags=re.S):
    s=m.group(0); print(s[:1200].replace("\n"," "))
