from no_tap import *
import no_tap
L=Path('cache/length')
L.mkdir(exist_ok=True,parents=True)
if __name__=='__main__':no_tap.C=L
cols="""v.source_id,v.frequency,v.derived_primary_ecl_depth AS d1,v.derived_secondary_ecl_depth AS d2,v.derived_primary_ecl_duration AS dur1,v.derived_secondary_ecl_duration AS dur2,v.derived_primary_ecl_phase AS ph1,v.derived_secondary_ecl_phase AS ph2,v.reference_time AS ref,g.ra,g.dec,g.phot_g_mean_mag AS gmag,g.ruwe"""
query=f"""SELECT {cols} FROM gaiadr4.vari_eclipsing_binary AS v JOIN gaiadr4.gaia_source AS g ON v.source_id=g.source_id WHERE v.g_median<13.5 AND g.phot_g_mean_mag<12.5 AND v.frequency>=0.06666666666666 AND v.frequency<=1 AND v.derived_primary_ecl_depth>=0.005 AND v.derived_secondary_ecl_depth>=0.005"""
def request(q,name):
    (L/(name+'.sql')).write_text(q)
    return tap(q,name)
def upload(ids,q,name):
    job=L/(name+'.job')
    if not job.exists() and not (L/(name+'.csv')).exists():
        data=''.join('<TR><TD>'+str(int(k))+'</TD></TR>' for k in ids)
        xml='<?xml version="1.0"?><VOTABLE xmlns="http://www.ivoa.net/xml/VOTable/v1.3" version="1.3"><RESOURCE><TABLE><FIELD name="sid" datatype="long"/><DATA><TABLEDATA>'+data+'</TABLEDATA></DATA></TABLE></RESOURCE></VOTABLE>'
        params=dict(REQUEST='doQuery',LANG='ADQL',QUERY=q,UPLOAD='targets,param:targets',FORMAT='csv',PHASE='RUN',MAXREC=2000000)
        r=requests.post(base+'async',data=params,files={'targets':('targets.xml',xml,'application/x-votable+xml')},allow_redirects=False,timeout=140)
        if 'Location' not in r.headers:raise ValueError((r.status_code,r.text[-600:]))
        job.write_text(r.headers['Location'])
    return request(q,name)
def nss():
    ids=[r['source_id'] for r in csv.DictReader(open(L/'eb.csv'))]
    print('count',len(ids))
    for k in ['two_body_orbit','two_body_orbit_supp','multiple_orbits','acceleration_astro','acceleration_astro_supp','non_linear_spectro','vim_fl']:
        q=f"SELECT n.source_id,n.solution_type"+(",n.period,n.eccentricity" if 'orbit' in k else "")+f" FROM tap_upload.targets AS u JOIN gaiadr4.nss_{k} AS n ON u.sid=n.source_id"
        try:upload(ids,q,k)
        except Exception as e:print(k,str(e)[:340],flush=True)
if __name__=='__main__':
    request(query,'eb')
    nss()
