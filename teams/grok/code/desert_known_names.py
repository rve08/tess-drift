"""Print opened ExoFOP names for the ten desert stars."""
from __future__ import annotations

import json
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\desert_known")
TICS = [
    "207496306",
    "141621375",
    "331549024",
    "144767136",
    "137752520",
    "365680941",
    "462488564",
    "264218477",
    "307047854",
    "267897033",
]

for tic in TICS:
    d = json.loads((CACHE / "exofop" / f"tic_{tic}.json").read_text(encoding="utf-8"))
    info = d["basic_info"]
    coord = d["coordinates"]
    print(tic)
    print(" names:", info.get("star_names"))
    print(" ra/dec:", coord.get("ra"), coord.get("dec"))
    mags = d.get("magnitudes") or []
    for m in mags:
        if str(m.get("band", "")).upper() in {"G", "GAIA", "V", "TESS"} or "G" == str(m.get("band", "")):
            print(" mag", m)
