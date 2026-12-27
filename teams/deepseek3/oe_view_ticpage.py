import requests,re
t=requests.get("https://tessebs.villanova.edu/0000091961",timeout=60).text
print(len(t)); txt=re.sub(r"<script.*?</script>|<style.*?</style>"," ",t,flags=re.S); txt=re.sub(r"<[^>]+>"," ",txt); txt=re.sub(r"\s+"," ",txt); print(txt[:2500].encode("ascii","replace").decode())
print("links",re.findall(r'href="([^"]+)"',t)[:30])
