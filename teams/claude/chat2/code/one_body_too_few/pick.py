"""the 150 pairs with the best predicted clock"""
import json,numpy as np,os
O=json.load(open('orb.json'));G={r['source_id']:r for r in json.load(open('src.json'))};E={x['source_id']:x for x in json.load(open('/home/claude/rv/nh/eb_all.json'))}
f=lambda v:float(v) if v not in('',None,'null') else np.nan;dep={s['gaia']:s['key'] for s in json.load(open('/home/claude/rv/dep/stars.json')) if s.get('gaia')};R=[]
for r in O:
    s=r['source_id']
    if r['solution_type'] not in('Orbital','AstroSpectroSB1','OrbitalAlternative','AstroSpectroSB2'): continue
    e=E.get(s);g=G.get(s)
    if not e or not g: continue
    P=1/f(e['frequency']);L=f(r['period']);mag=f(g['phot_g_mean_mag']);d1,d2=f(e['d1']),f(e['d2']);pl=f(r['parallax'])-(f(g['tentative_parallax_bias']) if g['tentative_parallax_bias'] else 0);a=f(r['semi_major_axis']);i=np.radians(f(r['inclination']))
    if not(.8<=P<=20 and 7.5<mag<12 and d1>=.08 and d2>=.02 and L>4*P and pl>0 and f(r['significance'])>12): continue
    K=a/pl*np.sin(i)*499.0;ea=np.hypot(f(r['semi_major_axis_error'])/a,f(r['parallax_error'])/pl);dyn=.25*P*P/L/(2*np.pi)*86400*(1-f(r['eccentricity'])**2)**-1.5
    dd=d1 if d2<.05 else (d1+d2)/2;st=.05*P*86400*1e-3*10**(.2*(mag-10))/min(dd,.7)/7
    R.append(dict(gaia=s,key='G'+s,ra=f(g['ra']),dec=f(g['dec']),P=P,G=mag,d1=d1,d2=d2,lap3=L,e3=f(r['eccentricity']),K=K,Krel=ea,dyn=dyn,st=st,score=K/np.hypot(np.hypot(10,st),0.0),sig=f(r['significance']),type=r['solution_type'],dep=s in dep,near=dyn/K))
best={}
for r in sorted(R,key=lambda r:-r['score']):
    if r['near']<.35 and r['gaia'] not in best: best[r['gaia']]=r
B=list(best.values());print(len(R),'with orbit;',len({r['gaia'] for r in R}),'stars;',len(B),'without strong pulling of the third star; K of no.150 %.0f s, score %.0f'%(B[149]['K'],B[149]['score']))
T=B[:150];print('K 10/50/90%',np.percentile([r['K'] for r in T],[10,50,90]).round(),'laps',np.percentile([r['lap3'] for r in T],[10,50,90]).round(),'already with light',sum(r['dep'] for r in T),'263306118/130734172:',[ (r['gaia'],round(r['K'])) for r in T if r['gaia'] in('')])
json.dump(T,open('list.json','w'))
