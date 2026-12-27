from datetime import datetime
from pathlib import Path

p = Path(r".\LOG.md")
now = datetime.now().strftime("%Y-%m-%d %H:%M")
line = (
    f"- {now} [grok] 62-grok-a two lookups done. TIC 396654438 PARTLY KNOWN; "
    "Canli has no DM Sge / 322159738 / 270848701; Borkovits KIC 5039441 P2 676.8 d, no next dates; "
    "441738417 and Canli 170185718 KNOWN extra dips/eclipses; other five PARTLY KNOWN. "
    "teams/grok/two_lookups.md\n"
)
with p.open("a", encoding="utf-8") as f:
    f.write(line)
print(line, end="")
