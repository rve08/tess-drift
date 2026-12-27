from des_tap import *
import length_tap as lt
def run():
    no_tap.C=D;lt.L=D
    job=(D/'two_body_orbit.job').read_text().strip()
    if job.startswith('https://gea.esac.esa.int/'):
        print(requests.get(job+'/error',timeout=40).text[-600:],flush=True)
    q=(D/'two_body_orbit.sql').read_text()
    sql=q.split(',g.ra AS')[0]+' FROM '+q.split('FROM ')[1].split(' JOIN gaiadr4.gaia_source')[0]+' WHERE '+q.split('WHERE ')[1]
    f=lt.request(sql,'inner_join')
    a=list(csv.DictReader(open(f)))
    print('join',len(a),flush=True)
    sql='SELECT g.source_id,g.ra AS '+q.split(',g.ra AS ')[1].split('FROM')[0]+'FROM tap_upload.targets AS u JOIN gaiadr4.gaia_source AS g ON u.sid=g.source_id'
    f=lt.upload([r['source_id'] for r in a],sql,'gs')
    gs={r['source_id']:r for r in csv.DictReader(open(f))}
    data=[dict(r,**{k:v for k,v in gs[r['source_id']].items() if k!='source_id'}) for r in a]
    with open(D/'two_body_orbit.csv','w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=data[0]);w.writeheader();w.writerows(data)
if __name__=='__main__':run()
