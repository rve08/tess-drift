from tight_report import *
def read(f):return list(csv.DictReader(open(f)))
pix=read('tight_pixels.csv');gs={r['source_id']:r for r in read('cache/tight/gs.csv')}
for r in a:
 r.update(pixel_max='',nearest_arcsec='',max_neighbor_flux_ratio='',review='')
 if r not in best[:5]:continue
 s=r['source_id'];g=gs[s];q=[]
 for z in read('cache/tight/near.csv'):
    if z['source_id']==s:continue
    dist=3600*math.hypot((float(z['ra'])-float(g['ra_g']))*math.cos(math.radians(float(g['dec_g']))),float(z['dec'])-float(g['dec_g']))
    if dist<30:q.append((dist,10**(-.4*(float(z['phot_g_mean_mag'])-float(g['gmag'])))))
 r.update(pixel_max=max(float(z['offset']) for z in pix if z['i']==r['i']),nearest_arcsec=min((x for x,y in q),default=''),max_neighbor_flux_ratio=max((y for x,y in q),default=''),review={'262':'priority candidate','238':'weak candidate, sampling warning'}.get(r['i'],'failed timing cuts'))
 print(r['i'],np.round(sorted(q),4))
with open('tightest_triples.csv','w',newline='') as h:
 w=csv.DictWriter(h,fieldnames=a[0]);w.writeheader();w.writerows(a)
print('stable below',sum(val(r,'P')<21.8 for r in stable))
