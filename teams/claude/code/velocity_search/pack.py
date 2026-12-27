"""Pack the per-file velocity cut-outs into flat arrays sorted by star. Output: pack/*.npy"""
import glob, os, numpy as np
W = '/home/claude/tess-drift/bulk/'; os.makedirs(W + 'pack', exist_ok=True)
F = [f for f in sorted(glob.glob(W + 'rv/*.npz')) if '.tmp' not in f]
C = {'source_id': np.int64, 'obs_time_rv': np.float64, 'radial_velocity': np.float32, 'radial_velocity_error': np.float32, 'rv_validity_flag': np.int8,
     'rv_invalid_reason': np.int64, 'rv_assumed_sb2': np.int8, 'vbroad': np.float32}
A = {c: [] for c in C}
for f in F:
    z = np.load(f, allow_pickle=True)
    if 'source_id' not in z.files or len(z['source_id']) == 0: continue
    for c, ty in C.items():
        x = z[c]
        if x.dtype == object: x = np.array([0 if v is None else v for v in x])
        if ty == np.int8: x = np.nan_to_num(x.astype(float), nan=0).astype(np.int8)
        elif ty == np.int64: x = np.nan_to_num(x.astype(float), nan=-1).astype(np.int64) if c != 'source_id' else x.astype(np.int64)
        A[c].append(x.astype(ty))
A = {c: np.concatenate(v) for c, v in A.items()}
o = np.lexsort((A['obs_time_rv'], A['source_id']))
for c in A: np.save(W + 'pack/%s.npy' % c, A[c][o])
s = A['source_id'][o]; u, i, n = np.unique(s, return_index=True, return_counts=True)
np.save(W + 'pack/ids.npy', u); np.save(W + 'pack/start.npy', i); np.save(W + 'pack/count.npy', n)
v = (A['rv_validity_flag'] == 1)
print(len(F), 'files', len(s), 'rows', len(u), 'stars; valid share %.2f' % v.mean(), 'finite velocity %.2f' % np.isfinite(A['radial_velocity']).mean())
print('visits per star, percentiles', np.percentile(n, [5, 25, 50, 75, 95]))
