from hist import *
O=json.load(open(D+'old2.json'));fl=lambda m:1-10**(-.4*m);TR=json.load(open(D+'trends.json'))
VV=json.load(open(D+'asasV.json'))
L=[]
for k,r in O.items():
    if 'fail' in r: continue
    s=SB[k]
    if VV.get(k) is None or VV[k]<(s.get('G',s.get('V')))-.35: continue     # a brighter neighbour sits in the old picture
    seen=r['gain']>max(r['luck']*1.3,r['luck']+12);a=r['a'] if seen else r['z'];d=r['dep'];g=[fl(s['d1']),fl(s['d2'])] if s['part']=='A' and s.get('d1') else [np.nan]*2
    # Gaia's main eclipse can be our second
    q=dict(key=k,part=s['part'],lap3=s.get('lap3'),mag=s.get('G',s.get('V')),P=r['P'],seen=seen,gain=r['gain'],luck=r['luck'],off=r['offhalf'],offh=r['offh'],n=a['n'],asas=[a['s'][i]*d[i] for i in(0,1)],e=[max(a['e'][i]*d[i],a['sg']/np.sqrt(max(a['n'][i],1))) for i in(0,1)],tess=d,gaia=g,ref=r['ref'],H=[(h['s'][0]*d[0],h['e'][0]*d[0],h['s'][1]*d[1],h['e'][1]*d[1]) for h in r['H']],V=r['n']);L.append(q)
json.dump(L,open(D+'old2rows.json','w'))
S=[q for q in L if q['seen'] and min(q['n'])>=5]
R=np.array([[np.log(max(q['asas'][i],2e-3)/q['tess'][i]) for i in(0,1)] for q in S]);print(len(L),'pairs;',len([q for q in L if q['seen']]),'eclipses found in the old light by themselves; place in the lap off by more than half an eclipse:',sum(abs(q['off'])>.5 for q in L if q['seen']))
print('ln(old/TESS): main median %.2f (16-84: %.2f..%.2f), second %.2f (%.2f..%.2f)'%(np.median(R[:,0]),*np.percentile(R[:,0],[16,84]),np.median(R[:,1]),*np.percentile(R[:,1],[16,84])))
G=[q for q in S if q['gaia'][0]>.02];Rg=np.array([[np.log(max(q['asas'][i],2e-3)/max(q['gaia'][i],2e-3)) for i in(0,1)] for q in G]);print('ln(old/Gaia): main %.2f (%.2f..%.2f), second %.2f (%.2f..%.2f)'%(np.median(Rg[:,0]),*np.percentile(Rg[:,0],[16,84]),np.median(Rg[:,1]),*np.percentile(Rg[:,1],[16,84])))
f=lambda a:'%.3f/%.3f'%tuple(a)
def pr(q,x=''): print(q['key'],q['part'],'P %.3f lap3 %s mag %.1f n %s'%(q['P'],q['lap3'] and round(q['lap3']),q['mag'],q['n']),'seen' if q['seen'] else 'NOT SEEN','gain %.0f luck %.0f off %.1f half'%(q['gain'],q['luck'],q['off']),'| old',f(q['asas']),'+-',f(q['e']),'TESS(%s)'%q['ref'],f(q['tess']),'Gaia',f(q['gaia']),'| halves',' '.join('%.3f/%.3f'%(h[0],h[2]) for h in q['H']),x)
print('\nA. NOT SEEN although TESS depth is more than 5 errors');
for q in sorted(L,key=lambda q:-q['tess'][0]/q['e'][0]):
    if not q['seen'] and q['tess'][0]>5*q['e'][0] and min(q['n'])>=4: pr(q)
print('\nB. SEEN, both eclipses shallower or deeper against TESS and Gaia than the crowd')
mt,mg=np.median(R,0),np.median(Rg,0);o=[]
for q in S:
    A=q['asas'];sg=[np.hypot(q['e'][i]/max(A[i],.3*q['tess'][i]),[.13,.2][i]) for i in(0,1)]
    z=[(np.log(max(A[i],2e-3)/q['tess'][i])-mt[i])/sg[i] for i in(0,1)];y=[(np.log(max(A[i],2e-3)/max(q['gaia'][i],2e-3))-mg[i])/sg[i] if q['gaia'][0]>.02 else np.nan for i in(0,1)]
    v=[x for x in z+y if np.isfinite(x)]
    if all(x>1.2 for x in v) or all(x<-1.2 for x in v): o.append((min(abs(x) for x in v),q,v))
for s,q,v in sorted(o,key=lambda v:-v[0]): pr(q,'z '+' '.join('%.1f'%x for x in v))
