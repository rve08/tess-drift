"""Sleep until the ASAS-SN anonymous quota resets (00:00 UTC), then download."""
import datetime
import pathlib
import subprocess
import sys
import time

TEAM = pathlib.Path(__file__).resolve().parent
target = datetime.datetime(2026, 12, 26, 0, 0, 10, tzinfo=datetime.timezone.utc)
while True:
    now = datetime.datetime.now(datetime.timezone.utc)
    left = (target - now).total_seconds()
    if left <= 0:
        break
    print("waiting", round(left, 1), "s until", target.isoformat(), flush=True)
    time.sleep(min(60, left))
print("quota reset passed; starting downloads", flush=True)
r = subprocess.call([sys.executable, str(TEAM / "new_hidden_asassn.py")])
print("asassn exit", r, flush=True)
sys.exit(r)
