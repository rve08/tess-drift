from no_tap import *
from no_link import batch
def pieces(a,b):
    if (p:=C/f'v_{a}_{b}.csv').exists():return [p]
    if b-a<=2**52:return []
    l=pieces(a,(a+b)//2);r=pieces((a+b)//2,b)
    return l+r if l and r else []
def cross(p):
    rows={r['source_id']:r for r in csv.DictReader(open(p))}
    name='x'+p.stem[1:]
    job=C/(name+'.job')
    query="""SELECT g.source_id,g.ra,g.dec,g.phot_g_mean_mag,g.bp_rp,c.classifier_best_class_name,e.frequency,g.phot_variable_best_class
FROM tap_upload.targets AS u INNER JOIN gaiadr4.gaia_source AS g ON u.sid=g.source_id
LEFT OUTER JOIN gaiadr4.vari_classifier_result AS c ON u.sid=c.source_id
LEFT OUTER JOIN gaiadr4.vari_eclipsing_binary AS e ON u.sid=e.source_id
LEFT OUTER JOIN gaiadr4.nss_two_body_orbit AS n ON u.sid=n.source_id
WHERE n.source_id IS NULL AND g.phot_g_mean_mag<14.5 AND (c.classifier_best_class_name IN ('ECL','EA_EB','EW') OR c.classifier_best_class_name IS NULL) AND (e.frequency IS NULL OR e.frequency<=0.05)"""
    if not job.exists() and not (C/(name+'.csv')).exists():
        ids=''.join('<TR><TD>'+str(int(k))+'</TD></TR>' for k in rows)
        xml='<?xml version="1.0"?><VOTABLE xmlns="http://www.ivoa.net/xml/VOTable/v1.3" version="1.3"><RESOURCE><TABLE><FIELD name="sid" datatype="long"/><DATA><TABLEDATA>'+ids+'</TABLEDATA></DATA></TABLE></RESOURCE></VOTABLE>'
        params=dict(REQUEST='doQuery',LANG='ADQL',QUERY=query,UPLOAD='targets,param:targets',FORMAT='csv',PHASE='RUN',MAXREC=2000000)
        r=requests.post(base+'async',data=params,files={'targets':('targets.xml',xml,'application/x-votable+xml')},allow_redirects=False,timeout=140)
        if 'Location' not in r.headers:raise ValueError((r.status_code,r.text[-800:]))
        job.write_text(r.headers['Location'])
    result=[]
    for a in csv.DictReader(open(tap(query,name))):
        r=rows[a['source_id']]
        if a['phot_variable_best_class'] not in ['','ECL','EA_EB','EW']:continue
        if not a['classifier_best_class_name'] and float(r['std_dev_mag_g_fov'])<.025:continue
        result.append(dict(r,**a))
    print(p,len(rows),len(result),flush=True)
    return result
def main():
    allrows=[]
    for i in range(12):
        for retry in range(600):
            files=pieces(i*2**59,(i+1)*2**59)
            if files:break
            time.sleep(8)
        if not files:raise TimeoutError(i)
        for f in files:allrows+=cross(f)
        if 'test' in sys.argv:return
    with open(C/'merged.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=allrows[0].keys());w.writeheader();w.writerows(allrows)
    select(C/'merged.csv')
    batch([r['source_id'] for r in csv.DictReader(open('no_queue.csv'))],C/'epoch')
if __name__=='__main__':main()
