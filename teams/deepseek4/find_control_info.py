import os
needles = ['270848701', '358795247', '14839347', '42565581', '321978218']
root = 'teams/claude/chat2'
for dirpath, dirs, files in os.walk(root):
    dirs[:] = [d for d in dirs if d not in ('cache', '__pycache__', '.git')]
    for f in files:
        if not f.lower().endswith(('.csv', '.json', '.md', '.txt', '.py')):
            continue
        p = os.path.join(dirpath, f)
        try:
            if os.path.getsize(p) > 20_000_000:
                continue
            s = open(p, encoding='utf-8', errors='ignore').read()
        except Exception:
            continue
        found = [n for n in needles if n in s]
        if found:
            print(p, found)
