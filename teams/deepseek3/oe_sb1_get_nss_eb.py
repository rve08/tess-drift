import requests, io, pandas as pd, time
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
sql=("SELECT n.source_id, n.period AS period_scan, n.period_error AS period_scan_err, n.semi_amplitude_primary AS K_scan, n.semi_amplitude_primary_error AS K_scan_err, n.significance AS sig_scan, n.gof AS gof_scan, n.efficiency AS eff_scan, n.flags AS flags_scan, n.eccentricity AS e_scan, n.arg_periastron AS argperi_scan, n.t_periastron AS tperi_scan, n.subtype AS subtype_scan, n.ra AS ra, n.dec AS dec, n.rv_n_obs_primary AS nrv_scan, n.rv_n_good_obs_primary AS nrv_good_scan, o.period AS period_pair, o.period_error AS period_pair_err, o.semi_amplitude_primary AS K_pair, o.significance AS sig_pair, o.inclination AS inc_pair, o.eccentricity AS e_pair, o.semi_amplitude_primary_error AS K_pair_err, o.gof AS gof_pair, o.flags AS flags_pair, o.subtype AS subtype_pair, o.temperature_primary AS teff_pair FROM gaiadr4.nss_two_body_orbit n JOIN gaiadr4.nss_two_body_orbit o ON n.source_id=o.source_id WHERE n.solution_type='SB1ScanAngleK1' AND o.solution_type='EclipsingBinary'")
for k in range(5):
    try:
        r=requests.get(TAP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":sql},timeout=900)
        print(r.status_code,len(r.text),r.text[:120].replace("\n"," ").encode("ascii","replace").decode())
        if r.status_code==200 and r.text.startswith("source_id"):
            d=pd.read_csv(io.StringIO(r.text)); d.to_csv("cache/odd_eclipses/scanangle_nss_ecl_pair.csv",index=False); print(d.shape); print(d.to_string()[:6000]); break
    except Exception as e: print("err",repr(e)[:120])
    time.sleep(10)
