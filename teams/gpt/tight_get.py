import length_tap as lt, des_get as dg, csv,json,sys
from pathlib import Path
D=dg.D=lt.L=lt.no_tap.C=Path('cache/tight');D.mkdir(exist_ok=True)
def read(n):return list(csv.DictReader(open(D/(n+'.csv'))))
def pick():return sorted({r['source_id']:r for r in read('sample')}.values(),key=lambda r:int(r['source_id']))
dg.pick=pick
if __name__=='__main__':
 a=[]
 for name in ['two_body_orbit','two_body_orbit_supp','multiple_orbits','second']:
    q=Path('cache/desert/'+name+'.sql').read_text()
    col='n.period2' if name=='second' else 'n.period'
    sql=q.split(',g.ra AS')[0]+' FROM '+q.split('FROM ')[1].split(' JOIN gaiadr4.gaia_source')[0]+' WHERE '+col+' BETWEEN 5 AND 40 AND '+col+'*v.frequency>=4.5'
    lt.request(sql,name)
    b=read(name);print(name,len(b),flush=True)
    for r in b:
        if name=='second':
            for k in list(r):
                if k.endswith('2') and k[:-1] in r:r[k[:-1]]=r[k]
        a.append(dict(r,table=name))
 sql='SELECT g.source_id,g.ra AS ra_g,g.dec AS dec_g,g.phot_g_mean_mag AS gmag,g.tentative_parallax_bias AS bias_g,g.parallax AS px_g FROM tap_upload.targets AS u JOIN gaiadr4.gaia_source AS g ON u.sid=g.source_id'
 lt.upload(sorted(set(r['source_id'] for r in a)),sql,'gs')
 gs={r['source_id']:r for r in read('gs')}
 a=[{**r,**gs[r['source_id']]} for r in a]
 with open(D/'sample.csv','w',newline='') as h:
    w=csv.DictWriter(h,fieldnames=list(dict.fromkeys(k for r in a for k in r)));w.writeheader();w.writerows(a)
 dg.mast()
