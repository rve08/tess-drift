"""Candidate DR4 ids for each Transit Trials pair: every multiple of 128 that rounds to their stored value. The right one has their G magnitude."""
import csv,json
T='/home/claude/work/tt/x/transit-trials-main/searches/TTS-0177/data/'
R=list(csv.DictReader(open(T+'dr4_ids.csv')));S={r['tic']:r for r in csv.DictReader(open(T+'sample.csv'))};I={r.get('tic') or r.get('ID') or list(r.values())[0]:r for r in csv.DictReader(open(T+'tic_info.csv'))}
print(len(R),len(S),len(I),list(next(iter(S.values())).items()),list(next(iter(I.values())).items()))
C=[]
for r in R:
    g=int(r['gid'])
    for d in range(-1024,1025,128):
        if int(float(g+d))==g:C.append((r['tic'],g+d,float(r['G'])))
print('candidates',len(C),'per star max',max(sum(1 for c in C if c[0]==t) for t in list(S)[:300]))
json.dump(C,open('cand.json','w'))
