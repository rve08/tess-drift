# All arXiv papers on doubly eclipsing / quadruple eclipsing stars -> text -> list of every TIC number and coordinate-style name in them.
import re,time,os,json,subprocess,requests,csv
Q=['all:"doubly eclipsing"','all:"eclipsing quadruple"','all:"quadruple star candidates"','ti:quadruple AND all:TESS','ti:quadruple AND all:eclipsing','abs:"2+2" AND abs:quadruple','ti:"extra-physics"','abs:"multiply eclipsing"','ti:quintuple AND all:eclipsing','ti:sextuple AND all:eclipsing','au:Zasche AND all:quadruple','au:Kostov AND all:quadruple','au:Vaessen','abs:"blended eclipsing binaries" AND abs:quadruple','ti:"triple" AND abs:"TESS" AND abs:"eclipsing" AND abs:"catalog"','ti:"triply eclipsing"','au:Rowan AND ti:"eclipsing binaries"']
S={}
for q in Q:
    for k in range(4):
        r=requests.get('https://export.arxiv.org/api/query',params=dict(search_query=q,start=0,max_results=100,sortBy='submittedDate',sortOrder='descending'),timeout=90)
        if r.ok and '<feed' in r.text:break
        time.sleep(10)
    for e in re.findall(r'<entry>(.*?)</entry>',r.text,re.S):
        i=re.search(r'<id>https?://arxiv.org/abs/(.*?)</id>',e)[1];t=re.sub(r'\s+',' ',re.search(r'<title>(.*?)</title>',e,re.S)[1]);S[re.sub(r'v\d+$','',i)]=t
    time.sleep(3.1)
print(len(S),'papers',flush=True);json.dump(S,open('lit/quad/titles.json','w'),indent=0);n=0
for i,t in S.items():
    f='lit/quad/'+i.replace('/','_')
    if os.path.exists(f+'.txt'):continue
    for k in range(3):
        try:
            r=requests.get('https://export.arxiv.org/pdf/'+i,timeout=120)
            if r.ok and r.content[:4]==b'%PDF':open(f+'.pdf','wb').write(r.content);subprocess.run(['pdftotext','-layout',f+'.pdf',f+'.txt']);os.remove(f+'.pdf');n+=1;break
        except Exception:pass
        time.sleep(6)
    time.sleep(3)
print('downloaded',n,flush=True);T={}
for i,t in S.items():
    f='lit/quad/'+i.replace('/','_')+'.txt'
    if os.path.exists(f):
        s=open(f,errors='ignore').read()
        for x in set(re.findall(r'(?<![\d.])(\d{7,10})(?![\d.])',s)):T.setdefault(str(int(x)),[]).append(i)
json.dump(T,open('lit/quad/numbers.json','w'));print('numbers',len(T))
