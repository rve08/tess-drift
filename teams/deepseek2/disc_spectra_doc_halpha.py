import requests, re, sys
url = 'https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_astrophysical_parameters/ssec_dm_ap_xp.html'
r = requests.get(url, timeout=120)
print(r.status_code, len(r.text))
t = re.sub('<[^>]+>', ' ', r.text)
t = ' '.join(t.split())
for key in ['ew_espels_halpha', 'ESP-ELS', 'pseudo-equivalent', 'emission']:
    idx = 0
    for k in range(3):
        i = t.find(key, idx)
        if i < 0: break
        print('\nKEY', key, i, ':', t[max(0,i-500):i+1200])
        idx = i + 1
