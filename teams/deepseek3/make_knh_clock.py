"""Create the kill-next-hidden TESS clock run from the new_hidden one."""
import pathlib

p = pathlib.Path(__file__).resolve().parent
s = (p / "new_hidden_clock_run.py").read_text(encoding="utf-8")
s = s.replace('TEAM = L.TEAM\nCACHE = L.CACHE', 'TEAM = L.TEAM\nCACHE = TEAM / "cache" / "kill_next_hidden"')
s = s.replace('pd.read_csv(TEAM / "cache" / "new_hidden" / "targets.csv"',
              'pd.read_csv(TEAM / "cache" / "kill_next_hidden" / "targets.csv"')
s = s.replace("TICS = list(TGT.ID)", 'TICS = ["390299306"] + [t for t in TGT.ID if t != "390299306"]')
s = s.replace("new_hidden_clock_oc.csv", "knh_clock_oc.csv")
s = s.replace("new_hidden_tess_oc.csv", "knh_tess_oc.csv")
(p / "knh_clock_run.py").write_text(s, encoding="utf-8")
print("written", (p / "knh_clock_run.py"))
