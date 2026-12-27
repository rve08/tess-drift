"""Search opened Canli text for job and novelty names."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(r".\teams\grok")
CACHE = ROOT / "cache" / "two_lookups"
OUT = CACHE / "canli_name_hits.txt"

NAMES = [
    "DM Sge", "DMSge", "322159738", "270848701", "353151196", "396654438",
    "170740143", "5039441", "441738417", "170185718", "387107961",
    "176615103", "187261476", "430002604", "431878376",
    "353265013", "190498704", "45813458", "32304746", "144637761",
    "122501841", "390299306", "50492743", "278520683", "127011022",
    "187663930", "202664216", "272082148", "63219967", "383190695",
    "419472072", "24077360", "288549085", "263306118", "243569925",
    "450338244", "26271720", "51172131", "77259751", "192818571",
    "429045307", "422252417", "20573436", "245131999", "210037094",
    "5593826360487373696", "150085705",
    "450662599", "453535118", "349202681", "311730600", "115396972",
    "343482122", "386212252", "313490382", "136272989", "182835633",
    "155891372", "276984693", "108039145",
    "5786621090154074240", "2071793203160079488", "6439558201924841600",
    "1655316649698547456", "3218288096622787712", "200346136869087616",
    "2179412645344498944", "5714116987015726464", "4515264384911734016",
    "270031882460719360", "5329503318496519680", "2073575717651114752",
    "KOI-6125", "CD-62 1257", "CD-62", "HD 276904", "HD 230988",
    "Cl Trumpler 37 1274", "KIC 1472024", "KIC 5039441",
]


def texts() -> list[tuple[str, str]]:
    out = []
    roots = [
        CACHE / "github" / "repo" / "quantavane-astronomy-records-main",
        CACHE / "zenodo" / "text",
        CACHE / "zenodo" / "files",
    ]
    for root in roots:
        if not root.exists():
            continue
        for p in root.rglob("*"):
            if not p.is_file():
                continue
            if p.suffix.lower() in {".zip", ".npz", ".png", ".jpg", ".jpeg", ".fits", ".pdf"}:
                continue
            try:
                t = p.read_text(encoding="utf-8", errors="replace")
            except Exception:
                continue
            out.append((str(p.relative_to(CACHE)), t))
    return out


def main() -> None:
    files = texts()
    lines = [f"files {len(files)}"]
    for name in NAMES:
        hits = []
        for path, t in files:
            if name in t:
                # skip substring-only if numeric and embedded
                if name.isdigit():
                    for m in re.finditer(re.escape(name), t):
                        a = t[max(0, m.start() - 1) : m.start()]
                        b = t[m.end() : m.end() + 1]
                        if (a.isdigit() if a else False) or (b.isdigit() if b else False):
                            continue
                        hits.append(path)
                        break
                else:
                    hits.append(path)
        if hits:
            lines.append(f"HIT {name} n={len(hits)}")
            for h in hits[:12]:
                lines.append("  " + h)
        else:
            lines.append(f"MISS {name}")
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
