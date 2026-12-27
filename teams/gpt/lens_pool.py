from lens_viz2 import *
import zipfile,io,collections,numpy as np
def published():
    z=zipfile.ZipFile('../grok/cache/novelty_four/zenodo/74_star_pairs_changing_eclipses.zip')
    ids={}
    for n in z.namelist():
        if 'table1_' in n or 'table2_' in n:
            for a in csv.DictReader(io.StringIO(z.read(n).decode('utf-8-sig'))):ids[a['gaia_dr4_id']]=a['tic']
    assert len(ids)==95
    for line in Path('../claude/chat2/depth_25_years.md').read_text(encoding='utf8').splitlines():
        m=re.match(r'\| (\d+) \((\d+)\) \|',line)
        if m:ids[m[2]]=m[1]
    return ids
def pool():
    ex=published()
    sols=collections.defaultdict(list);nss=set()
    for name in ['two_body_orbit','two_body_orbit_supp','multiple_orbits','acceleration_astro','acceleration_astro_supp','non_linear_spectro','vim_fl']:
        for row in csv.DictReader(open(L/(name+'.csv'))):
            u=row['source_id'];nss.add(u)
            p=float(row.get('period') or 0);e=min(.9,float(row.get('eccentricity') or 0))
            if 'orbit' in name and p<4/float(eb[u]['frequency']):continue
            if 'orbit' not in name and name=='vim_fl':continue
            sols[u].append((p,e,row['solution_type']))
    for r in csv.DictReader(open('../claude/shared/speed_leads_without_gaia_orbit.csv')):
        u=r['gaia_dr4']
        if u in eb and float(r['lap_guess_d'])>=4/float(eb[u]['frequency']):sols[u].append((float(r['lap_guess_d']),min(.9,float(r['stretch_guess'] or 0)),'RVresidual'))
    out=[];ctr=[];pos=[]
    for u,r in eb.items():
        p=1/float(r['frequency']);w=float(r['dur1']);h=float(r['dur2'])
        if u not in ex and (max(w,h)>=.23 or w+h>=.36 or min(w,h)<=0):continue
        def rate(v):
            P,e,kind=v
            return p/(P**2*(1-e*e)**1.5) if P>0 else p*1e-14
        if u in ex:arr=pos
        elif sols[u]:arr=out
        elif u not in nss and float(r['ruwe'] or 100)<1.2:arr=ctr
        else:continue
        v=max(sols[u],key=rate) if sols[u] else (0,0,'none')
        arr.append(dict(r,inner=p,outer=v[0],ecc=v[1],kind=v[2],rate=rate(v),group='test' if arr is pos else 'control' if arr is ctr else 'survey'))
    out.sort(key=lambda r:(-r['rate'],r['source_id']))
    pos.sort(key=lambda r:(ex[r['source_id']]!='450662599',r['source_id']))
    np.random.default_rng(501).shuffle(ctr)
    print('excluded set',len(ex),'in sample',len(pos),'survey',len(out),'south',sum(float(r['dec'])<0 for r in out),'controls',len(ctr),'kinds',collections.Counter(r['kind'] for r in out),flush=True)
    return pos+out+ctr
def save(path,rows):
    with open(path,'w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def cross(rows,start=0):
    dest=L/('x'+str(start)+'_'+str(len(rows))+'.txt')
    records=[]
    for k in range(2):
        try:
            if not dest.exists():
                d=req(rows,1)
                if len(table(d))<len(rows)*.8:raise ValueError((len(table(d)),d[-120:]))
                dest.write_bytes(d)
            records=table(dest.read_bytes())
            break
        except Exception as e:print('viz error',start,str(e)[:180],flush=True);time.sleep(2)
    if not records and len(rows)>20:
        n=len(rows)//2
        return cross(rows[:n],start)+cross(rows[n:],start+n)
    match=collections.defaultdict(list)
    for r in records:
        i=int(r['_q'])-1
        if i>=len(rows):continue
        a=rows[i]
        try:
            d=3600*math.hypot((float(r['RAJ2000'])-float(a['ra']))*math.cos(float(a['dec'])*math.pi/180),float(r['DEJ2000'])-float(a['dec']))
            if d<3 and abs(float(r['Tmag'])-float(a['gmag']))<3:match[i].append((d,r['TIC'].strip()))
        except ValueError:pass
    z=[]
    for i,a in enumerate(rows):
        if i not in match:
            err(a['source_id'],'length TIC','no clean match within 3 arcsec');continue
        d,tic=min(match[i]);z.append(dict(a,tic=tic,sep=d))
    print(start,len(rows),len(z),flush=True)
    return z
def main():
    a=pool();save('length_pool.csv',a)
    z=[];ex=published();seen=set()
    for i in range(0,len(a),300):
        for r in cross(a[i:i+300],i):
            if r['tic'] in seen:continue
            if r['tic'] in ex.values():r['group']='test'
            seen.add(r['tic']);z.append(r)
        save(L/'tic_temp.csv',z);(L/'tic_temp.csv').replace(L/'matched.csv')
    print('completed',len(z),flush=True)
if __name__=='__main__':main()
