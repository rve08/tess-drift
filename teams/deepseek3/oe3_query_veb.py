import requests,time,io,pandas as pd
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
ids="1655316649698547456,2071793203160079488,6439558201924841600,3218288096622787712,200346136869087616,2179412645344498944,5714116987015726464"
sql=f"SELECT source_id, frequency, frequency_error, reference_time, derived_primary_ecl_phase, derived_primary_ecl_phase_error, derived_primary_ecl_duration, derived_primary_ecl_depth, derived_secondary_ecl_phase, derived_secondary_ecl_depth, derived_secondary_ecl_duration, sample_classification, reduced_chi2 FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN ({ids})"
for k in range(5):
 try:
  r=requests.get(TAP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":sql},timeout=300)
  print(k,r.status_code,len(r.text),r.text[:100].encode("ascii","replace").decode())
  if r.status_code==200 and r.text.startswith("source_id"):
   open("cache/odd_eclipses/seven_dips/gaia/vari_eclipsing_binary.csv","w").write(r.text); d=pd.read_csv(io.StringIO(r.text)); print(d.to_string()); break
 except Exception as e: print("err",repr(e)[:150])
 time.sleep(8)
