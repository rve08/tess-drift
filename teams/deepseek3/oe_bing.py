import requests
for q in ["%22TIC+66033395%22","%222MASS+J07391141-0152173%22","%223085054603332984064%22","%22UCAC4+441-039816%22"]:
    u="https://www.bing.com/search?q="+q
    r=requests.get(u,timeout=40,headers={"User-Agent":"Mozilla/5.0"})
    t=r.text
    print("====",q,r.status_code,len(t),"Our result?", "There are no results" in t)
    import re
    # strip HTML roughly and find first lines
    txt=re.sub(r"<script.*?</script>|<style.*?</style>"," ",t,flags=re.S)
    txt=re.sub(r"<[^>]+>"," ",txt); txt=re.sub(r"\s+"," ",txt)
    print(txt[:600])
