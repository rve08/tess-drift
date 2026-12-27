import requests, re
t = requests.get('https://www.lamost.org/dr11/v2.0/medcas/search', timeout=30).text
print('len', len(t))
for line in t.splitlines():
    s=line.strip()
    if any(k in s.lower() for k in ['fits', 'download', 'ajax', 'url:', 'api', 'action=', 'spectrum']):
        print(s[:300])
print('forms', re.findall(r'<form[^>]*>', t)[:5])
