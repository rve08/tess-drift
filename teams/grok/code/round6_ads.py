"""Round 6 ADS literature search. Reads ADS_TOKEN from the environment.
Never prints, logs, or writes the token.
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "round6" / "ads"
CACHE.mkdir(parents=True, exist_ok=True)

API = "https://api.adsabs.harvard.edu/v1/search/query"
FL = "bibcode,title,author,year,abstract,citation_count,identifier,doi,pub,keyword"
ROWS = 50


def token() -> str:
    value = os.environ.get("ADS_TOKEN", "").strip()
    if not value:
        raise SystemExit("ADS_TOKEN is missing")
    return value


def ads_query(q: str, rows: int = ROWS, start: int = 0, fl: str = FL) -> dict:
    params = urllib.parse.urlencode(
        {"q": q, "fl": fl, "rows": rows, "start": start, "sort": "date desc"}
    )
    req = urllib.request.Request(
        f"{API}?{params}",
        headers={"Authorization": f"Bearer {token()}"},
    )
    last_err = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            time.sleep(0.25)
            return payload
        except urllib.error.HTTPError as exc:
            last_err = f"HTTP {exc.code}"
            if exc.code in (429, 500, 502, 503, 504):
                time.sleep(2 + attempt * 2)
                continue
            body = exc.read().decode("utf-8", errors="replace")[:400]
            return {"error": last_err, "body": body, "q": q}
        except Exception as exc:  # noqa: BLE001
            last_err = type(exc).__name__ + ": " + str(exc)
            time.sleep(1 + attempt)
    return {"error": last_err, "q": q}


def slim_docs(payload: dict) -> dict:
    if "error" in payload:
        return payload
    docs = []
    for doc in payload.get("response", {}).get("docs", []):
        docs.append(
            {
                "bibcode": doc.get("bibcode"),
                "title": (doc.get("title") or [None])[0],
                "year": doc.get("year"),
                "author": (doc.get("author") or [])[:6],
                "citation_count": doc.get("citation_count"),
                "doi": (doc.get("doi") or [None])[0],
                "pub": doc.get("pub"),
                "identifier": doc.get("identifier") or [],
                "abstract": doc.get("abstract"),
                "keyword": doc.get("keyword") or [],
            }
        )
    return {
        "q": payload.get("responseHeader", {}).get("params", {}).get("q"),
        "numFound": payload.get("response", {}).get("numFound"),
        "docs": docs,
    }


def save(name: str, data: dict) -> None:
    path = CACHE / name
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def search_and_save(name: str, q: str, rows: int = ROWS) -> dict:
    payload = ads_query(q, rows=rows)
    slim = slim_docs(payload)
    slim["query"] = q
    save(name, slim)
    n = slim.get("numFound")
    err = slim.get("error")
    print(f"{name}: numFound={n} error={err}", flush=True)
    return slim


# --- TIC 32000625 names ---
NAMES_32000625 = [
    ("tic", 'full:"TIC 32000625"'),
    ("tic_bare", 'full:"32000625"'),
    ("tyc", 'full:"TYC 9155-22-1"'),
    ("tyc_pad", 'full:"TYC 9155-00022-1"'),
    ("tyc_short", 'full:"TYC 9155-22"'),
    ("twomass", 'full:"2MASS J03435710-7128445"'),
    ("twomass_bare", 'full:"03435710-7128445"'),
    ("gaia_id", 'full:"4642053155197039104"'),
    ("gaia_dr2", 'full:"Gaia DR2 4642053155197039104"'),
    ("gaia_dr3", 'full:"Gaia DR3 4642053155197039104"'),
    ("gaia_dr4", 'full:"Gaia DR4 4642053155197039104"'),
    ("rave", 'full:"RAVE J034357.1-712845"'),
    ("rave_short", 'full:"J034357.1-712845"'),
    ("wise", 'full:"WISE J034357.1-712844"'),
    ("wise_long", 'full:"WISE J034357.10-712844.3"'),
    ("wisea", 'full:"WISEA J034357.10-712844.3"'),
    ("asassn", 'full:"ASASSN-V J034357.14-712844.4"'),
    ("asassn_short", 'full:"J034357.14-712844.4"'),
    ("abs_tic", 'abs:"32000625"'),
    ("object_tic", 'object:"TIC 32000625"'),
    ("object_tyc", 'object:"TYC 9155-22-1"'),
]

REFS_32000625 = [
    "2013AJ....146..134K",
    "2017AJ....153...75K",
    "2020AJ....160...83S",
    "2021ApJ...912..123J",
    "2022ApJS..258...16P",
    "2022AJ....163..152S",
    "2022ApJS..259...35A",
    "2022ApJS..259...50S",
]

CITE_NAME_CLAUSE = (
    'full:"32000625" OR full:"TYC 9155-22-1" OR full:"TYC 9155-00022-1" OR '
    'full:"2MASS J03435710-7128445" OR full:"4642053155197039104" OR '
    'full:"RAVE J034357.1-712845" OR full:"WISE J034357.1-712844" OR '
    'full:"ASASSN-V J034357.14-712844.4"'
)

THIRD_CLAUSE = (
    'full:"third body" OR full:"third star" OR full:"third companion" OR '
    'full:"light-travel" OR full:"light travel" OR full:"LTTE" OR '
    'full:"eclipse timing" OR full:"O-C" OR full:"outer orbit" OR '
    'full:triple OR full:"period change" OR full:"changing period"'
)


def run_32000625() -> None:
    out = {"star": "32000625", "name_searches": {}, "citations": {}, "third_body": {}}
    for key, q in NAMES_32000625:
        out["name_searches"][key] = search_and_save(f"32000625_{key}.json", q, rows=50)

    for bib in REFS_32000625:
        meta = search_and_save(
            f"32000625_ref_{bib}.json",
            f"bibcode:{bib}",
            rows=1,
        )
        cite_q = f"citations(bibcode:{bib})"
        cites = search_and_save(f"32000625_cites_{bib}.json", cite_q, rows=5)
        named_q = f"citations(bibcode:{bib}) AND ({CITE_NAME_CLAUSE})"
        named = search_and_save(f"32000625_cites_named_{bib}.json", named_q, rows=50)
        third_q = f"citations(bibcode:{bib}) AND ({CITE_NAME_CLAUSE}) AND ({THIRD_CLAUSE})"
        third = search_and_save(f"32000625_cites_third_{bib}.json", third_q, rows=50)
        out["citations"][bib] = {
            "meta_numFound": meta.get("numFound"),
            "cite_numFound": cites.get("numFound"),
            "named_numFound": named.get("numFound"),
            "third_numFound": third.get("numFound"),
            "named_docs": named.get("docs", []),
            "third_docs": third.get("docs", []),
            "errors": {
                "meta": meta.get("error"),
                "cites": cites.get("error"),
                "named": named.get("error"),
                "third": third.get("error"),
            },
        }

    for key, q in [
        ("tic_third", f'full:"32000625" AND ({THIRD_CLAUSE})'),
        ("tyc_third", f'full:"TYC 9155-22-1" AND ({THIRD_CLAUSE})'),
        ("gaia_third", f'full:"4642053155197039104" AND ({THIRD_CLAUSE})'),
        ("wise_third", f'full:"WISE J034357.1-712844" AND ({THIRD_CLAUSE})'),
    ]:
        out["third_body"][key] = search_and_save(f"32000625_{key}.json", q, rows=50)

    save("32000625_summary.json", out)
    print("wrote 32000625_summary.json", flush=True)


# Other 15 stars: names from round 5
OTHER = {
    "396486931": [
        'full:"TIC 396486931"',
        'full:"396486931"',
        'full:"BD+81 47"',
        'full:"BD+81 47"',
        'full:"TYC 4506-425-1"',
        'full:"2MASS J01412199+8204241"',
        'full:"572053398600959872"',
        'full:"572053398603065728"',
    ],
    "33834253": [
        'full:"TIC 33834253"',
        'full:"33834253"',
        'full:"VX Hyi"',
        'full:"TYC 9159-1475-1"',
        'full:"2MASS J04145344-7321374"',
        'full:"4653416302929032960"',
        'full:"ASASSN-V J041453.34-732137.8"',
    ],
    "335265326": [
        'full:"TIC 335265326"',
        'full:"335265326"',
        'full:"V446 Cep"',
        'full:"HD 210478"',
        'full:"HIP 109311"',
        'full:"2203102516722685184"',
        'full:"TYC 4263-2139-1"',
        'full:"2MASS J22084559+6101206"',
    ],
    "55652785": [
        'full:"TIC 55652785"',
        'full:"55652785"',
        'full:"TYC 8881-322-1"',
        'full:"2MASS J04560610-6300078"',
        'full:"4665190388836439040"',
        'full:"GALAH 161218003601362"',
    ],
    "165310952": [
        'full:"TIC 165310952"',
        'full:"165310952"',
        'full:"V548 Cyg"',
        'full:"HD 189371"',
        'full:"HIP 98165"',
        'full:"2137780359106512640"',
        'full:"TYC 3939-1341-1"',
        'full:"2MASS J19565832+5447581"',
    ],
    "268404844": [
        'full:"TIC 268404844"',
        'full:"268404844"',
        'full:"HIP 91333"',
        'full:"BD+85 320"',
        'full:"TYC 4652-561-1"',
        'full:"2MASS J18374336+8536311"',
        'full:"2303364679941284224"',
    ],
    "270204401": [
        'full:"TIC 270204401"',
        'full:"270204401"',
        'full:"HD 210055"',
        'full:"HIP 109494"',
        'full:"TYC 9332-279-1"',
        'full:"6383172599951113088"',
        'full:"2MASS J22105245-7158328"',
        'full:"RAVE J221052.5-715833"',
    ],
    "387901176": [
        'full:"TIC 387901176"',
        'full:"387901176"',
        'full:"TYC 4460-525-1"',
        'full:"2MASS J21054829+6749053"',
        'full:"2269988420365978112"',
    ],
    "198076334": [
        'full:"TIC 198076334"',
        'full:"198076334"',
        'full:"HD 27221"',
        'full:"HIP 19798"',
        'full:"TYC 8508-1366-1"',
        'full:"2MASS J04143612-5905229"',
        'full:"4681673648683533568"',
    ],
    "349835367": [
        'full:"TIC 349835367"',
        'full:"349835367"',
        'full:"PY Car"',
        'full:"TYC 8914-2061-1"',
        'full:"2MASS J07345889-6344037"',
        'full:"5288509406139941888"',
        'full:"5288509401840954496"',
    ],
    "33862174": [
        'full:"TIC 33862174"',
        'full:"33862174"',
        'full:"SW Men"',
        'full:"TYC 9368-504-1"',
        'full:"4627523418274306176"',
        'full:"ASAS J041950-7748.3"',
        'full:"2MASS J04195071-7748211"',
    ],
    "167304040": [
        'full:"TIC 167304040"',
        'full:"167304040"',
        'full:"ASAS J063202-6750.7"',
        'full:"TYC 9177-702-1"',
        'full:"5280249737354083200"',
        'full:"GALAH 170115004701185"',
        'full:"2MASS J06320180-6750381"',
    ],
    "236714379": [
        'full:"TIC 236714379"',
        'full:"236714379"',
        'full:"TOI-1254"',
        'full:"TOI 1254"',
        'full:"TYC 4188-951-1"',
        'full:"1642755240451485312"',
        'full:"2MASS J15564838+6553204"',
    ],
    "160472514": [
        'full:"TIC 160472514"',
        'full:"160472514"',
        'full:"RS UMi"',
        'full:"HIP 77623"',
        'full:"BD+72 699"',
        'full:"1696341077798417408"',
        'full:"TYC 4415-77-1"',
        'full:"2MASS J15504943+7212406"',
    ],
    "278861826": [
        'full:"TIC 278861826"',
        'full:"278861826"',
        'full:"TYC 8544-1497-1"',
        'full:"2MASS J06423805-5632306"',
        'full:"5484778171633161088"',
    ],
}


def run_others() -> None:
    summary = {}
    for tic, queries in OTHER.items():
        star = {"queries": []}
        seen = {}
        for i, q in enumerate(queries):
            slim = search_and_save(f"{tic}_{i}.json", q, rows=50)
            star["queries"].append(
                {
                    "q": q,
                    "numFound": slim.get("numFound"),
                    "error": slim.get("error"),
                    "docs": slim.get("docs", []),
                }
            )
            for doc in slim.get("docs", []):
                bib = doc.get("bibcode")
                if bib:
                    seen[bib] = doc
        third_q = f'full:"{tic}" AND ({THIRD_CLAUSE})'
        third = search_and_save(f"{tic}_third.json", third_q, rows=50)
        star["third"] = {
            "q": third_q,
            "numFound": third.get("numFound"),
            "error": third.get("error"),
            "docs": third.get("docs", []),
        }
        name_third = {}
        for q in queries:
            if any(tok in q for tok in ("VX Hyi", "V446 Cep", "V548 Cyg", "PY Car", "SW Men", "RS UMi", "TOI-1254", "HD 210478", "HD 189371", "HD 210055", "HD 27221", "BD+81 47", "HIP 91333", "HIP 109311")):
                tq = f"({q}) AND ({THIRD_CLAUSE})"
                key = q.replace('full:"', "").replace('"', "")
                slim_t = search_and_save(f"{tic}_third_{key.replace(' ', '_').replace('+', 'p')}.json", tq, rows=50)
                name_third[key] = {
                    "q": tq,
                    "numFound": slim_t.get("numFound"),
                    "error": slim_t.get("error"),
                    "docs": slim_t.get("docs", []),
                }
        star["name_third"] = name_third
        star["unique_bibcodes"] = sorted(seen)
        star["unique_docs"] = list(seen.values())
        summary[tic] = star
        save(f"{tic}_summary.json", star)
    save("others_summary.json", summary)
    print("wrote others_summary.json", flush=True)


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("all", "p1"):
        run_32000625()
    if mode in ("all", "others"):
        run_others()


if __name__ == "__main__":
    main()
