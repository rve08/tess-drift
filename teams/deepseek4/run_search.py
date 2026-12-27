import os, sys, json, time, argparse
import pandas as pd
import numpy as np
from concurrent.futures import ProcessPoolExecutor, as_completed

TEAM = os.path.abspath('teams/deepseek4')
sys.path.insert(0, TEAM)


def one(args):
    tic, P0, group, rank = args
    import search_lib
    t0 = time.time()
    try:
        S = search_lib.load_star(tic)
        if not S:
            return tic, dict(tic=tic, group=group, rank=rank, fail='no light', dips=[], nsec=0)
        r = search_lib.find_dips(tic, S, P0)
    except Exception as e:
        import traceback
        r = dict(tic=tic, fail='EXC ' + traceback.format_exc()[-400:], dips=[], nsec=0)
    r['group'] = group; r['rank'] = rank; r['runtime_s'] = round(time.time() - t0, 2)
    os.makedirs(os.path.join(TEAM, 'results'), exist_ok=True)
    json.dump(r, open(os.path.join(TEAM, 'results', f'{tic}.json'), 'w'))
    return tic, r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--group', default=None)
    ap.add_argument('--tic', default=None)
    ap.add_argument('--rankmax', type=int, default=None)
    ap.add_argument('--rankmin', type=int, default=None)
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--out', default=None)
    a = ap.parse_args()
    info = pd.read_csv(os.path.join(TEAM, 'star_info.csv'), dtype={'tic': str})
    info = info.dropna(subset=['tic'])
    info['tic'] = info['tic'].str.replace(r'\.0$', '', regex=True)
    if a.group:
        info = info[info.group == a.group]
    if a.tic:
        info = info[info.tic.astype(str) == str(a.tic)]
    if a.rankmin is not None:
        info = info[pd.to_numeric(info['rank'], errors='coerce') >= a.rankmin]
    if a.rankmax is not None:
        info = info[pd.to_numeric(info['rank'], errors='coerce') <= a.rankmax]
    # unique tic: for EDGE rank is one per tic; for FAR/control may repeat groups; keep control/FAR separate if same tic
    todo = []
    for _, r in info.iterrows():
        if not a.force and os.path.exists(os.path.join(TEAM, 'results', f"{r['tic']}.json")):
            continue
        todo.append((str(r['tic']), float(r['pair_lap_d']), str(r['group']), (None if pd.isna(r['rank']) else int(r['rank']))))
    print('todo', len(todo), flush=True)
    t0 = time.time(); rows = []
    if a.workers <= 1:
        for x in todo:
            tic, r = one(x); rows.append(r)
            print('done', tic, r.get('fail'), len(r.get('dips', [])), r.get('runtime_s'), round(time.time() - t0, 1), flush=True)
    else:
        with ProcessPoolExecutor(max_workers=a.workers) as ex:
            futs = [ex.submit(one, x) for x in todo]
            for i, f in enumerate(as_completed(futs)):
                tic, r = f.result(); rows.append(r)
                print('done', i + 1, len(todo), tic, r.get('fail'), len(r.get('dips', [])), r.get('runtime_s'), round(time.time() - t0, 1), flush=True)
    if a.out:
        pd.DataFrame([dict(tic=r['tic'], group=r.get('group'), rank=r.get('rank'), fail=r.get('fail'),
                           ndips=len(r.get('dips', [])), nsec=r.get('nsec'), nclean=r.get('nclean'),
                           runtime=r.get('runtime_s')) for r in rows]).to_csv(a.out, index=False)


if __name__ == '__main__':
    main()
