import requests, json, sys
ids = sys.argv[1:]
q = ("SELECT n.source_id, n.solution_type, n.period, n.period_error, n.inclination, n.inclination_error, "
     "n.eccentricity, n.arg_periastron, n.t_periastron, n.significance, n.semi_major_axis, n.parallax, "
     "v.frequency, v.frequency_error, v.derived_primary_ecl_depth, v.derived_secondary_ecl_depth, "
     "v.derived_primary_ecl_duration, v.derived_primary_ecl_phase, v.derived_secondary_ecl_phase, g.ra, g.dec, g.phot_g_mean_mag "
     "FROM gaiadr4.nss_two_body_orbit n JOIN gaiadr4.vari_eclipsing_binary v ON n.source_id=v.source_id "
     "JOIN gaiadr4.gaia_source g ON n.source_id=g.source_id WHERE n.source_id IN (" + ','.join(ids) + ")")
r = requests.get('https://gea.esac.esa.int/tap-server/tap/sync', params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='json', QUERY=q), timeout=240)
print(r.status_code)
j = r.json()
cols = [m['name'] for m in j['metadata']]
for row in j['data']:
    print(); print(dict(zip(cols, row)))
