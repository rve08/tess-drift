import requests

for t in ['neowiser_p1bs_psd', 'allsky_4band_p1bs_psd', 'allsky_3band_p1bs_psd', 'allsky_2band_p1bs_psd']:
    q = ("SELECT column_name, datatype, unit, description FROM tap_schema.columns "
         f"WHERE table_name='{t}' ORDER BY column_index")
    r = requests.get('https://irsa.ipac.caltech.edu/TAP/sync',
                     params=dict(QUERY=q, FORMAT='CSV'), timeout=120)
    print('===', t, r.status_code, len(r.text))
    print(r.text)
