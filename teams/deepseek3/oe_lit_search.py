import requests, re
for ident in ["66033395","TIC 66033395","J07391141","3085054603332984064","07391141-0152173"]:
    try:
        r=requests.get("http://export.arxiv.org/api/query",params={"search_query":f'all:"{ident}"',"max_results":5},timeout=60)
        print("arxiv",ident,r.status_code,len(r.text),r.text.count("<entry>"), r.text[:150].replace("\n"," "))
    except Exception as e: print("arxiv err",ident,repr(e)[:120])
for q in ["TIC 66033395","2MASS J07391141-0152173","3085054603332984064"]:
    try:
        r=requests.get("https://api.openalex.org/works",params={"search":q,"per-page":5},timeout=60)
        j=r.json(); print("openalex",q,r.status_code,j.get("meta",{}).get("count"),[w.get("display_name") for w in j.get("results",[])[:5]])
    except Exception as e: print("openalex err",repr(e)[:150])
    try:
        r=requests.get("https://api.semanticscholar.org/graph/v1/paper/search",params={"query":q,"limit":5,"fields":"title,year,externalIds"},timeout=60)
        j=r.json(); print("s2",q,r.status_code,j.get("total"),[d.get("title") for d in j.get("data",[])[:5]])
    except Exception as e: print("s2 err",repr(e)[:150])
