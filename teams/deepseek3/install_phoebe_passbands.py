from pathlib import Path
import os
os.environ["PHOEBE_ENABLE_ONLINE_PASSBANDS"] = "TRUE"
import phoebe_env
import phoebe

ROOT = Path(__file__).resolve().parent
for pb in ["TESS:T", "ZTF:g", "ZTF:r"]:
    print("downloading", pb, flush=True)
    try:
        r = phoebe.download_passband(pb, local=True)
        print(" result", r, flush=True)
    except Exception as exc:
        print(" FAILED", type(exc).__name__, exc, flush=True)
print("installed:", phoebe.list_installed_passbands())
