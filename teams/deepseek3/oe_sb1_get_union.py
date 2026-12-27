import requests, io, pandas as pd, time
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
def q(sql, tries=6):
    for k in range(tries):
        try:
            r=requests.get(TAP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":sql},timeout=900)
            if r.status_code==200 and r.text.startswith("source_id"):
                print("ok",len(r.text)); return pd.read_csv(io.StringIO(r.text))
            print("bad",r.status_code,len(r.text),r.text[:80].replace("\n"," ").encode("ascii","replace").decode(),flush=True)
        except Exception as e: print("err",repr(e)[:120])
        time.sleep(8*(k+1))
    return None
sql=("SELECT n.source_id, n.period AS period_scan, n.period_error AS period_scan_err, n.semi_amplitude_primary AS K_scan, n.significance AS sig_scan, n.gof AS gof_scan, n.efficiency AS eff_scan, n.flags AS flags_scan, n.eccentricity AS e_scan, n.arg_periastron AS argperi_scan, n.t_periastron AS tperi_scan, n.subtype AS subtype_scan, n.sql_scan_angle AS scan, o.period AS period_pair, o.period_error AS period_pair_err, o.semi_amplitude_primary AS K_pair, o.significance AS sig_pair, o.inclination AS inc_pair, o.eccentricity AS e_pair, o.derived_primary_ecl_depth AS depth_pair, o.derived_primary_ecl_duration AS dur_pair, o.sample_classification AS cls_pair, o.flags AS flags_pair, o.subtype AS subtype_pair FROM gaiadr4.nss_two_body_orbit n JOIN gaiadr4.nss_two_body_orbit o ON n.source_id=o.source_id WHERE n.solution_type='SB1ScanAngleK1' AND o.solution_type='EclipsingBinary'")
d=q(sql)
if d is not None: print(d.shape); print(d.head(20).to_string()); d.to_csv("cache/odd_eclipses/scanangle_nss_ecl_pair.csv",index=False)
# all vari EB matches without period condition
d2=q("SELECT n.source_id, n.period AS period_scan, n.period_error AS period_scan_err, n.semi_amplitude_primary AS K_scan, n.significance AS sig_scan, n.gof AS gof_scan, n.efficiency AS eff_scan, n.flags AS flags_scan, n.eccentricity AS e_scan, n.arg_periastron AS argperi_scan, n.t_periastron AS tperi_scan, n.subtype AS subtype_scan FROM gaiadr4.nss_two_body_orbit n JOIN gaiadr4.vari_eclipsing_binary e ON n.source_id=e.source_id WHERE n.solution_type='SB1ScanAngleK1'")
if d2 is not None: print("all vari matches",d2.shape); d2.to_csv("cache/odd_eclipses/scanangle_vari_eb_all.csv",index=False)
