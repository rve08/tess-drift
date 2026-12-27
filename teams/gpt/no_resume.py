"""Resume the older 3000-star queue serially. Retry transient resets with a bounded delay."""
from no_link import *
targets=[r['source_id'] for r in csv.DictReader(open('no_queue.csv'))]
out=C/'epoch'
for attempt in range(5):
    missing=[s for s in targets if not (out/(s+'.csv')).exists()]
    print('remaining',len(missing),flush=True)
    if not missing:break
    try:batch(missing,out,1)
    except SystemExit:
        if 'ConnectionResetError' not in Path('failed.csv').read_text(encoding='utf8',errors='replace')[-1000:]:raise
        print('Cooldown after batch error',attempt,flush=True)
        time.sleep(120*(attempt+1))
else:print('Stopped after five interruptions',flush=True)

