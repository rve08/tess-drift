import requests, re
base = 'https://gea.esac.esa.int/archive/documentation/GDR4/'
url = base + 'Data_processing/chap_cu5pho/sec_cu5pho_specProcessing/cu5pho_ssec_specInternCal.html'
r = requests.get(url, timeout=120)
print(r.status_code, len(r.text))
t = re.sub('<[^>]+>', ' ', r.text)
t = ' '.join(t.split())
for key in ['pseudo', 'Pseudo', 'wavelength system', 'dispersion']:
    idx = 0
    for k in range(4):
        i = t.find(key, idx)
        if i < 0: break
        print('\nKEY', key, i, ':', t[max(0,i-400):i+900])
        idx = i + 1
