from pathlib import Path

p = Path(__file__).resolve().parents[3] / "LOG.md"
line = (
    "- 2026-12-25 15:50 [grok] 29-grok-a-new-hidden claimed; rule fixed/hashed before target papers: "
    "teams/grok/RULE_new_hidden_novelty.md sha256 "
    "4629E2D3617454310237694877716D9DE630C9749D4E600FE54D9EC58E7E2870\n"
)
with p.open("a", encoding="utf-8") as f:
    f.write(line)
print("appended")
