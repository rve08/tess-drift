import json
from pathlib import Path

CACHE = Path(r".\teams\grok\cache\two_lookups")

tree = json.loads((CACHE / "github" / "tree_main.json").read_text(encoding="utf-8"))
print("tree truncated", tree.get("truncated"), "n", len(tree.get("tree", [])))
for item in tree.get("tree", []):
    print(item["type"], item["path"], item.get("size", ""))

print("--- user repos ---")
repos = json.loads((CACHE / "github" / "user_repos.json").read_text(encoding="utf-8"))
if isinstance(repos, list):
    for r in repos:
        print(r.get("full_name"), r.get("description"), r.get("updated_at"))
else:
    print(repos)

print("--- arxiv searches ---")
for p in sorted((CACHE / "arxiv").glob("search_*.xml")):
    text = p.read_text(encoding="utf-8", errors="replace")
    print(p.name, "entries", text.count("<entry>"), "title hits", text.count("<title>"))
