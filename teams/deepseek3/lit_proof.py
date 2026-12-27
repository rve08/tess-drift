import requests, json, sys
for q in ["V530 Andromedae near-contact binary", "V1010 Ophiuchi near-contact binary", "An Ultraviolet Study of the Near-Contact Binaries"]:
    j=requests.get("https://api.openalex.org/works",params={"search":q,"per-page":8},timeout=30).json()
    print("\nQUERY",q)
    for x in j.get("results",[]):
        inv=x.get("abstract_inverted_index")
        abstract=""
        if inv:
            pos={p:w for w,ps in inv.items() for p in ps}
            abstract=" ".join(pos[k] for k in sorted(pos))
        print("-",x.get("publication_year"),x.get("display_name"),x.get("doi"),"abstract?",bool(abstract))
        if abstract: print("  ",abstract[:1200])
