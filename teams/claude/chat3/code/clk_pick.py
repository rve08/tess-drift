import csv,os,sys,json,numpy as np
sys.path.insert(0,'/home/claude/work/wob');os.chdir('/home/claude/work/wob');from data import cat
B='/home/claude/work/tt/x/transit-trials-main/searches/';f=lambda x:float(x) if x not in('','None',None,'nan') else 0
S={}
for F in('TTS-0074/data/etv_summary.csv','TTS-0060/data/etv_summary.csv','TTS-0090/data/etv_summary.csv'):
    for r in csv.DictReader(open(B+F)):
        n=f(r.get('nsec'));sp=f(r.get('span'));p=f(r.get('p_ptp'))*60;m=f(r.get('p_mede'))*60
        if n>=7 and sp>=1000 and p>=60 and p>5*m:S.setdefault(r['tic'],(p,f(r.get('P_used')) or f(r.get('P_cat')),F[:8]))
for r in csv.DictReader(open(B+'TTS-0002/etv_ranked.csv')):
    n=f(r['p_nsec']);p=f(r['p_ptp_min'])*60
    if n>=7 and p>=60 and p>5*f(r['p_mede_min'])*60:S.setdefault(r['tic'],(p,f(r['period']),'TTS-0002'))
H={r['tic']:r for r in csv.DictReader(open('/home/claude/work/hunt/out2/leads.csv'))}
for t,r in H.items():
    try:a=np.genfromtxt(f'/home/claude/work/hunt/out2/times/{t}.csv',delimiter=',',skip_header=1)
    except Exception:continue
    if a.ndim<2 or len(a)<7 or np.ptp(a[:,1])<1000:continue
    c=np.polyfit(a[:,1],a[:,2],1);d=a[:,2]-np.polyval(c,a[:,1]);p=np.ptp(d)
    if p>=60 and p>5*np.median(abs(np.diff(d))) and float(r['depth_pair'])>.004:S.setdefault(t,(p,float(r['P_pair']),'hunt2'))
new={t:v for t,v in S.items() if t not in cat};import collections
print(len(S),len(new),collections.Counter(v[2] for v in new.values()));json.dump(new,open('/home/claude/work/sc/list.json','w'))
