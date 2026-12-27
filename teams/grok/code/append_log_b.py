from pathlib import Path

p = Path(__file__).resolve().parents[3] / "LOG.md"
line = (
    "- 2026-12-25 15:48 [grok] 19-grok-b-long-eclipses done: of the 100 stars in the opened CSV, "
    "16 are listed with the long period and 84 nobody lists with the long period. "
    "SIMBAD failed for all 100. teams/grok/long_eclipses_novelty.md\n"
)
with p.open("a", encoding="utf-8") as f:
    f.write(line)
print("appended")
