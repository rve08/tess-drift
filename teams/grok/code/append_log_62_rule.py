from pathlib import Path

p = Path(r".\LOG.md")
text = p.read_text(encoding="utf-8")
if not text.endswith("\n"):
    text += "\n"
line = (
    "- 2026-12-26 20:36 [grok] 62-grok-a-two-lookups claimed. Rule fixed and hashed before target papers: "
    "teams/grok/RULE_two_lookups.md sha256 9D8E1FD645DC83F62574D81C0DE36CE6CCB9F35A1626CDD667713746DF7E961C\n"
)
if "62-grok-a-two-lookups claimed" not in text:
    p.write_text(text + line, encoding="utf-8")
print("appended")
