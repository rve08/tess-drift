import requests,re
r=requests.get("https://tessebs.villanova.edu/",timeout=60); t=r.text
print(len(t));
for m in re.findall(r'href=["\']([^"\']+)',t)[:100]: print(m)
print("---text---"); txt=re.sub(r"<script.*?</script>|<style.*?</style>"," ",t,flags=re.S); txt=re.sub(r"<[^>]+>"," ",txt); txt=re.sub(r"\s+"," ",txt); print(txt[:2000].encode("ascii","replace").decode())
