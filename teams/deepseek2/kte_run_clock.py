"""Run the clock-only half of 71-ds2-a: inner period, half-sector feature clocks, free scan."""
from __future__ import annotations
import json, os, sys, time
import numpy as np
import pandas as pd
import kte_lib as L
import kte_measure as M
import kte_clock as C

TICS = ["207496306", "141621375", "331549024", "144767136", "137752520",
        "365680941", "462488564", "264218477", "307047854", "267897033"]
SH = f'{L.TEAM}/kill_the_eight_shifts.csv'
CL = f'{L.TEAM}/kill_the_eight_clock.csv'
INFO = f'{L.TEAM}/kill_the_eight_periods.json'


def load_existing():
    if os.path.exists(SH):
        return pd.read_csv(SH, dtype={'tic': str})
    return pd.DataFrame()


def save_rows(df, newrows):
    if len(newrows) == 0:
        return df
    tic = str(newrows.tic.iloc[0]); flux = newrows.flux.iloc[0]
    if len(df):
        m = ~((df.tic.astype(str) == tic) & (df.flux == flux))
        df = df[m]
    return pd.concat([df, newrows], ignore_index=True)


if __name__ == '__main__':
    tics = sys.argv[1:] if len(sys.argv) > 1 else TICS
    shifts = load_existing()
    info = json.loads(open(INFO).read()) if os.path.exists(INFO) else {}
    clock = pd.read_csv(CL, dtype={'tic': str}) if os.path.exists(CL) else pd.DataFrame()
    for tic in tics:
        for flux in ['SAP_FLUX', 'ALT_FLUX']:
            if len(shifts) and ((shifts.tic.astype(str) == tic) & (shifts.flux == flux)).any():
                print(tic, flux, 'shifts cached', flush=True)
                continue
            t0 = time.time()
            P0, H0 = None, None
            if flux == 'ALT_FLUX' and tic in info:
                P0, H0 = info[tic]['P_in'], info[tic]['H']
            P, H, feats, inf, d = M.measure_star(tic, flux, P=P0, H=H0)
            if flux == 'SAP_FLUX':
                info[tic] = dict(P_in=float(P), H=int(H), features={k: float(v) for k, v in feats.items()},
                                 **{k: (float(v) if isinstance(v, (int, float, np.floating, np.integer)) else v)
                                    for k, v in inf.items()})
                info[tic]['n_shifts'] = int(len(d))
                for k in list(info[tic]):
                    if isinstance(info[tic][k], (np.floating, np.integer)):
                        info[tic][k] = float(info[tic][k])
            shifts = save_rows(shifts, d)
            shifts.to_csv(SH, index=False)
            json.dump(info, open(INFO, 'w'), indent=1, default=float)
            print(tic, flux, 'P', P, 'H', H, 'rows', len(d), 'time', round(time.time() - t0, 1), flush=True)
        # clock-only scan on SAP
        if len(shifts):
            ds = shifts[(shifts.tic.astype(str) == tic) & (shifts.flux == 'SAP_FLUX')]
            if len(ds):
                if not (len(clock) and (clock.tic.astype(str) == tic).any()):
                    out, gains, periods, chunks = C.scan(tic, 'SAP_FLUX', ds, nfake=500)
                    if len(clock):
                        clock = clock[clock.tic.astype(str) != tic]
                    clock = pd.concat([clock, pd.DataFrame([out])], ignore_index=True)
                    clock.to_csv(CL, index=False)
                    print('clock saved', tic, flush=True)
                else:
                    print('clock cached', tic, flush=True)
