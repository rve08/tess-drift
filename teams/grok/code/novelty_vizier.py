"""Harvard VizieR VSX/TIC/Gaia cone searches. CDS VizieR returned 404 earlier."""
from __future__ import annotations

import time
import urllib.error
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "novelty" / "vizier_harvard"
CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "tess-drift-grok-novelty/1.0 (academic literature check)"}

STARS = [
    (165310952, 299.242957, 54.799551),
    (358018610, 126.191590, 84.013188),
    (350622185, 87.540954, -56.806209),
    (298264838, 247.698139, 54.901002),
    (177118376, 104.303159, -66.280067),
    (55746262, 74.904424, -60.954092),
    (26542657, 291.906075, 50.423939),
    (102929927, 131.928810, 71.260147),
    (280321964, 41.574241, 70.718893),
    (141685465, 90.404335, -73.474785),
    (260502102, 96.515544, -59.016248),
    (373915220, 81.752593, -67.994387),
    (32000625, 55.988009, -71.478952),
    (377278259, 343.163145, 67.178380),
    (289722957, 274.180404, 53.246536),
    (159298033, 229.489577, 83.859443),
]


def fetch(url, dest, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            dest.write_bytes(raw)
            return resp.status, raw.decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        dest.write_text(f"HTTP {exc.code}\n{body[:3000]}", encoding="utf-8")
        return exc.code, body
    except Exception as exc:  # noqa: BLE001
        msg = type(exc).__name__ + ": " + str(exc)
        dest.write_text(msg, encoding="utf-8")
        return None, msg


def main():
    for tic, ra, dec in STARS:
        url = (
            "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx"
            f"&-c={ra}+{dec}&-c.rs=20&-out.max=20"
        )
        status, text = fetch(url, CACHE / f"{tic}_vsx.tsv")
        print("vsx", tic, status, text[:80].replace("\n", " "))
        time.sleep(0.8)
        url = (
            "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/355/gaiadr3"
            f"&-c={ra}+{dec}&-c.rs=15&-out.max=15"
        )
        status, text = fetch(url, CACHE / f"{tic}_gaia.tsv")
        print("gaia", tic, status)
        time.sleep(0.8)
        url = (
            "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=IV/39/tic82"
            f"&ID={tic}&-out.max=5"
        )
        status, text = fetch(url, CACHE / f"{tic}_tic.tsv")
        print("tic", tic, status)
        time.sleep(0.8)


if __name__ == "__main__":
    main()
