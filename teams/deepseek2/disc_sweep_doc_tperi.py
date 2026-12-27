import requests, re
url='https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_non--single_stars/ssec_dm_nss_two_body_orbit.html'
r=requests.get(url,timeout=120)
print(r.status_code,len(r.text))
t=re.sub('<[^>]+>',' ',r.text); t=' '.join(t.split())
for key in ['t_periastron','reference epoch','time of periastron']:
    idx=0
    for k in range(4):
        i=t.find(key,idx)
        if i<0: break
        print('\nKEY',key,i,':',t[max(0,i-300):i+800])
        idx=i+1
