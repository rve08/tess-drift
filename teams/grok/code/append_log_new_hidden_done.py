from pathlib import Path

p = Path(__file__).resolve().parents[3] / "LOG.md"
line = (
    "- 2026-12-25 16:16 [grok] 29-grok-a-new-hidden done: all nine stars PARTLY KNOWN. "
    "Catalogued eclipsing or variable; no opened page reports a third star, slow eclipse-time wave, or outer lap. "
    "SIMBAD failed. teams/grok/new_hidden_novelty.md\n"
)
with p.open("a", encoding="utf-8") as f:
    f.write(line)
print("appended")
