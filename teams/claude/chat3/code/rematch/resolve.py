import json,csv,collections,numpy as np,os
T='/home/claude/work/tt/x/transit-trials-main/searches/TTS-0177/data/'
S={r['tic']:r for r in csv.DictReader(open(T+'sample.csv'))};G={r['tic']:float(r['G']) for r in csv.DictReader(open(T+'dr4_ids.csv'))};old={r['tic']:int(r['gid']) for r in csv.DictReader(open(T+'dr4_ids.csv'))}
src=json.load(open('source.json'));by=collections.defaultdict(list)
for r in src:
    if r['phot_g_mean_mag'] and abs(float(r['phot_g_mean_mag'])-G[r['tic']])<.01:by[r['tic']].append(r)
one={t:v[0] for t,v in by.items() if len(v)==1};print('stars',len(G),'resolved',len(one),'none',len(G)-len(by),'ambiguous',sum(len(v)>1 for v in by.values()))
bad=[t for t in one if int(one[t]['source_id'])!=old[t]];print('ids that Transit Trials had wrong:',len(bad),'= %.0f%%'%(100*len(bad)/len(one)))
def tab(n):
    if not os.path.exists(n+'.json'):return []
    return [r for r in json.load(open(n+'.json')) if r['tic'] in one and r['source_id']==one[r['tic']]['source_id']]
acc,two,multi,pair,nl=[tab(n) for n in('acc','two','multi','pair','nonlin')]
theirs_acc={int(r['source_id']) for r in csv.DictReader(open(T+'dr4_nss_acceleration_astro.csv'))};theirs_two={r['tic'] for r in csv.DictReader(open(T+'twobody_match.csv'))}
print('acceleration rows',len(acc),'stars',len({r['tic'] for r in acc}),'| Transit Trials had',len(theirs_acc),'| missed by them',len({r['tic'] for r in acc if int(r['source_id']) not in theirs_acc}))
print('acceleration types',collections.Counter(r['solution_type'] for r in acc));print('multi types',collections.Counter(r['solution_type'] for r in multi));print('pair types',collections.Counter(r['solution_type'] for r in pair));print('two-body types',collections.Counter(r['solution_type'] for r in two))
long_=[]
for r in two:
    if not r['period']:continue
    P=float(r['period']);p=float(S[r['tic']]['P'])
    if P>100 and min(abs(P/(k*p)-1) for k in(.5,1,2))>.02:long_.append(r)
print('long orbits rows',len(long_),'stars',len({r['tic'] for r in long_}),'missed by them',len({r['tic'] for r in long_}-theirs_two),collections.Counter(r['solution_type'] for r in long_))
json.dump(dict(one={t:one[t] for t in one},bad=bad),open('resolved.json','w'));json.dump(long_,open('long.json','w'))
