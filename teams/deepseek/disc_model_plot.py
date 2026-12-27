"""Make the summary table and the small phase-fold figure for disc_model.md."""
from __future__ import annotations
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import disc_model_fit3 as M
from disc_model_fit2 import get_data

# parameters as printed by the fits (rounded; enough for table/figure)
MODELS = [
    ("A", 1, [-0.2855, 0.0561, 0.5423, -2.1614, 1.0, -0.0047], "single disc (free)"),
    ("A", 1, [-0.2985, 0.1547, 0.1563, -1.4184, 0.3575, -0.0026], "single disc, Pichardo-limited"),
    ("B", 1, [0.0054, 0.6755, 0.0642, 0.6429, 0.2172, 0.0135], "single disc"),
    ("B", 2, [0.0518, 0.028, 0.436, 0.4202, 0.263, 0.1599, 0.9521, 0.0619, -0.8255, 0.1371, -0.028], "2 ellipses"),
    ("B", 3, [0.0028, 0.1004, 0.1054, 1.0415, 0.2451, 0.1353, 0.8643, 0.0704, -0.8071, 0.08, 0.2313, 2.0098, 0.0234, -0.7511, 0.1484, -0.0262], "3 ellipses"),
]


def eval_model(star, n, p, phi):
    p = np.asarray(p, float)
    if n == 1:
        return M.mag_single(p, phi, star)
    return M.mag_multi(p, phi, star, n)


def main():
    d = {s: get_data(s) for s in ["A", "B"]}
    rows = []
    for star, n, p, name in MODELS:
        dd = d[star]
        phi = dd.phi.values; y = dd.dmag.values; s = dd.sig.values
        m = eval_model(star, n, p, phi)
        chi = float(np.sum(((m - y) / s) ** 2))
        k = 6 if n == 1 else 4 * n + n + 1
        rows.append(dict(star=star, model=name, n_ellipses=n, k=k, N=len(dd),
                         chi2=round(chi, 1), BIC=round(chi + k * np.log(len(dd)), 1),
                         params=";".join(f"{v:.4f}" for v in p)))
    pd.DataFrame(rows).to_csv("disc_model_results.csv", index=False)
    print(pd.DataFrame(rows).to_string(index=False))

    fig, axes = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
    for ax, star in zip(axes, ["A", "B"]):
        dd = d[star]
        ax.errorbar(dd.phi, dd.dmag, yerr=dd.sig, fmt=".", ms=4, color="0.35", lw=0.7,
                    label="ASAS-SN, 0.02-phase bins (0.03 mag floor)")
        ph = np.linspace(-0.02, 0.52, 1200)
        # plot only the range around the eclipse
        for starx, n, p, name in MODELS:
            if starx != star:
                continue
            mm = eval_model(star, n, p, ph)
            style = "-" if n != 1 else "--"
            lw = 1.8 if (star == "A" and n == 1 and "free" in name) or (star == "B" and n == 3) else 0.9
            ax.plot(ph, mm, style, lw=lw, label=name)
        ax.set_xlim(-0.02, 0.52)
        ax.set_ylabel("ASAS-SN median magnitude - median")
        ax.invert_yaxis()
        ax.axhline(0, color="0.8", lw=0.5)
        ax.legend(fontsize=7, loc="upper right")
        ax.set_title({"A": "TIC 135917659", "B": "V339 Cas (Gaia DR4 427087807010098048)"}[star])
    axes[-1].set_xlabel("phase (fade ephemeris)")
    plt.tight_layout()
    plt.savefig("disc_model.png", dpi=150)
    print("saved disc_model.png and disc_model_results.csv")


if __name__ == "__main__":
    main()
