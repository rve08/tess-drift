"""Resume the no-orbit batch, reserving one ESA slot while the length queries run."""
from no_link import *
targets=[r['source_id'] for r in csv.DictReader(open('no_queue.csv')) if not (C/'epoch'/(r['source_id']+'.csv')).exists()]
while targets:
    if Path('cache/length/serial.done').exists() or time.time()-Path('cache/length').stat().st_mtime>7200:
        batch(targets,C/'epoch',2);break
    batch(targets[:6],C/'epoch',1)
    targets=targets[6:]
