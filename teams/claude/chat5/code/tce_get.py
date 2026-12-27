import re,os,requests,sys
from concurrent.futures import ThreadPoolExecutor
H=open('/root/work/lists/tce.html',errors='ignore').read();U=sorted(set(re.findall(r'href="([^"]*tce[^"]*csv[^"]*)"',H)));print(len(U),'tables')
def g(u):
    f='/root/work/lists/tce/'+u.split('/')[-1]
    if os.path.exists(f) and os.path.getsize(f)>1000:return 1
    for k in range(4):
        try:
            r=requests.get('https://archive.stsci.edu'+u,timeout=180)
            if r.ok and len(r.content)>1000:open(f,'wb').write(r.content);return 1
        except Exception as x:pass
    print('FAILED',u);return 0
with ThreadPoolExecutor(3) as p:print(sum(p.map(g,U)),'saved')
