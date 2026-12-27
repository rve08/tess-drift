import json
from pathlib import Path

p = Path(r".\teams\grok\cache\desert_known\ads\desert_after_dr4.json")
data = json.loads(p.read_text(encoding="utf-8"))
for doc in data["response"]["docs"]:
    print(doc.get("bibcode"), "|", (doc.get("title") or [""])[0])
