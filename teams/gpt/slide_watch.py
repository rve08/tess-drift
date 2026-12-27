from slide_follow import *
done=set()
while True:
    rows=list(csv.DictReader(open('slide_results.csv')))
    for r in rows:
        s=r['source']
        if r['status']!='pass' or s in done:continue
        done.add(s)
        try:run(s,True)
        except Exception as e:print('problem',s,str(e)[:150],flush=True)
    if len(rows)>=len(ids) or Path('slide_end').exists():break
    time.sleep(40)
