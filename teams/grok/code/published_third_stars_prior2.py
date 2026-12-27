"""Open remaining prior-check pages named by ADS."""
from __future__ import annotations

import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "pages"
CACHE.mkdir(parents=True, exist_ok=True)

URLS = {
    "skf237.html": "https://oejv.physics.muni.cz/issues/oejv_0280.pdf",
    "skf237_abs.html": "https://ui.adsabs.harvard.edu/abs/2026OEJV..280....1S/abstract",
    "tanikawa.html": "https://arxiv.org/html/2601.21125",
    "oejv_0280.html": "https://astro.physics.muni.cz/oejv/issues/oejv_0280.html",
}


def main() -> None:
    for name, url in URLS.items():
        dest = CACHE / name
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "tess-drift-grok"})
            with urllib.request.urlopen(req, timeout=40) as resp:
                dest.write_bytes(resp.read())
            print(name, dest.stat().st_size, flush=True)
        except Exception as exc:  # noqa: BLE001
            dest.write_text(type(exc).__name__ + ": " + str(exc), encoding="utf-8")
            print(name, "FAIL", exc, flush=True)


if __name__ == "__main__":
    main()
