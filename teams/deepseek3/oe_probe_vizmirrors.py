import requests
for host in ["vizier.nao.ac.jp","vizier.iucaa.in","vizier.china-vo.org","vizier.u-strasbg.fr","vizier.cds.unistra.fr"]:
    u=f"https://{host}/viz-bin/asu-tsv?-source=B/vsx/vsx&-out=Name,Type,Period,RAJ2000,DEJ2000&-c=114.79744+-1.87145&-c.rs=0.02"
    try:
        r=requests.get(u,timeout=25,headers={"User-Agent":"Mozilla/5.0"}); print(host,r.status_code,len(r.content),r.text[:100].replace("\n"," "))
    except Exception as e: print(host,"ERR",repr(e)[:100])
