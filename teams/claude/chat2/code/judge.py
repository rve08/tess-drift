import json,sys,collections
R='/home/claude/rv/';mode=sys.argv[1]
res={}
for f in(['ours0.json','ours1.json'] if mode=='ours' else ['tts.json']): res.update(json.load(open(f)))
N=json.load(open(R+'nss_two_body_orbit.json'));M=json.load(open(R+'nss_multiple_orbits.json'));S={s['tic']:s for s in json.load(open(R+'sample.json'))}
acc={r['source_id']:r['solution_type'] for r in json.load(open(R+'nss_acceleration_astro.json'))+json.load(open(R+'nss_non_linear_spectro.json'))}
g=collections.defaultdict(list)
def fl(x):
    try:return round(float(x),1)
    except:return None
for r in N: g[r['source_id']].append((r['solution_type'],fl(r['period'])))
for r in M: g[r['source_id']].append((r['solution_type'],fl(r['period']),fl(r.get('period2'))))
seen='32000625 396486931 417765877 32150630 32050581 141685465 373915220 26542657 469460566 142154041 30313682 372758722 387901176 150300654 278861826 165310952'.split()
done=[t for t in res if 'skip' not in res[t]];print(mode,'stars',len(res),'searched',len(done),'skipped (<12 visits)',len(res)-len(done))
A=[];B=[]
for t in done:
    r=res[t];m=r.get('more')
    if r['p']<.001 and m and m['p']<.01 and (abs(m['P']/r['Pout']-1)<.15 or (m['P']>1500 and r['Pout']>1500)): A.append(t)
    for w in r['win']:
        if w[5]<.01: B.append((t,w))
def show(t):
    r=res[t];s=S[t];o=g[s['source_id']];return f"{t:>10} n{r['n']} Pin {r['P']:.4f}x{r['mult']} nh{r['nh']} Kin {r['Kin']} G {float(s['phot_g_mean_mag']):.1f} ruwe {float(s['ruwe'] or 0):.1f} | Pout {r['Pout']:.0f} e {r['e']} chi {r['c0']:.0f}->{r['c1']:.0f} p {r['p']:.4f} rival {r['rP']:.0f} ({r['rc']:.0f}) more {(round(r['more']['P']),round(r['more']['p'],4)) if 'more' in r else ''} | win {[(w[0],round(w[1]),w[2],round(w[5],4)) for w in r['win']]} | Gaia {o} {acc.get(s['source_id'],'')} {'*SEEN*' if t in seen else ''}"
print('\nVELOCITY LEADS',len(A));[print(show(t)) for t in sorted(A,key=lambda t:res[t]['p'])]
print('\nTIMING-SUPPORTED',len(B));[print(show(t)) for t in sorted({b[0] for b in B},key=lambda t:min(w[5] for w in res[t]['win'])) if t not in A]
print('\nNEAR MISSES p<0.005');[print(show(t)) for t in sorted(done,key=lambda t:res[t]['p']) if res[t]['p']<.005 and t not in A and t not in {b[0] for b in B}]
json.dump(dict(A=A,B=sorted({b[0] for b in B})),open(f'judge_{mode}.json','w'))
