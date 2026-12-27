import requests, re
url = 'https://www.cosmos.esa.int/web/gaia/dr4-sampling-wavelength-used-for-astrophysical-parameter-estimation'
r = requests.get(url, timeout=120)
print(r.status_code, len(r.text))
t = re.sub('<script.*?</script>', ' ', r.text, flags=re.S)
links = re.findall(r'href="([^"]+)"', t)
for l in links:
    if any(k in l.lower() for k in ['wavelength', 'sampling', 'file', '.txt', '.dat', '.csv', '.fits', 'documents', 'xp']):
        print('LINK', l[:300])
txt = re.sub('<[^>]+>', ' ', t)
txt = ' '.join(txt.split())
i = txt.find('Sampling wavelength')
print(txt[i:i+5000])
