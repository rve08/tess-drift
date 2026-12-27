import requests
q = """SELECT column_name, description
FROM TAP_SCHEMA.columns
WHERE table_name = 'nss_two_body_orbit'
AND column_name IN ('semi_major_axis','period','inclination','eccentricity','t_periastron',
 'arg_periastron','gof','significance','semi_major_axis_error','astrometric_jitter')"""
r = requests.get('https://gea.esac.esa.int/tap-server/tap/sync',
                 params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q, PHASE='RUN'),
                 timeout=120)
print(r.status_code)
print(r.text[:4000])
