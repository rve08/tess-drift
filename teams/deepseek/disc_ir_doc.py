import re, requests
from urllib.parse import urljoin

bases = ['https://irsa.ipac.caltech.edu/data/WISE/docs/release/NEOWISE/expsup/',
         'https://irsa.ipac.caltech.edu/data/WISE/docs/release/All-Sky/expsup/']
for base in bases:
    r = requests.get(base + 'index.html', timeout=60)
    links = sorted(set(re.findall(r'href="([^"#]+\.html)', r.text)))
    print('===', base, len(links), 'pages')
    for l in links:
        try:
            rr = requests.get(urljoin(base, l), timeout=60)
            if 'cc_flags' in rr.text or 'cc flag' in rr.text.lower():
                t = re.sub(r'<[^>]+>', ' ', rr.text)
                t = re.sub(r'\s+', ' ', t)
                for m in re.finditer('cc[_ ]?flags', t, re.I):
                    print('PAGE', l)
                    print(t[max(0, m.start()-500):m.start()+1500][:2000])
                    print('---')
                    break
        except Exception as e:
            print('err', l, repr(e)[:100])
