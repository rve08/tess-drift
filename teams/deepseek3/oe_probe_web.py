import requests
tests = {
 "ddg":"https://html.duckduckgo.com/html/?q=%22TIC+66033395%22",
 "bing":"https://www.bing.com/search?q=%22TIC+66033395%22",
 "arxiv":"http://export.arxiv.org/api/query?search_query=all:%226033395%22&max_results=5",
 "simbad_cfa":"https://simbad.cfa.harvard.edu/simbad/sim-tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY=SELECT+TOP+1+main_id+FROM+basic",
 "vizier_cfa":"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx&RA=114.79744&DEC=-1.87145&SR=0.01",
 "asas3":"https://www.astrouw.edu.pl/cgi-asas/asas_cat_input",
}
for k,u in tests.items():
    try:
        r=requests.get(u,timeout=40, headers={"User-Agent":"Mozilla/5.0 (research)"}); print(k,r.status_code,len(r.content),r.text[:120].replace("\n"," "))
    except Exception as e: print(k,"ERR",repr(e)[:160])
