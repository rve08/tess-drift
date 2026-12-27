import requests

sql = """SELECT column_name,unit,description
FROM TAP_SCHEMA.columns
WHERE table_name='nss_two_body_orbit'
AND column_name IN ('semi_major_axis','a_thiele_innes','period','inclination',
'eccentricity','arg_periastron','t_periastron','mass_function','rv_used',
'astrometric_jitter','gof','significance')"""
r = requests.get(
    "https://gea.esac.esa.int/tap-server/tap/sync",
    params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql},
    timeout=(20, 90),
)
print(r.status_code)
print(r.text[:12000])
