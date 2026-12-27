"""68-ds-a: TESScut FFI cutouts for the best odd candidates (13x13 pixels)."""
from __future__ import annotations
import pathlib, time
from astropy.coordinates import SkyCoord
from astroquery.mast import Tesscut

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_slow" / "cutouts"
SIZE = 13
TARGETS = {
    76764109: (270.6985, -57.0246, [66]),
    258973039: (10.4520, 36.1478, [84]),
    382672776: (None, None, [99]),
    121310961: (None, None, [65]),
    239574473: (316.7618, 32.0707, [82, 55]),
    150398573: (272.6318, 17.0296, [80]),
    380501281: (139.9258, -20.7044, [62]),
}


def main():
    import pandas as pd
    sga = pd.read_csv(TEAM / "cache" / "odd_slow" / "sample_gaia.csv", low_memory=False)
    for tic, (ra, dec, secs) in TARGETS.items():
        if ra is None:
            row = sga[sga.tic == tic].iloc[0]
            ra, dec = float(row.ra), float(row.dec)
        d = OUT / str(tic); d.mkdir(parents=True, exist_ok=True)
        c = SkyCoord(ra, dec, unit="deg")
        for sec in secs:
            p = d / f"sector_{sec}.fits"
            if p.exists() and p.stat().st_size > 10000:
                print("cached", tic, sec, p.stat().st_size, flush=True); continue
            for k in range(4):
                try:
                    t0 = time.time()
                    res = Tesscut.get_cutouts(coordinates=c, size=SIZE, sector=sec)
                    if not res:
                        print("empty", tic, sec, flush=True); break
                    res[0].writeto(p, overwrite=True, output_verify="ignore")
                    print("saved", tic, sec, p.stat().st_size, round(time.time() - t0, 1), flush=True)
                    break
                except Exception as e:
                    print("retry", tic, sec, repr(e)[:160], flush=True)
                    time.sleep(4 * (k + 1))


if __name__ == "__main__":
    main()
