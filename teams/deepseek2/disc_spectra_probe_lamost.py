import requests, re
t = requests.get('https://www.lamost.org/dr11/v2.0/', timeout=30).text
print('len', len(t))
print('hrefs', re.findall(r'href="([^"]+)"', t)[:100])
print('srcs', re.findall(r'src="([^"]+)"', t)[:40])
for line in t.splitlines():
    if 'spectr' in line.lower() or 'api' in line.lower() or 'download' in line.lower():
        print(line.strip()[:300])
