"""Download TESSCut FFI cutouts for the two kill-test targets (15x15 pixels)."""
from __future__ import annotations
import pathlib, time
from astropy.coordinates import SkyCoord
from astroquery.mast import Tesscut

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "kill_two_more" / "cutouts"
TARGETS = {
    396654438: (214.684423, -77.531612, [12, 38, 39, 65, 66, 93, 100, 101]),
    170740143: (298.409827, 40.156761, [14, 15, 41, 54, 55, 75, 81, 82]),
}
SIZE = 15


def main():
    for tic, (ra, dec, sectors) in TARGETS.items():
        d = OUT / str(tic); d.mkdir(parents=True, exist_ok=True)
        c = SkyCoord(ra, dec, unit="deg")
        for s in sectors:
            p = d / f"sector_{s}.fits"
            if p.exists() and p.stat().st_size > 10000:
                print("cached", tic, s, p.stat().st_size, flush=True); continue
            ok = False
            for k in range(4):
                try:
                    t0 = time.time()
                    res = Tesscut.get_cutouts(coordinates=c, size=SIZE, sector=s)
                    if not res:
                        print("empty", tic, s, flush=True); break
                    h = res[0]
                    h.writeto(p, overwrite=True, output_verify="ignore")
                    print("saved", tic, s, p.stat().st_size, round(time.time() - t0, 1), flush=True)
                    ok = True; break
                except Exception as e:
                    print("retry", tic, s, repr(e)[:200], flush=True)
                    time.sleep(4 * (k + 1))
            if not ok:
                print("FAILED", tic, s, flush=True)


if __name__ == "__main__":
    main()
