import re
import requests

for u in ['https://dasch.cfa.harvard.edu/dr7/reduce-lightcurve/',
          'https://dasch.cfa.harvard.edu/dr7/ki/']:
    t = requests.get(u, timeout=120).text
    txt = re.sub(r'<script.*?</script>', ' ', t, flags=re.S)
    txt = re.sub(r'<style.*?</style>', ' ', txt, flags=re.S)
    txt = re.sub(r'<[^>]+>', ' ', txt)
    for a, b in [('&quot;', '"'), ('&#39;', "'"), ('&gt;', '>'), ('&lt;', '<'), ('&amp;', '&'), ('&nbsp;', ' ')]:
        txt = txt.replace(a, b)
    txt = re.sub(r'\s+', ' ', txt)
    print('=' * 80)
    print(u, len(txt))
    print(txt[:15000])
