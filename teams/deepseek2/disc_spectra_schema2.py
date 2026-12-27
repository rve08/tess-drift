import requests
T = 'https://gea.esac.esa.int/tap-server/tap/sync'
def q(s):
    return requests.post(T, data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'QUERY': s}, timeout=120).text

print('=== tables xp/basis/spectrum ===')
print(q("SELECT table_name,description FROM TAP_SCHEMA.tables WHERE table_name LIKE 'gaiadr4%' AND (table_name LIKE '%xp%' OR table_name LIKE '%basis%' OR table_name LIKE '%spectrum%')")[:6000])
print('=== columns with coefficient/pseudo/wavelength ===')
print(q("SELECT table_name,column_name,description FROM TAP_SCHEMA.columns WHERE table_name LIKE 'gaiadr4%' AND (column_name LIKE '%coefficient%' OR column_name LIKE '%pseudo%' OR column_name LIKE '%wavelength%')")[:6000])
