import requests
T = "https://gea.esac.esa.int/tap-server/tap/sync"
cols = ["rv_used", "rv_used_in_astrometry", "semi_amplitude_primary", "semi_amplitude_secondary",
        "center_of_mass_velocity", "solution_type", "subtype", "semi_major_axis", "period",
        "t_periastron", "eccentricity", "inclination", "arg_periastron", "pos_ascending_node"]
inlist = ",".join("'" + c + "'" for c in cols)
sql = "SELECT column_name, description, unit FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.nss_two_body_orbit' AND column_name IN (%s)" % inlist
r = requests.post(T, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql}, timeout=120)
print(r.status_code)
print(r.text)
