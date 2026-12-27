"""Read Gaia DR4 per-visit velocities (ESA bulk files, HTTP range reads) for a list of stars.
Only the needed columns are read. One small npz per bulk file, so a stopped run can continue.
Usage: read_rv.py IDS.npy OUTDIR [threads] [max_files]
Reader class HF (rr.py) from the public Transit Trials project."""
import sys, os, time, json, threading
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
W = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, W); import rr
T = 'Spectroscopy/RvsEpochParametersSingle/'
C = ['obs_time_rv', 'radial_velocity', 'radial_velocity_error', 'rv_validity_flag', 'rv_invalid_reason', 'rv_assumed_sb2',
     'vbroad', 'outlier_status', 'radial_velocity_status', 'rv_outlier_probability']
ids = np.unique(np.load(sys.argv[1]).astype(np.int64)); out = sys.argv[2]; nt = int(sys.argv[3]) if len(sys.argv) > 3 else 5
os.makedirs(out, exist_ok=True)
L = [l.strip().split('\t') for l in open(W + '/rv_sizes.txt') if 'parquet' in l]
L.sort(key=lambda x: -int(x[1]))
if len(sys.argv) > 4: L = L[:: max(1, len(L) // int(sys.argv[4]))]
stat = dict(b=0, rows=0, files=0); lk = threading.Lock(); t0 = time.time()


def one(it):
    p = it[0][2:]; o = out + '/' + os.path.basename(p).replace('.parquet', '.npz')
    if os.path.exists(o): return
    for a in range(4):
        try:
            f = rr.HF(rr.BASE + T + p); pf = pq.ParquetFile(f, pre_buffer=True); md = pf.metadata; ci = pf.schema_arrow.get_field_index('source_id')
            acc = []
            for g in range(md.num_row_groups):
                st = md.row_group(g).column(ci).statistics
                if st is not None and st.has_min_max:
                    i, j = np.searchsorted(ids, [st.min, st.max + 1])
                    if i == j: continue
                s = pf.read_row_group(g, columns=['source_id'])['source_id'].to_numpy()
                k = np.searchsorted(ids, s); k[k == len(ids)] = 0; m = ids[k] == s
                if not m.any(): continue
                t = pf.read_row_group(g, columns=C).filter(pa.array(m))
                d = {c: t[c].to_numpy(zero_copy_only=False) for c in C}; d['source_id'] = s[m]
                acc.append(d)
            d = {c: np.concatenate([x[c] for x in acc]) for c in acc[0]} if acc else {}
            for c in d:
                if d[c].dtype == object: d[c] = np.array([-1 if v is None else int(v) for v in d[c]], np.int32)
            np.savez(o + '.tmp.npz', **d); os.replace(o + '.tmp.npz', o)
            with lk:
                stat['b'] += f.n; stat['files'] += 1; stat['rows'] += len(d.get('source_id', []))
                if stat['files'] % 50 == 0 or stat['files'] < 4:
                    print('%d of %d files, %.1f GB, %d rows, %.0f s' % (stat['files'], len(L), stat['b'] / 1e9, stat['rows'], time.time() - t0), flush=True)
            return
        except Exception as e:
            err = repr(e)[:200]; time.sleep(3 * (a + 1))
    print('FAILED', p, err, flush=True)


with ThreadPoolExecutor(nt) as ex: list(ex.map(one, L))
print('done', json.dumps(stat), '%.0f s' % (time.time() - t0), flush=True)
