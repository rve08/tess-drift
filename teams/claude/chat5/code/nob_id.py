import sys,csv,json,time,os,numpy as np;sys.path.insert(0,'code')
from gq import q
Z=json.load(open('/mnt/user-data/outputs/chat5/laps_nobody_has_frozen_3.json'));T=list(Z['stars'])+list(Z['extra']);R={r['tic']:r for r in csv.DictReader(open('nob/stars.csv'))};F='nob/ids.csv';H={}
if os.path.exists(F):H={r['tic']:r for r in csv.DictReader(open(F))}
for i in range(0,len(T),5):
    B=[t for t in T[i:i+5] if t not in H]
    if not B:continue
    w=' or '.join(f"1=contains(point(ra,dec),circle({R[t]['ra']},{R[t]['dec']},0.0015))" for t in B)
    for _ in range(6):
        a=q(f"select source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,parallax_error,ruwe from gaiadr4.gaia_source where {w}")
        if hasattr(a,'columns'):break
        time.sleep(5)
    else:print('failed',B,str(a)[-200:]);continue
    for t in B:
        d=np.hypot((a.ra.astype(float)-float(R[t]['ra']))*np.cos(np.radians(float(R[t]['dec']))),a.dec.astype(float)-float(R[t]['dec']))*3600;m=a[(d<5)].copy();m['d']=d[d<5]
        if not len(m):print(t,'none');continue
        m=m.sort_values('phot_g_mean_mag');sid=str(int(m['source_id'].values[0]));m=m.iloc[0];H[t]=dict(tic=t,gaia=sid,G=m.phot_g_mean_mag,bp_rp=m.bp_rp,plx=m.parallax,plx_err=m.parallax_error,ruwe=m.ruwe,sep=round(float(m.d),2),near=int((d<5).sum()));0
    W=csv.DictWriter(open(F,'w'),['tic','gaia','G','bp_rp','plx','plx_err','ruwe','sep','near']);W.writeheader();W.writerows(H.values())
print(len(H),len(T))
