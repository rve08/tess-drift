"""Join the own kill-ten tests into one table."""
import json
import pathlib

import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
PINS = {"51172131": 0.354397, "272082148": 0.264103, "263306118": 0.393021,
        "450338244": 0.247140, "63219967": 0.280624, "383190695": 0.259167,
        "419472072": 0.442189, "24077360": 0.358835, "288549085": 0.392880,
        "243569925": 0.534202, "26271720": 0.333880}
ORDER = list(PINS)

sp = pd.read_csv(TEAM / "kill_ten_speeds.csv", dtype={"tic": str}) if (TEAM / "kill_ten_speeds.csv").exists() else pd.DataFrame()
po = pd.read_csv(TEAM / "kill_ten_positions.csv", dtype={"tic": str}) if (TEAM / "kill_ten_positions.csv").exists() else pd.DataFrame()
ck = json.loads((TEAM / "kill_ten_clock.json").read_text()) if (TEAM / "kill_ten_clock.json").exists() else {}
rows = []
for tic in ORDER:
    r = {"tic": tic, "pair_lap_d": PINS[tic]}
    if len(sp) and tic in set(sp.tic):
        x = sp[sp.tic == tic].iloc[-1]
        r.update(sp_n=int(x.n_visits), sp_P=x.P, sp_e=x.e, sp_dchi2=x.dchi2_par, sp_p=x.p_shuffle_par,
                 sp_K=x.K_kms, sp_swing=x.swing_pp_kms)
    if len(po) and tic in set(po.tic):
        x = po[po.tic == tic].iloc[-1]
        r.update(pos_n=int(x.n_transits), pos_P=x.P, pos_e=x.e, pos_dchi2=x.dchi2_par,
                 pos_p=x.p_shuffle_par, pos_a_phot=x.a_phot_mas)
    if tic in ck:
        for kind, pre in (("tess", "tess_"), ("gaia", "gaia_")):
            if kind in ck[tic] and isinstance(ck[tic][kind], dict) and "best_P" in ck[tic][kind]:
                x = ck[tic][kind]
                r.update({pre + "n": x.get("n"), pre + "P": x.get("best_P"), pre + "gain": x.get("gain"),
                          pre + "amp": x.get("amp_sec"), pre + "amp_err": x.get("amp_sec_err"),
                          pre + "p": x.get("p")})
    rows.append(r)
out = pd.DataFrame(rows)
out.to_csv(TEAM / "kill_ten_results.csv", index=False)
print(out.to_string(max_colwidth=40))
print("wrote", TEAM / "kill_ten_results.csv")
