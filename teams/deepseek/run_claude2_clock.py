"""Run claude2's own clock() code on the two stars, using the slide tarballs."""
import glob, os, sys
import numpy as np

SL = os.path.join("cache", "claude2_slide")
src = open(os.path.join("..", "claude", "chat2", "code", "slide", "sl.py"), encoding="utf-8").read()
# replace the hard-coded top-level settings
src = src.replace("W='/home/claude/rv/sl';G=W+'/gpt/';tau=2*np.pi",
                  f"W={SL!r};G={SL.replace(os.sep, '/') + '/'!r};tau=2*np.pi")
ns = {}
exec(compile(src, "sl_local.py", "exec"), ns)
clock = ns["clock"]; BY = ns["BY"]

for tic in [241124870, 28006159]:
    c = clock(str(tic))
    print("===", tic, "P", c["P"], "H", c["H"], "N", c["N"], "band", c["band"])
    print("cols", list(c.keys()))
    for k in ["t", "y", "e", "n"]:
        print(k, np.shape(c[k]))
    print("t range", np.nanmin(c["t"]), np.nanmax(c["t"]), "y range", np.nanmin(c["y"]), np.nanmax(c["y"]))
    np.savez(f"claude2_clock_{tic}.npz", **{k: np.asarray(v) for k, v in c.items() if k not in ("band",)})
