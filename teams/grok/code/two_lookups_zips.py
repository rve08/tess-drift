"""Search Canli Zenodo zip members for job and novelty names."""
from __future__ import annotations

import re
import zipfile
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\two_lookups")
OUT = CACHE / "zip_search.txt"
TEXT_EXT = {".txt", ".csv", ".json", ".md", ".py", ".tex", ".tsv", ".xml", ".html", ".log", ".yml", ".yaml", ".cff", ".dat"}
NEEDLES = [
    "396654438", "353151196", "322159738", "270848701", "170740143",
    "441738417", "170185718", "387107961", "176615103", "187261476",
    "430002604", "431878376", "5039441", "1472024",
    "353265013", "190498704", "45813458", "32304746", "144637761",
    "122501841", "390299306", "50492743", "278520683", "127011022",
    "187663930", "202664216", "272082148", "63219967", "383190695",
    "419472072", "24077360", "288549085", "263306118", "243569925",
    "450338244", "26271720", "51172131", "77259751", "192818571",
    "429045307", "422252417", "20573436", "245131999", "210037094",
    "150085705", "450662599", "453535118", "349202681", "311730600",
    "115396972", "343482122", "386212252", "313490382", "136272989",
    "182835633", "155891372", "276984693", "108039145",
    "DM Sge", "HD 230988", "HD 118992", "AU Pup", "BX CrB",
    "5786621090154074240", "4515264384911734016", "270031882460719360",
    "5329503318496519680", "2073575717651114752", "1655316649698547456",
    "2071793203160079488", "6439558201924841600", "3218288096622787712",
    "200346136869087616", "2179412645344498944", "5714116987015726464",
]


def word_hit(text: str, needle: str) -> bool:
    if needle.isdigit():
        return re.search(rf"(?<!\d){re.escape(needle)}(?!\d)", text) is not None
    return needle.lower() in text.lower()


def main() -> None:
    lines: list[str] = []
    zips = sorted((CACHE / "zenodo" / "files").glob("*.zip"))
    print(f"zips {len(zips)}", flush=True)
    for path in zips:
        print(f"open {path.name}", flush=True)
        try:
            zf = zipfile.ZipFile(path)
        except Exception as exc:
            lines.append(f"ZIP FAIL {path.name}: {exc}")
            continue
        n_text = 0
        n_skip = 0
        hits = 0
        for info in zf.infolist():
            name = info.filename
            if name.endswith("/"):
                continue
            ext = Path(name).suffix.lower()
            if ext not in TEXT_EXT and ext != ".pdf":
                n_skip += 1
                continue
            if info.file_size > 15_000_000:
                lines.append(f"ZIP SKIP large {path.name}:{name} {info.file_size}")
                continue
            try:
                data = zf.read(info)
            except Exception as exc:
                lines.append(f"ZIP READ FAIL {path.name}:{name}: {exc}")
                continue
            text = data.decode("utf-8", errors="replace")
            if ext != ".pdf":
                n_text += 1
            for needle in NEEDLES:
                if word_hit(text, needle):
                    idx = text.find(needle)
                    if idx < 0:
                        idx = text.lower().find(needle.lower())
                    snippet = text[max(0, idx - 60) : idx + 100].replace("\n", " ")
                    lines.append(f"HIT {path.name}:{name} :: {needle} :: {snippet}")
                    hits += 1
        lines.append(
            f"ZIP {path.name} members={len(zf.infolist())} textish={n_text} skipped={n_skip} hits={hits}"
        )
        print(f"done {path.name} hits={hits}", flush=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT} lines={len(lines)}", flush=True)


if __name__ == "__main__":
    main()
