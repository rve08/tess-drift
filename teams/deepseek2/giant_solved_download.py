"""Download Gaia DR4 single RVS speeds and epoch astrometry for the giant C."""
import io, pathlib, time, zipfile
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "giant_solved"
OUT.mkdir(parents=True, exist_ok=True)
SID = "5593826360487373696"
PRODUCTS = [("EPOCH_PARAMETERS_RVS_SINGLE", "RVS_SINGLE"),
            ("EPOCH_ASTROMETRY", "ASTROMETRY"),
            ("EPOCH_PHOTOMETRY", "PHOTOMETRY")]

def fetch(retr, tag):
    dest = OUT / f"{SID}_{tag}.csv"
    if dest.exists() and dest.stat().st_size > 1000:
        print("exists", dest.name, dest.stat().st_size, flush=True); return
    params = {"ID": SID, "RELEASE": "Gaia DR4", "RETRIEVAL_TYPE": retr,
              "FORMAT": "csv", "DATA_STRUCTURE": "DATAMODEL_STANDARD"}
    for attempt in range(6):
        try:
            t0 = time.time()
            r = requests.get("https://gea.esac.esa.int/data-server/data", params=params,
                             timeout=(30, 300))
            print(tag, r.status_code, len(r.content), r.content[:4],
                  round(time.time() - t0, 1), flush=True)
            if r.ok and r.content[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(r.content))
                names = [n for n in z.namelist() if not n.endswith("/")]
                csvs = [n for n in names if n.lower().endswith(".csv") or n.lower().endswith(".xml") or n.lower().endswith(".fits")]
                print("zip", names[:10], flush=True)
                if csvs:
                    dest.write_bytes(z.read(csvs[0]))
                    print("wrote", dest.name, dest.stat().st_size, csvs[0], flush=True); return
            elif r.ok and len(r.content) > 1000:
                dest.write_bytes(r.content)
                print("wrote", dest.name, dest.stat().st_size, flush=True); return
            else:
                print("bad", r.status_code, r.text[:200], flush=True)
        except Exception as exc:
            print("exc", repr(exc)[:300], flush=True)
        time.sleep(4 * (attempt + 1))
    print("FAILED", tag, flush=True)

if __name__ == "__main__":
    for retr, tag in PRODUCTS:
        fetch(retr, tag)
