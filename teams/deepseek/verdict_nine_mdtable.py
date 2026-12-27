import pandas as pd
import numpy as np
d = pd.read_csv('teams/deepseek/verdict_nine_table.csv').set_index('tic')
order = [63562828, 232530517, 258090106, 194386142, 49086824, 241124870, 28006159, 354158980, 39718089]
print('| TIC | clock P (d), e, Tperi | speed P (d), e, Tperi | joint dchi2 raw / scaled | sign r | Claude2 P (d), e |')
print('|---|---|---|---:|---:|---|')
for t in order:
    r = d.loc[t]
    c2 = '--' if pd.isna(r.claude2_lap) else f"{r.claude2_lap:.0f} ({r.claude2_lap_lo:.0f}-{r.claude2_lap_hi:.0f}), {r.claude2_stretch:.2f}"
    print(f"| {t} | {r.P_clock:.0f} +- {r.P_clock_err:.0f}, {r.stretch_clock:.2f} +- {r.stretch_clock_err:.2f}, {r.Tperi_clock:.0f} | {r.P_speed:.0f} +- {r.P_speed_err:.0f}, {r.stretch_speed:.2f} +- {r.stretch_speed_err:.2f}, {r.Tperi_speed:.0f} | {r.joint_dchi2_raw:.1f} / {r.joint_dchi2_scaled:.1f} | {r.sign_corr:.2f} | {c2} |")
