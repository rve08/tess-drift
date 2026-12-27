import requests,json,os,time
from concurrent.futures import ThreadPoolExecutor
D='/home/claude/rv/ob/';S=json.load(open(D+'list.json'))
def nm(ra,d):
    h=ra/15;H=int(h);m=(h-H)*60;Mi=int(m);s=int((m-Mi)*60);a=abs(d);De=int(a);return '%02d%02d%02d%s%02d%04.1f'%(H,Mi,s,'-' if d<0 else '+',De,min(59.9,(a-De)*60))
def good(txt,s,rad=30):
    import numpy as np
    use=False;n=0;ra0=0
    for l in txt.split('\n'):
        if l.startswith('#ra='): ra0=float(l.split()[1])*15
        elif l.startswith('#dec='): use=3600*np.hypot((ra0-s['ra'])*np.cos(np.radians(s['dec'])),float(l.split()[1])-s['dec'])<rad
        elif l.startswith('#dataset'): use=False
        elif l and l[0]!='#' and use: n+=1
    return n
def get(s):
    f=D+f"a3/{s['key']}.txt"
    if os.path.exists(f):
        n=good(open(f).read(),s)
        if n>=60: return s['key'],'have',n
    n=s.get('asas') or nm(s['ra'],s['dec']);best=(-1,'');t0=time.time()
    for k in range(4):
        try:
            r=requests.get('https://www.astrouw.edu.pl/cgi-asas/asas_cgi_get_data?%s,asas3'%n.replace('+','%2B'),timeout=90);g=good(r.text,s)
            if g>best[0]: best=(g,r.text)
            if g>=60 and (k>0 or r.text.count('#dataset')<3 or True): break
        except Exception as x: pass
        time.sleep(1.5)
    if best[0]>=0: open(f,'w').write(best[1])
    time.sleep(.5);return s['key'],best[0],'tries %d'%(k+1),round(time.time()-t0)
if __name__=='__main__':
    import shutil
    os.makedirs(D+'a3',exist_ok=True)
    for x in S:
        o='/home/claude/rv/dep/a3/'+x['key']+'.txt'
        if os.path.exists(o) and not os.path.exists(D+'a3/'+x['key']+'.txt'): shutil.copy(o,D+'a3/'+x['key']+'.txt')
        print(*get(x),flush=True)
    print('END',flush=True)
