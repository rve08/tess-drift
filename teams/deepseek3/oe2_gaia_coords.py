import requests,io,pandas as pd,time
sql="SELECT source_id, ra, dec, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, parallax, ruwe, phot_variable_flag FROM gaiadr4.gaia_source WHERE source_id IN (5707814865541020416,524013674007632384,5351508845458845056,3140902711618559872,405633685146760320)"
for k in range(4):
 r=requests.get("https://gea.esac.esa.int/tap-server/tap/sync",params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":sql},timeout=300)
 print(r.status_code,len(r.text),r.text[:100].encode("ascii","replace").decode())
 if r.status_code==200 and r.text.startswith("source_id"):
  print(r.text); pd.read_csv(io.StringIO(r.text)).to_csv("cache/odd_eclipses/scanangle_gaia_missing_coords.csv",index=False); break
 time.sleep(5)
