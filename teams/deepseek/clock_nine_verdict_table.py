"""Build the final nine-star verdict table and verdict_nine_table.csv."""
import numpy as np
import pandas as pd

C = pd.read_csv("teams/deepseek/clock_nine_compare_table.csv").set_index("tic")
D = pd.read_csv("teams/deepseek/clock_nine_date_errors.csv").set_index("tic")
S = pd.read_csv("teams/deepseek/clock_nine_speed_errors.csv").set_index("tic")
J = pd.read_csv("teams/deepseek/clock_nine_joint_fit.csv").set_index("tic")
M = pd.read_csv("teams/deepseek/clock_nine_models.csv").set_index("tic")
SP = pd.read_csv("teams/deepseek2/speeds_nine.csv").set_index("tic")

c2 = {
    63562828: (2457, 2433, 2480, 0.55),
    232530517: (2732, 2690, 2762, 0.73),
    258090106: (2809, 2771, 2848, 0.58),
    194386142: (3215, 3109, 3338, 0.13),
    49086824: (3215, 3127, 3293, 0.10),
    241124870: (3361, 3317, 3405, 0.20),
    28006159: (4230, 4042, 4362, 0.32),
}
verdict = {
    63562828: "STANDS",
    232530517: "DOUBTFUL",
    258090106: "STANDS",
    194386142: "STANDS",
    49086824: "STANDS",
    241124870: "STANDS",
    28006159: "STANDS",
    354158980: "STANDS",
    39718089: "DEAD",
}
reason = {
    63562828: "clock and speeds fit one orbit (joint dchi2=1.9); sign anti-phase; Claude2 lap 2457 is 2.5 sigma (my local error) above my 2394; stretch agrees",
    232530517: "joint fit costs dchi2=45 raw / 12 scaled for 3 shared params; periastron date differs ~210 d (~3 sigma) and e .606 vs .749; lap compatible within speed error; Claude2 2732 matches joint P 2725",
    258090106: "joint dchi2=0.1; all three parameters compatible; speeds have huge P error (1958 d)",
    194386142: "joint dchi2=5.8 raw / 3.3 scaled; values compatible; Claude2 lap 3215 sits above my 2921",
    49086824: "joint dchi2=3.4; joint P 3094, e .094 matches Claude2 3215 and e .10; my clock-only P 2713 is broad",
    241124870: "joint dchi2=3.7; joint P 3379, e .207 matches Claude2 3361 and e .20; speed P at 6000 d edge with huge error",
    28006159: "joint dchi2=0.6; all agree with Claude2 4230, e .32",
    354158980: "joint dchi2=11.4 raw / 5.8 scaled (p~0.12); clock P 3301 and speed 2602 overlap in errors; no Claude2 row; positions 3272, e .858",
    39718089: "joint dchi2=170.6 raw / 136 scaled; P differs 20 sigma, e 5.5 sigma, date differs; speed e=.900 at boundary driven by an outlier; no Claude2 row",
}
rows = []
for tic in [63562828, 232530517, 258090106, 194386142, 49086824, 241124870, 28006159, 354158980, 39718089]:
    r = C.loc[tic]; d = D.loc[tic]; s = S.loc[tic]; j = J.loc[tic]; m = M.loc[tic]; sp = SP.loc[tic]
    sep_scaled = r.chi2_par if False else None
    sep_scaled = j.chi2_clock_sep / j.scale_clock ** 2 + j.chi2_speed_sep / j.scale_speed ** 2
    dc_scaled = j.chi2_joint_scaled - sep_scaled
    sigP = (r.P_spd - r.P_clk) / np.hypot(r.P_clk_err, s.P_err_fit)
    sige = (r.e_spd - r.e_clk) / np.hypot(r.e_clk_err, s.e_err_fit)
    rows.append(dict(
        tic=tic, verdict=verdict[tic], reason=reason[tic],
        P_clock=r.P_clk, P_clock_err=r.P_clk_err, P_speed=r.P_spd, P_speed_err=s.P_err_fit,
        stretch_clock=r.e_clk, stretch_clock_err=r.e_clk_err,
        stretch_speed=r.e_spd, stretch_speed_err=s.e_err_fit,
        Tperi_clock=r.Tperi_clk, Tperi_clock_err=d.date_err_full,
        Tperi_speed=r.Tperi_spd, Tperi_speed_err=s.date_err_fit,
        sigma_P=float(sigP), sigma_e=float(sige),
        sign_corr=r.sign_corr_clock_vs_speed,
        joint_dchi2_raw=float(j.dchi2_joint_vs_sep),
        joint_dchi2_scaled=float(dc_scaled),
        joint_P=float(j.P_joint), joint_e=float(j.e_joint), joint_Tperi=float(j.Tperi_joint),
        claude2_lap=c2.get(tic, (np.nan,))[0], claude2_lap_lo=c2.get(tic, (np.nan, np.nan, np.nan, np.nan))[1],
        claude2_lap_hi=c2.get(tic, (np.nan, np.nan, np.nan, np.nan))[2],
        claude2_stretch=c2.get(tic, (np.nan, np.nan, np.nan, np.nan))[3],
        speed_at_clock_dchi2=float(pd.read_csv("teams/deepseek/clock_nine_speed_at_clock.csv").set_index("tic").loc[tic, "dchi2_clock_vs_speedbest"]) if False else np.nan,
    ))
out = pd.DataFrame(rows)
out.to_csv("teams/deepseek/verdict_nine_table.csv", index=False)
print(out[["tic", "verdict", "P_clock", "P_speed", "stretch_clock", "stretch_speed", "joint_dchi2_raw", "joint_dchi2_scaled", "sigma_P", "sigma_e", "sign_corr"]].to_string())
