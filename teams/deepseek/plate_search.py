import re, sys, requests
from urllib.parse import quote_plus

q = sys.argv[1] if len(sys.argv) > 1 else 'DASCH data release 7 light curves'
u = 'https://www.bing.com/search?q=' + quote_plus(q)
r = requests.get(u, timeout=60, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
print('status', r.status_code, len(r.text))
# extract result blocks
items = re.findall(r'<li class="b_algo".*?</li>', r.text, flags=re.S)
print('items', len(items))
for it in items[:12]:
    m = re.search(r'<h2[^>]*>.*?<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', it, flags=re.S)
    if m:
        title = re.sub('<[^>]+>', '', m.group(2))
        snip = re.sub('<[^>]+>', ' ', it)
        snip = re.sub(r'\s+', ' ', snip)
        print('URL:', m.group(1))
        print('TITLE:', title[:150])
        print('SNIP:', snip[:500])
        print('---')
