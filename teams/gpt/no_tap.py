from pathlib import Path
import requests,time,csv,sys,math
C=Path('cache/noorbit');C.mkdir(exist_ok=True,parents=True)
base='https://gea.esac.esa.int/tap-server/tap/'
def tap(q,name,async_=True):
    dest=C/(name+'.csv')
    if dest.exists():return dest
    params=dict(REQUEST='doQuery',LANG='ADQL',QUERY=q,FORMAT='csv',MAXREC=2000000)
    if async_:
        job=C/(name+'.job')
        if not job.exists():
            r=requests.post(base+'async',data=dict(params,PHASE='RUN'),allow_redirects=False,timeout=100)
            if 'Location' not in r.headers:raise ValueError((r.status_code,r.text[:600]))
            job.write_text(r.headers['Location'])
        url=job.read_text().strip()
        assert url.startswith(('https://gea.esac.esa.int/','http://gea.esac.esa.int/'))
        print(url,flush=True)
        for k in range(360):
            r=requests.get(url+'/phase',timeout=80);r.raise_for_status()
            status=r.text.strip()
            if k%6==0:print(status,flush=True)
            if status=='COMPLETED':break
            if status in ('ERROR','ABORTED'):raise ValueError(requests.get(url+'/error',timeout=40).text[:1200])
            time.sleep(8)
        else:raise TimeoutError(name)
        r=requests.get(url+'/results/result',timeout=500)
    else:r=requests.post(base+'sync',data=params,timeout=180)
    if r.status_code!=200 or r.content.strip().startswith(b'<'):raise ValueError((r.status_code,r.text[:2400]))
    dest.write_bytes(r.content)
    print(name,len(r.content),flush=True)
    return dest
qry="""SELECT g.source_id,g.ra,g.dec,g.phot_g_mean_mag,g.bp_rp,v.num_selected_g_fov,v.median_mag_g_fov,v.max_mag_g_fov,v.skewness_mag_g_fov,v.std_dev_mag_g_fov,v.mad_mag_g_fov,v.abbe_mag_g_fov,v.std_dev_mag_bp,v.std_dev_mag_rp,c.classifier_best_class_name,e.frequency
FROM gaiadr4.vari_summary AS v JOIN gaiadr4.gaia_source AS g ON v.source_id=g.source_id
LEFT OUTER JOIN gaiadr4.vari_classifier_result AS c ON v.source_id=c.source_id
LEFT OUTER JOIN gaiadr4.vari_eclipsing_binary AS e ON v.source_id=e.source_id
LEFT OUTER JOIN gaiadr4.nss_two_body_orbit AS n ON v.source_id=n.source_id
WHERE n.source_id IS NULL AND g.phot_g_mean_mag<14.5 AND v.num_selected_g_fov>=30 AND v.median_mag_g_fov<15 AND v.max_mag_g_fov-v.median_mag_g_fov>=0.12 AND v.mad_mag_g_fov<0.065 AND v.skewness_mag_g_fov>1 AND v.abbe_mag_g_fov<1.2 AND (c.classifier_best_class_name IN ('ECL','EA_EB','EW') OR (c.classifier_best_class_name IS NULL AND v.std_dev_mag_g_fov>=0.025)) AND (e.frequency IS NULL OR e.frequency<=0.05)"""
def select(file):
    groups=[{},{}]
    for r in csv.DictReader(open(file,encoding='utf-8-sig')):
        f=lambda k:float(r[k+'_mag_g_fov'])
        col=1/(1+abs(float(r['std_dev_mag_bp'])-float(r['std_dev_mag_rp']))/.03) if r['std_dev_mag_bp'] and r['std_dev_mag_rp'] else .5
        r['score']=math.sqrt(min(int(r['num_selected_g_fov']),200))*min(f('max')-f('median'),.8)*min(f('skewness'),6)/((.01+f('mad'))*(.25+f('abbe')))*min(1,f('std_dev')/.06)*col
        groups[bool(r['classifier_best_class_name'])][r['source_id']]=r
    key=lambda r:(-r['score'],int(r['source_id']))
    a,b=[sorted(g.values(),key=key) for g in groups]
    print('pools',len(a),len(b))
    q=sorted(a[:max(1500,3000-len(b))]+b[:max(1500,3000-len(a))],key=key)
    if len(q)!=3000:raise ValueError('small pool')
    with open('no_queue.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=q[0].keys());w.writeheader();w.writerows(q)
if __name__=='__main__':select(tap(qry,'parent'))

