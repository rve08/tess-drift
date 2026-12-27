import requests, io, pandas as pd
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
def q(sql):
    r=requests.get(TAP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":sql},timeout=900)
    print(r.status_code,len(r.text),r.text[:150].replace("\n"," ").encode("ascii","replace").decode())
    try:return pd.read_csv(io.StringIO(r.text))
    except Exception as e: print("parse",e); return None
print("distinct SB1ScanAngleK1", q("SELECT COUNT(DISTINCT source_id) AS n FROM gaiadr4.nss_two_body_orbit WHERE solution_type='SB1ScanAngleK1'"))
print("any EB vari join", q("SELECT COUNT(*) AS n FROM gaiadr4.nss_two_body_orbit n JOIN gaiadr4.vari_eclipsing_binary e ON n.source_id=e.source_id WHERE n.solution_type='SB1ScanAngleK1'"))
print("other nss Eclipsing types", q("SELECT o.solution_type, COUNT(*) AS n FROM gaiadr4.nss_two_body_orbit n JOIN gaiadr4.nss_two_body_orbit o ON n.source_id=o.source_id WHERE n.solution_type='SB1ScanAngleK1' AND o.solution_type LIKE 'Eclipsing%' GROUP BY o.solution_type"))
print("nss Ecl EclipsingSpectro + P>20 ratio", q("SELECT COUNT(*) AS n FROM gaiadr4.nss_two_body_orbit n JOIN gaiadr4.nss_two_body_orbit o ON n.source_id=o.source_id WHERE n.solution_type='SB1ScanAngleK1' AND o.solution_type IN ('EclipsingBinary','EclipsingSpectroSB1','EclipsingSpectroSB2') AND o.period>0 AND n.period>20*o.period"))
print("vari EB any P",q("SELECT COUNT(*) AS n, MIN(n.period/e.period) AS mn FROM (SELECT 1) t JOIN gaiadr4.nss_two_body_orbit n ON 1=1 JOIN gaiadr4.vari_eclipsing_binary e ON n.source_id=e.source_id WHERE n.solution_type='SB1ScanAngleK1' AND 1=1") if False else "")
print("SB1ScanAngleK12 join", q("SELECT COUNT(*) AS n FROM gaiadr4.nss_two_body_orbit n JOIN gaiadr4.vari_eclipsing_binary e ON n.source_id=e.source_id WHERE n.solution_type='SB1ScanAngleK12' AND e.frequency>0 AND n.period>20/e.frequency"))
print("SB2ScanAngleK1 join", q("SELECT COUNT(*) AS n FROM gaiadr4.nss_two_body_orbit n JOIN gaiadr4.vari_eclipsing_binary e ON n.source_id=e.source_id WHERE n.solution_type='SB2ScanAngleK1' AND e.frequency>0 AND n.period>20/e.frequency"))
