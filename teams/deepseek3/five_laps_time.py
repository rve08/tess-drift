"""Driver: measure eclipse delays for one star and save immediately.

usage: python five_laps_time.py <tic>
Writes teams/deepseek3/five_laps_times_<tic>.csv and updates
teams/deepseek3/five_laps_times.csv (rows of that tic replaced).
"""
import json
import os
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import five_laps_lib as L


def main():
    tic = sys.argv[1]
    assert tic in L.PERIODS
    if tic == '271186951':
        df, info = L.measure_contact_star(tic, verbose=True)
    else:
        df, info = L.measure_star(tic, verbose=True)
    outdir = L.TEAM
    per = os.path.join(outdir, f'five_laps_times_{tic}.csv')
    df.to_csv(per, index=False, float_format='%.4f')
    merged = os.path.join(outdir, 'five_laps_times.csv')
    if os.path.exists(merged):
        old = pd.read_csv(merged, dtype={'tic': str})
        old = old[old.tic != tic]
        df = pd.concat([old, df], ignore_index=True)
    df['tic'] = df.tic.astype(str)
    order = {t: i for i, t in enumerate(L.TIC_ORDER)}
    df['_o'] = df.tic.map(order)
    df = df.sort_values(['_o', 'pair', 'instr', 't_ref']).drop(columns='_o')
    df.to_csv(merged, index=False, float_format='%.4f')
    # windows/info cache for the report
    wpath = os.path.join(outdir, 'five_laps_windows.json')
    allw = json.load(open(wpath)) if os.path.exists(wpath) else {}
    allw[tic] = {k: dict(P=v['P'], windows=v['windows']) for k, v in info.items()}
    json.dump(allw, open(wpath, 'w'), indent=1)
    print('saved', per, 'and', merged, 'rows', len(df), flush=True)


if __name__ == '__main__':
    main()
