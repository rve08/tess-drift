"""Download Gaia DR4 single RVS speeds for the Orbital-type lead candidates."""
import concurrent.futures as cf, io, pathlib, time, zipfile
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "more_giants" / "rvs"
OUT.mkdir(parents=True, exist_ok=True)
IDS = ["5234355915860045568", "5934338136582685056", "4072838768640644480",
       "4675411792525569280", "5843371042809391744", "5933194270923372288"]


def one(sid):
    dest = OUT / f"{sid}.csv"
    if dest.exists() and dest.stat().st_size > 500:
        return sid, "cached", dest.stat().st_size
    for k in range(4):
        try:
            r = requests.get("https://gea.esac.esa.int/data-server/data",
                             params={"ID": sid, "RELEASE": "Gaia DR4",
                                     "RETRIEVAL_TYPE": "EPOCH_PARAMETERS_RVS_SINGLE",
                                     "FORMAT": "csv"}, timeout=120)
            if r.status_code == 200 and r.content[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(r.content))
                names = [n for n in z.namelist() if n.endswith(".csv")]
                if names:
                    dest.write_bytes(z.read(names[0]))
                    return sid, "zip", dest.stat().st_size
            if r.status_code == 200 and len(r.content) > 500:
                dest.write_bytes(r.content)
                return sid, "csv", dest.stat().st_size
            print(sid, r.status_code, r.text[:100], flush=True)
        except Exception as e:
            print(sid, repr(e)[:100], flush=True)
        time.sleep(4 * (k + 1))
    return sid, "failed", 0


with cf.ThreadPoolExecutor(max_workers=6) as ex:
    for x in ex.map(one, IDS):
        print(x, flush=True)
