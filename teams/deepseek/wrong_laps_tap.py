"""65-ds-a: Gaia DR4 TAP helper: async UWS job with polling and a disk cache."""
from __future__ import annotations

import pathlib
import re
import time

import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "wrong_laps"
OUT.mkdir(parents=True, exist_ok=True)
BASE = "https://gea.esac.esa.int/tap-server/tap"


def _jobid(text: str) -> str:
    m = re.search(r"<uws:jobId>(?:<!\[CDATA\[)?([^<\]\s]+)", text)
    if not m:
        raise RuntimeError("no job id: " + text[:300])
    return m.group(1)


def tap(sql: str, name: str, max_wait: int = 1800, submit_tries: int = 12) -> str:
    """Submit an async ADQL query, poll it, save the CSV result under cache/wrong_laps."""
    dest = OUT / name
    if dest.exists() and dest.stat().st_size > 10:
        return dest.read_text(encoding="utf-8")
    jid = None
    for k in range(submit_tries):
        try:
            r = requests.post(
                BASE + "/async",
                data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql},
                timeout=(15, 120),
            )
            if r.status_code in (200, 303):
                jid = _jobid(r.text)
                print(name, "submitted", jid, flush=True)
                break
            print("submit retry", name, k, r.status_code, r.text[:150], flush=True)
        except Exception as exc:  # noqa: BLE001
            print("submit err", name, k, repr(exc)[:160], flush=True)
        time.sleep(5 + 2 * k)
    if not jid:
        raise RuntimeError("could not submit " + name)
    t0 = time.time()
    while time.time() - t0 < max_wait:
        time.sleep(2.5)
        try:
            ph = requests.get(f"{BASE}/async/{jid}/phase", timeout=30).text.strip()
        except Exception as exc:  # noqa: BLE001
            print("poll err", name, repr(exc)[:120], flush=True)
            continue
        if ph in ("COMPLETED", "ERROR", "FAILED", "ABORTED"):
            if ph != "COMPLETED":
                err = requests.get(f"{BASE}/async/{jid}/error", timeout=30).text
                raise RuntimeError(f"{name} {ph}: {err[:800]}")
            print(name, "completed after", round(time.time() - t0, 1), "s", flush=True)
            break
        if int(time.time() - t0) % 60 < 3:
            print(name, ph, round(time.time() - t0, 1), flush=True)
    else:
        raise RuntimeError(f"timeout {name} {jid}")
    rr = requests.get(f"{BASE}/async/{jid}/results?format=csv", timeout=600)
    if rr.status_code != 200 or len(rr.text) < 5:
        raise RuntimeError(f"result {name} {rr.status_code} {rr.text[:300]}")
    dest.write_text(rr.text, encoding="utf-8")
    print(name, "saved", len(rr.text), "bytes", flush=True)
    return rr.text


if __name__ == "__main__":
    import sys

    if len(sys.argv) == 3:
        print(tap(sys.argv[1], sys.argv[2])[:2000])
