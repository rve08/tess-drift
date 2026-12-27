import json
from pathlib import Path

tree = json.loads(Path(r".\teams\grok\cache\two_lookups\github\tree_main.json").read_text(encoding="utf-8"))
tops = sorted({item["path"].split("/")[0] for item in tree["tree"]})
print("top", len(tops))
for t in tops:
    print(t)
