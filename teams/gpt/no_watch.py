"""Incremental, idempotent scorer. Stops on paused download, completion, or stale data."""
from no_score import *
from datetime import datetime
folder=C/'epoch'
while True:
    paths=list(folder.glob('*.csv'))
    for f in paths:
        process(f.stem,f)
    for u,f in controls.items():process(u,f)
    print(datetime.now(),len(paths),'files',flush=True)
    file=Path('no_match.log')
    if len(paths)>=3000 or time.time()-file.stat().st_mtime>480 or 'STOP ' in file.read_text(encoding='utf-8-sig',errors='ignore'):break
    time.sleep(60)
summary()
