from pathlib import Path

ROOT = Path(r".\teams\grok\cache\two_lookups\github\repo\quantavane-astronomy-records-main")
needles = [
    "396654438",
    "5786621090154074240",
    "322159738",
    "270848701",
    "353151196",
    "DM Sge",
    "DMSge",
    "170740143",
    "5039441",
    "441738417",
    "170185718",
    "387107961",
    "176615103",
    "187261476",
    "430002604",
    "431878376",
    "TTS-0074",
    "1472024",
    "4515264384911734016",
    "270031882460719360",
    "5329503318496519680",
    "2073575717651114752",
    "1655316649698547456",
    "6439558201924841600",
]
# names from grok novelty files
extra = Path(r".\teams\grok")
for fname in ("novelty_twelve.md", "novelty_ten.md", "night_finds.md"):
    text = (extra / fname).read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.startswith("TIC ") or line.startswith("Gaia "):
            token = line.split(":")[0].strip()
            needles.append(token.replace("TIC ", "").replace("Gaia DR4 ", ""))
        if "Known names" in line:
            part = line.split(":", 1)[-1]
            for item in part.split(","):
                item = item.strip().rstrip(".")
                if item:
                    needles.append(item)

needles = sorted(set(needles), key=len, reverse=True)
text_ext = {".md", ".txt", ".csv", ".json", ".py", ".cff", ".tex", ".html"}
hits = []
n_files = 0
for path in ROOT.rglob("*"):
    if not path.is_file():
        continue
    if path.suffix.lower() not in text_ext:
        continue
    n_files += 1
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        continue
    for needle in needles:
        if needle and needle in text:
            hits.append((str(path.relative_to(ROOT)), needle))

print("text files searched", n_files)
print("hits", len(hits))
for path, needle in hits:
    print(path, "|", needle)
