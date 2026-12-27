# build data/<name>_urls.json step by step, saving after every batch
import csv,os,sys,json,time;sys.path.insert(0,'claude');import pipeline as p
for name in sys.argv[1:]:
    fn=f'data/{name}_urls.json';U=json.load(open(fn)) if os.path.exists(fn) else {}
    rows=[r['tic'] for r in csv.DictReader(open(f'data/{name}.csv')) if r['tic'] not in U]
    for i in range(0,len(rows),10):
        q=p.query(rows[i:i+10]);U.update({str(k):sorted(v) for k,v in q.items()});json.dump(U,open(fn,'w'));print(name,len(U),time.strftime('%H:%M:%S'),flush=True)
print('ALLDONE',flush=True)
