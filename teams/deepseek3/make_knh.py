"""Create the kill-next-hidden speed script from the new-hidden one."""
import pathlib

p = pathlib.Path(__file__).resolve().parent
s = (p / "new_hidden_speeds.py").read_text(encoding="utf-8")
s = s.replace('cache" / "new_hidden"', 'cache" / "kill_next_hidden"')
s = s.replace("new_hidden_speeds.csv", "knh_speeds.csv")
s = s.replace("    for tic in TARGETS.ID:\n",
              '    order = ["390299306"] + [t for t in TARGETS.ID if t != "390299306"]\n    for tic in order:\n')
(p / "knh_speeds.py").write_text(s, encoding="utf-8")
print("written", (p / "knh_speeds.py"))
