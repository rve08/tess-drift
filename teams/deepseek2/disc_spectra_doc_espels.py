import requests, re
base = 'https://gea.esac.esa.int/archive/documentation/GDR4/'
t = requests.get(base + 'Gaia_archive/chap_datamodel/sec_dm_astrophysical_parameters/ssec_dm_ap_xp.html', timeout=60).text
hs = re.findall(r'href="([^"]+)"', t)
print('nlinks', len(hs))
for h in hs:
    if 'cu8' in h.lower() or 'ap' in h.lower() or 'spec' in h.lower():
        print(h)
