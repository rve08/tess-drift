from pathlib import Path

p = Path(r".\LOG.md")
text = p.read_text(encoding="utf-8")
if not text.endswith("\n"):
    text += "\n"
line = (
    "- 2026-12-26 20:31 [grok] 59-grok-b published third-star laps vs Gaia DR4 done: "
    "1867 rows, 1652 under 3000 d; of 295 with a DR4 outer period, 249 same or multiple, "
    "46 other; shuffle mean 92.4 of 1000, none reached 249; 222 first-time rows. "
    "Islam 2612.32025 already compared 9 of 10 Borkovits 2016 Kepler triples within 10%. "
    "teams/grok/published_third_stars.md + .csv\n"
)
if "59-grok-b published third-star laps vs Gaia DR4 done" not in text:
    p.write_text(text + line, encoding="utf-8")
print("appended")
