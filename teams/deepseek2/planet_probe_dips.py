import sys

import numpy as np

sys.path.insert(0, "teams/deepseek2")
import planet_explore as pe

pe.setup()
for tic in [457579488, 253270207, 82893635, 139699256, 158330804, 123951716]:
    print("========", tic)
    for sec, prov in pe.clean_sectors(tic):
        z = pe.read_lc(tic, sec, prov)
        t, y = z["t"], z["y"]
        P = pe.PAPER[tic]
        ph = (t / P) % 1
        nb = 200
        idx = np.minimum((ph * nb).astype(int), nb - 1)
        med = np.array([np.median(y[idx == k]) if np.sum(idx == k) > 2 else np.nan for k in range(nb)])
        dips = np.where(med < 0.985)[0]
        blocks = []
        for k in dips:
            if not blocks or k - blocks[-1][-1] > 2:
                blocks.append([k])
            else:
                blocks[-1].append(k)
        out = []
        for b in blocks:
            kk = b[np.argmin(med[b])]
            out.append(f"{kk / nb:.3f}:{med[kk]:.4f}[w{len(b) / nb:.3f}]")
        print(f"s{sec} {prov}: ", " | ".join(out))
