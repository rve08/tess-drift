"""28-ds2-b-gaia-sweep: crawl Gaia DR4 EPOCH_PHOTOMETRY for the dark-disc sample.

Rule: teams/deepseek2/RULE_gaia_sweep.md (sha256 in LOG.md).  Four concurrent
single-source DataLink requests.  Restartable; per-star results are appended
to results.jsonl and a candidate/result list is written every 200 new stars.
"""
import os, sys, time, json, math, traceback, threading
import concurrent.futures as cf
import requests
import numpy as np
import pandas as pd

TEAM = os.path.dirname(os.path.abspath(__file__))
SAMPLE = os.path.join(os.path.dirname(os.path.dirname(TEAM)), 'teams', 'claude', 'code', 'dark_disc_sweep', 'sample.csv')
if not os.path.exists(SAMPLE):
    SAMPLE = os.path.join(TEAM, '..', 'claude', 'code', 'dark_disc_sweep', 'sample.csv')
BASE = 'https://gea.esac.esa.int/data-server/data'
CACHE = os.path.join(TEAM, 'cache', 'darkdisc', 'gaia_sweep')
STATE = os.path.join(TEAM, 'cache', 'darkdisc', 'gaia_sweep_state')
RAW = os.path.join(CACHE, 'raw')
os.makedirs(RAW, exist_ok=True)
os.makedirs(STATE, exist_ok=True)
QUEUE = os.path.join(TEAM, 'gaia_sweep_queue.csv')
RESULTS_JSONL = os.path.join(STATE, 'results.jsonl')
RESULTS_CSV = os.path.join(TEAM, 'gaia_sweep_results.csv')
CAND_CSV = os.path.join(TEAM, 'gaia_sweep_candidates.csv')
FAILED_CSV = os.path.join(TEAM, 'gaia_sweep_failed.csv')
PROGRESS = os.path.join(STATE, 'progress.txt')
STOPFILE = os.path.join(STATE, 'STOPPED_SERVER_ERROR.txt')

# already-downloaded raw files from earlier jobs that belong to the sample
PRE = {
 5404908173836312448: os.path.join(TEAM, 'cache', 'darkdisc', 'epoch_full_135917659.csv'),
 427087807010098048: os.path.join(TEAM, 'cache', 'disc_spectra', 'gaia', '427087807010098048_EPOCH_PHOTOMETRY.csv'),
}
for _f in os.listdir(os.path.join(TEAM, 'cache', 'darkdisc', 'epoch2')) if os.path.isdir(os.path.join(TEAM, 'cache', 'darkdisc', 'epoch2')) else []:
    if _f.endswith('.csv'):
        try: PRE[int(_f[:-4])] = os.path.join(TEAM, 'cache', 'darkdisc', 'epoch2', _f)
        except Exception: pass

REF = 936.875
BAND_K = (1,2,3,4,6,8,11,15,20,27,36)
N_BINS = 300


def make_queue():
    s = pd.read_csv(SAMPLE)
    # source_id is a 19-digit integer: read as int64 is fine (max 9.22e18; these are <9.22e18? check)
    # Force string-safe integer to avoid pandas float if needed.
    s['source_id'] = s['source_id'].astype('int64')
    for c in ['part','sr','period','period_error','eccentricity','t_periastron','arg_periastron',
              'phot_g_mean_mag','parallax','teff','bp_rp','inclination']:
        s[c] = pd.to_numeric(s[c], errors='coerce')
    s = s.drop_duplicates('source_id')
    parts = [
      s[s.part == 1],
      s[(s.part == 2) & (s.sr < 0.03)],
      s[s.part == 3],
      s[(s.part == 2) & (s.sr >= 0.03)],
      s[s.part == 4],
    ]
    q = pd.concat(parts, ignore_index=True)
    q.insert(0, 'priority', np.arange(len(q)))
    q.to_csv(QUEUE, index=False)
    return q


def nu_t(r, nu):
    e = float(r['eccentricity'])
    E = 2.0*np.arctan2(np.sqrt(1-e)*np.sin(nu/2), np.sqrt(1+e)*np.cos(nu/2))
    return REF + float(r['t_periastron']) + (E - e*np.sin(E))/(2*np.pi)*float(r['period'])


def limit(r, which):
    T = float(r['teff']) if np.isfinite(r['teff']) else np.clip(8600-2700*(float(r['bp_rp']) if np.isfinite(r['bp_rp']) else 1),3300,12000)
    MG = float(r['phot_g_mean_mag']) + 5 + 5*np.log10(max(float(r['parallax']), .05)/1000) - .5
    L = 10**(-.4*(MG-4.74)); R = np.sqrt(L)*(5772/T)**2
    M = np.clip(L**.28, .7, 8)*1.6 if R < 15 else 2.4
    a = (M*(float(r['period'])/365.25)**2)**(1/3)*215.03
    e = float(r['eccentricity']); nu = np.radians((90 if which == 0 else 270)-float(r['arg_periastron']))
    v = 2*np.pi*a/(float(r['period'])*np.sqrt(1-e*e))*(1+e*np.cos(nu))
    return float(R), float(4*R/v)


def box_search(t, f, s, P0, half):
    w = 1.0/(s*s); y = w*(1.0-f)
    span = np.ptp(t)
    dP = .15*max(.004*P0, 1.0)*P0/span
    n = N_BINS
    i0 = np.arange(n)
    best = (0.0, P0, 0.0, 0.0, 0.0)
    if half <= 0 or dP <= 0 or span <= 0:
        return best
    for P in (np.arange(-half, half+dP, dP)+P0):
        b = (((t/P) % 1)*n).astype(int) % n
        a = np.bincount(b, y, n); ww = np.bincount(b, w, n)
        A = np.r_[0, np.cumsum(np.r_[a,a])]; V = np.r_[0, np.cumsum(np.r_[ww,ww])]
        At, Vt = a.sum(), ww.sum()
        for k in BAND_K:
            sa = A[i0+k]-A[i0]; sv = V[i0+k]-V[i0]
            dep = np.where(sv > 0, sa/np.maximum(sv,1e-9), 0) - (At-sa)/np.maximum(Vt-sv,1e-9)
            sn = np.where(dep > 0, dep*np.sqrt(np.maximum(sv*(Vt-sv),0)/Vt), 0.0)
            j = int(np.argmax(sn))
            if sn[j] > best[0]:
                best = (float(sn[j]), float(P), float(((j+k/2.0)/n)*P), float(k/n*P), float(dep[j]))
    return best


def analyze_file(path, row):
    d = pd.read_csv(path)
    if len(d) == 0:
        return dict(status='empty', note='no rows in EPOCH_PHOTOMETRY')
    if 'g_obs_time' not in d.columns or 'g_flux' not in d.columns:
        return dict(status='bad_columns', note='columns: '+','.join(map(str, list(d.columns)[:10])))
    tim = d['g_obs_time'].to_numpy(float) - 1802.5
    gf = d['g_flux'].to_numpy(float); ge = d['g_flux_error'].to_numpy(float)
    med = np.nanmedian(gf[np.isfinite(gf) & (gf > 0)])
    if not np.isfinite(med) or med <= 0:
        return dict(status='empty', note='no positive g_flux')
    f = gf/med; err = ge/med
    k = np.isfinite(tim) & np.isfinite(f) & np.isfinite(err) & (f > 0.02) & (err > 0)
    t, f, err = tim[k], f[k], err[k]
    n = len(t)
    if n < 30:
        return dict(status='few_epochs', n_epochs=int(n), note='<30 valid G epochs')
    mad = 1.4826*np.median(np.abs(f-np.median(f)))
    sig = np.maximum(err, max(0.5*mad, 0.002))
    P0 = float(row['period'])
    p_err = float(row['period_error']) if np.isfinite(row['period_error']) else 0.0
    half = min(4.0*p_err, 0.02*P0)
    sn, P, T, L, D = box_search(t, f, sig, P0, half)
    out = dict(status='ok', n_epochs=int(n), mad=float(mad), sn=float(sn), P=float(P), T=float(T), L=float(L),
               frac=float(L/P) if P > 0 else np.nan, D=float(D))
    if sn <= 0 or P <= 0:
        out.update(note='no box'); out['find'] = False; return out
    T = T + np.round((np.median(t)-T)/P)*P
    out['T'] = float(T)
    # conjunction offsets
    miss = []
    for nu in (90.0, 270.0):
        cc = nu_t(row, np.radians(nu - float(row['arg_periastron'])))
        c0 = T + np.round((cc-T)/P)*P
        miss.append((c0-cc)/P)
    j = int(np.argmin(np.abs(miss)))
    mj = float(miss[j])
    try:
        R, lim = limit(row, j)
    except Exception:
        R, lim = np.nan, np.nan
    out.update(miss=mj, R=float(R), lim=float(lim), ratio=float(L/lim) if np.isfinite(lim) and lim > 0 else np.nan)
    # coverage/hit in window (sparse-data version)
    hw = max(0.5*L, 0.8)
    E = np.round((t-T)/P); x = t - T - E*P; inw = np.abs(x) < hw
    cov = 0; hit = 0
    for e in np.unique(E[inw]):
        i = inw & (E == e)
        if i.sum() >= 1:
            cov += 1
            hit += int(np.median(f[i]) < 1.0-0.4*D)
    out.update(cov=int(cov), hit=int(hit))
    # BP/RP in the same window (no extra phase tolerance)
    if 'bp_flux' in d.columns:
        bpf = d['bp_flux'].to_numpy(float); rpf = d['rp_flux'].to_numpy(float)
        bmed = np.nanmedian(bpf[np.isfinite(bpf) & (bpf > 0)])
        rmed = np.nanmedian(rpf[np.isfinite(rpf) & (rpf > 0)])
        bp = (bpf/bmed)[k]; rp = (rpf/rmed)[k] if np.isfinite(rmed) and rmed > 0 else np.full(n, np.nan)
        if not np.isfinite(bmed) or bmed <= 0: bp = np.full(n, np.nan)
        obp = np.isfinite(bp[inw]) & (bp[inw] > 0)
        orp = np.isfinite(rp[inw]) & (rp[inw] > 0)
        dbp = float(1.0-np.median(bp[inw][obp])) if obp.sum() else np.nan
        drp = float(1.0-np.median(rp[inw][orp])) if orp.sum() else np.nan
        nb, nr = int(obp.sum()), int(orp.sum())
        color_ok = bool(nb >= 2 and nr >= 2 and np.isfinite(dbp) and np.isfinite(drp) and
                        dbp > 0.4*D and drp > 0.4*D and abs(dbp-drp) < 0.4*D)
    else:
        dbp = drp = np.nan; nb = nr = 0; color_ok = False
    out.update(dbp=dbp, drp=drp, n_bp=nb, n_rp=nr, color_ok=bool(color_ok))
    repeat = bool(cov >= 2 and hit >= 2 and hit >= 0.8*cov)
    ondate = bool(abs(mj) <= 0.04 + 0.25*L/P)
    longw = bool(np.isfinite(lim) and lim > 0 and L/lim > 2.5)
    out['repeat'] = repeat; out['ondate'] = ondate; out['long'] = longw
    out['find'] = bool(sn > 8 and D >= 0.04 and repeat and ondate and longw and color_ok)
    reasons = []
    if sn <= 8: reasons.append('sn<=8')
    if D < 0.04: reasons.append('D<.04')
    if not repeat: reasons.append('repeat')
    if not ondate: reasons.append('ondate')
    if not longw: reasons.append('width')
    if not color_ok: reasons.append('color')
    out['reasons'] = ','.join(reasons)
    return out


def valid_csv(path):
    try:
        if not os.path.exists(path) or os.path.getsize(path) < 500: return False
        with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
            return fh.readline().startswith('solution_id')
    except Exception:
        return False


def fetch(sid, stop_event):
    path = os.path.join(RAW, '%d.csv' % sid)
    if valid_csv(path): return 'cached', None
    if sid in PRE and valid_csv(PRE[sid]):
        try:
            import shutil; shutil.copyfile(PRE[sid], path)
            return 'pre', None
        except Exception: pass
    last = ''
    for attempt in range(3):
        if stop_event.is_set(): return 'stopped', 'stop event'
        try:
            r = requests.get(BASE, params={'ID': str(sid), 'RELEASE': 'Gaia DR4',
                                           'RETRIEVAL_TYPE': 'EPOCH_PHOTOMETRY', 'FORMAT': 'csv'},
                             timeout=(20, 150))
            if r.status_code in (429, 503):
                return 'server', 'HTTP %s' % r.status_code
            if r.status_code == 200 and r.text[:20].startswith('solution_id'):
                tmp = path + '.tmp'
                with open(tmp, 'w', encoding='utf-8') as fh: fh.write(r.text)
                os.replace(tmp, path)
                return 'downloaded', None
            last = 'HTTP %s %s' % (r.status_code, r.text[:80].replace('\n',' '))
        except Exception as e:
            last = repr(e)[:160]
        time.sleep(2+4*attempt)
    return 'failed', last


def process(row, stop_event):
    sid = int(row['source_id'])
    # if a valid cache exists we analyze instantly; otherwise download
    st, err = fetch(sid, stop_event)
    if st in ('failed', 'server', 'stopped'):
        return dict(priority=int(row['priority']), source_id=str(sid), part=int(row['part']),
                    cls=str(row.get('cls','')), sr=float(row['sr']) if np.isfinite(row['sr']) else np.nan,
                    status=st, note=err, find=False)
    path = os.path.join(RAW, '%d.csv' % sid)
    try:
        res = analyze_file(path, row)
    except Exception as e:
        res = dict(status='exception', note=(repr(e)+' '+traceback.format_exc().splitlines()[-1])[:300])
    res.update(priority=int(row['priority']), source_id=str(sid), part=int(row['part']),
               cls=str(row.get('cls','')), sr=float(row['sr']) if np.isfinite(row['sr']) else np.nan,
               download=st, find=bool(res.get('find', False)))
    return res


def to_jsonable(d):
    o = {}
    for k, v in d.items():
        if isinstance(v, (np.integer,)): o[k] = int(v)
        elif isinstance(v, (np.floating,)): o[k] = None if not np.isfinite(v) else float(v)
        elif isinstance(v, (bool, np.bool_)): o[k] = bool(v)
        elif isinstance(v, (int, float, str)) or v is None: o[k] = v
        else: o[k] = str(v)
    return o


def write_lists(results):
    if not results: return
    vals = list(results.values())
    df = pd.DataFrame([to_jsonable(v) for v in vals])
    # consistent column order if possible
    df.to_csv(RESULTS_CSV, index=False)
    cand = df[df.get('find', False).astype(str).str.lower() == 'true'] if 'find' in df.columns else df.iloc[0:0]
    cand.to_csv(CAND_CSV, index=False)
    fail = df[df.get('status','').astype(str).isin(['failed','server','exception','bad_columns'])]
    if len(fail): fail.to_csv(FAILED_CSV, index=False)
    elif os.path.exists(FAILED_CSV):
        pd.DataFrame(columns=['source_id','status','note']).to_csv(FAILED_CSV, index=False)
    n = len(df); nf = int(df['find'].astype(str).str.lower().eq('true').sum()) if 'find' in df else 0
    ok = int((df.get('status','')=='ok').sum()) if 'status' in df else 0
    with open(PROGRESS, 'w', encoding='utf-8') as fh:
        fh.write('total=%d ok=%d candidates=%d\n' % (n, ok, nf))
        fh.write('updated=%s\n' % time.strftime('%Y-%m-%d %H:%M:%S'))
    return df


def main():
    if os.path.exists(STOPFILE) and '--ignore-stop' not in sys.argv:
        print('STOPFILE exists: remove it only after fixing the server problem:', STOPFILE, flush=True)
        return 2
    q = make_queue()
    print('queue', len(q), 'part1', (q.part==1).sum(), 'part2low', ((q.part==2)&(q.sr<.03)).sum(),
          'part3', (q.part==3).sum(), 'part2rest', ((q.part==2)&(q.sr>=.03)).sum(), 'part4', (q.part==4).sum(), flush=True)
    results = {}
    if os.path.exists(RESULTS_JSONL):
        with open(RESULTS_JSONL, 'r', encoding='utf-8') as fh:
            for line in fh:
                line=line.strip()
                if not line: continue
                try:
                    d=json.loads(line); results[str(d['source_id'])]=d
                except Exception: pass
    print('loaded results', len(results), flush=True)
    todo = []
    for _, row in q.iterrows():
        sid = str(int(row['source_id']))
        if sid in results and results[sid].get('status') not in ('failed','server','exception','stopped'):
            continue
        todo.append(row.to_dict())
    if '--limit' in sys.argv:
        lim = int(sys.argv[sys.argv.index('--limit')+1])
        todo = todo[:lim]
    print('todo', len(todo), flush=True)
    stop_event = threading.Event()
    consecutive_fail = 0
    processed_new = 0
    t0 = time.time()
    nworkers = 4
    if '--workers' in sys.argv:
        nworkers = int(sys.argv[sys.argv.index('--workers')+1])
    pool = cf.ThreadPoolExecutor(max_workers=nworkers)
    pending = {}
    it = iter(todo)
    # fill initial
    for _ in range(2*nworkers):
        try: row = next(it)
        except StopIteration: break
        pending[pool.submit(process, row, stop_event)] = row
    last_checkpoint = 0
    while pending:
        done, _ = cf.wait(pending.keys(), timeout=20, return_when=cf.FIRST_COMPLETED)
        if not done:
            print('waiting...', len(pending), round(time.time()-t0), flush=True)
            continue
        for fut in done:
            row = pending.pop(fut)
            try:
                res = fut.result()
            except Exception as e:
                res = dict(priority=int(row['priority']), source_id=str(int(row['source_id'])),
                           part=int(row['part']), cls=str(row.get('cls','')), sr=float(row['sr']),
                           status='exception', note=repr(e)[:200], find=False)
            sid = str(res['source_id'])
            results[sid] = to_jsonable(res)
            processed_new += 1
            with open(RESULTS_JSONL, 'a', encoding='utf-8') as fh:
                fh.write(json.dumps(results[sid])+' \n')  # trailing space tolerated? use no
            st = res.get('status')
            if st in ('failed','server','exception') and res.get('download') not in ('cached','pre'):
                consecutive_fail += 1
                print('FAIL/CONT', sid, st, res.get('note','')[:120], flush=True)
            else:
                consecutive_fail = 0
            if processed_new % 10 == 0 or res.get('find'):
                nf = sum(1 for v in results.values() if v.get('find'))
                print('progress', len(results), 'ok', sum(1 for v in results.values() if v.get('status')=='ok'),
                      'cands', nf, 'new', processed_new, 'elapsed', round(time.time()-t0,1), flush=True)
            if res.get('find'):
                print('CANDIDATE', sid, 'part', res.get('part'), 'sn', res.get('sn'), 'P', res.get('P'),
                      'L', res.get('L'), 'D', res.get('D'), 'ratio', res.get('ratio'), 'miss', res.get('miss'),
                      'hit', res.get('hit'), 'cov', res.get('cov'), flush=True)
            if processed_new - last_checkpoint >= 200:
                write_lists(results); last_checkpoint = processed_new
                print('CHECKPOINT', len(results), round(time.time()-t0,1), flush=True)
            # stop conditions
            if st == 'server' or stop_event.is_set():
                stop_event.set()
                with open(STOPFILE, 'a', encoding='utf-8') as fh:
                    fh.write('%s server_error sid=%s note=%s\n' % (time.strftime('%Y-%m-%d %H:%M:%S'), sid, res.get('note','')))
            if consecutive_fail >= 8:
                stop_event.set()
                with open(STOPFILE, 'a', encoding='utf-8') as fh:
                    fh.write('%s consecutive_fail=8 last=%s\n' % (time.strftime('%Y-%m-%d %H:%M:%S'), res.get('note','')))
        # refill if not stopping
        while not stop_event.is_set() and len(pending) < 2*nworkers:
            try: row = next(it)
            except StopIteration: break
            pending[pool.submit(process, row, stop_event)] = row
        if stop_event.is_set() and not pending:
            break
    if stop_event.is_set() and pending:
        # wait for running tasks to finish; they see stop_event only before fetch
        cf.wait(pending.keys(), timeout=300)
    pool.shutdown(wait=True, cancel_futures=True)
    write_lists(results)
    print('DONE/STOPPED', len(results), 'ok', sum(1 for v in results.values() if v.get('status')=='ok'),
          'candidates', sum(1 for v in results.values() if v.get('find')), 'elapsed', round(time.time()-t0,1), flush=True)
    if stop_event.is_set(): print('STOPPED: see', STOPFILE, flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
