"""Print ADS search summaries for desert_known cache."""
from __future__ import annotations

import json
from pathlib import Path

ADS = Path(r".\teams\grok\cache\desert_known\ads")


def summarize(path: Path) -> None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"{path.name}: PARSE FAIL {exc}")
        return
    if "error" in data and "response" not in data:
        print(f"{path.name}: ERROR {data.get('error')}")
        return
    resp = data.get("response") or {}
    n = resp.get("numFound")
    docs = resp.get("docs") or []
    print(f"=== {path.name} numFound={n} ===")
    for d in docs[:20]:
        title = d.get("title")
        if isinstance(title, list):
            title = title[0] if title else ""
        authors = d.get("author") or []
        a0 = authors[0] if authors else ""
        print(f"  {d.get('year')} {d.get('bibcode')} | {a0} | {title}")


def main() -> None:
    names = [
        "v551_dra.json",
        "nsvs_2827877.json",
        "asassn_141.json",
        "asassn_331.json",
        "nsvs_2606605.json",
        "tyc_3881.json",
        "1rxs_207.json",
        "desert_wuma.json",
        "period_gap_contact.json",
        "holl_eb_dr4.json",
        "dr4_known_issues.json",
        "gaia_207496306.json",
        "gaia_141621375.json",
        "gaia_331549024.json",
        "gaia_144767136.json",
        "gaia_137752520.json",
        "gaia_365680941.json",
        "gaia_462488564.json",
        "partbc_0.json",
        "partbc_1.json",
        "partbc_2.json",
        "partbc_3.json",
        "partbc_4.json",
        "partbc_5.json",
        "partbc_6.json",
        "partbc_7.json",
    ]
    for name in names:
        p = ADS / name
        if p.exists():
            summarize(p)
        else:
            print(f"{name}: MISSING")


if __name__ == "__main__":
    main()
