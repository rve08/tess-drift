"""Summarise the multi-start search: best fit and best distinct-lap alternative."""
import numpy as np
import pandas as pd

import four_hidden_lib as L
import four_hidden_explore as E


def canon(x):
    y = np.array(x, float)
    y[3] %= 2 * np.pi
    y[5] %= 2 * np.pi
    return y


def main():
    rows = []
    for tic in L.TICS:
        D, allres = E.run_star(tic, verbose=False)
        allres.sort(key=lambda r: r[0])
        best = allres[0]
        Pb = np.exp(best[6][0])
        # best distinct-lap minimum (by >10% in P)
        alt = None
        for r in allres[1:]:
            Pa = np.exp(r[6][0])
            if abs(np.log(Pa / Pb)) > 0.05:
                alt = r
                break
        rows.append(dict(tic=tic, P_best=Pb, chi2_best=best[0], P_alt=(np.exp(alt[6][0]) if alt else np.nan),
                         chi2_alt=(alt[0] if alt else np.nan),
                         dchi2_alt=(alt[0] - best[0] if alt else np.nan),
                         n_starts=len(allres)))
        print(rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(L.TEAM / "four_hidden_alt_laps.csv", index=False)


if __name__ == "__main__":
    main()
