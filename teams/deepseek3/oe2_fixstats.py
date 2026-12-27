import re,pathlib
p=pathlib.Path("oe2_clock_stats.py"); s=p.read_text(encoding="utf-8")
s=s.replace('    in_amp = (Afit / Aexp) if Aexp > 0 else np.nan','    in_amp = Afit  # L already carries the Gaia K,P,e amplitude; expected scale = 1')
s=s.replace('    n_pass = 0\n    n_valid = 0','    n_pass = 0\n    n_valid = 0\n    n_pass_any = 0')
s=s.replace('        n_valid += 1\n        if chi0 - chif >= dchi:\n            n_pass += 1\n    pfair = n_pass / max(n_valid, 1)',
'''        n_valid += 1
        if chi0 - chif >= dchi:
            n_pass_any += 1
        bfA = float(bf[2])
        # SAME acceptance as the real orbit: larger-or-equal gain, positive, 0.2-5 expected size
        if (chi0 - chif >= dchi) and (bfA > 0) and (0.2 <= bfA <= 5.0):
            n_pass += 1
    pfair = n_pass / max(n_valid, 1)
    pfair_any = n_pass_any / max(n_valid, 1)''')
s=s.replace('dchi2=dchi, A_fit=Afit, sign_ok=sign_ok, p_fair=pfair,','dchi2=dchi, A_fit=Afit, amplitude_ratio=Afit/Aexp*s.Aexp if False else Afit, sign_ok=sign_ok, p_fair=pfair, p_fair_any=pfair_any,')
s=s.replace('verdict=verdict))','verdict=verdict))')
p.write_text(s,encoding="utf-8")
