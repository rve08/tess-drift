import os
needles = ['441738417', '170185718', '387107961', '176615103', '187261476', '430002604', '431878376', '308044813', '289335451', '238959616', '1423207692', '63122603', '363876308', '43330575']
skipdirs = {'deepseek4', 'cache', '__pycache__'}
for base in ['teams', 'review']:
    if not os.path.isdir(base):
        continue
    for dirpath, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if d not in skipdirs and d != '.venv']
        for f in files:
            if not f.lower().endswith(('.md', '.csv', '.json', '.txt')):
                continue
            p = os.path.join(dirpath, f)
            try:
                if os.path.getsize(p) > 30_000_000:
                    continue
                s = open(p, encoding='utf-8', errors='ignore').read()
            except Exception:
                continue
            found = [n for n in needles if n in s]
            if found:
                print(p, found)
