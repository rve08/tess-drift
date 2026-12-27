import requests
q = ("SELECT table_name,column_name,description,unit FROM tap_schema.columns "
     "WHERE column_name='semi_major_axis' AND table_name LIKE '%nss_two_body%'")
r = requests.post("https://gea.esac.esa.int/tap-server/tap/sync",
                  data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q},
                  timeout=120)
print(r.status_code, r.text[:1500])
q2 = ("SELECT table_name,column_name,description,unit FROM tap_schema.columns "
      "WHERE table_name LIKE '%nss_two_body%' AND column_name IN ('mass_function','semi_amplitude_primary','mass_ratio')")
r = requests.post("https://gea.esac.esa.int/tap-server/tap/sync",
                  data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q2},
                  timeout=120)
print(r.status_code, r.text[:2500])
