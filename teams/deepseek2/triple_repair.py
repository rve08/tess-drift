import io

p = "teams/deepseek2/kill_triple_eclipses.md"
s = io.open(p, encoding="utf-8").read()
s = s.replace("gaia_source.csv, " + chr(9) + "ic_info.json",
              "gaia_source.csv, tic_info.json")
s = s.replace("cache/triple_eclipses/clear_*, phot_*.npz, \r\nesid_*.npz",
              "cache/triple_eclipses/phot_*.npz, resid_*.npz")
s = s.replace("cache/triple_eclipses/clear_*, phot_*.npz, \nesid_*.npz",
              "cache/triple_eclipses/phot_*.npz, resid_*.npz")
s = s.replace("cache/triple_eclipses/clear_*, phot_*.npz, \resid_*.npz",
              "cache/triple_eclipses/phot_*.npz, resid_*.npz")
s = s.replace(chr(7) + "sassn_corr_*.csv", "asassn_corr_*.csv")
io.open(p, "w", encoding="utf-8").write(s)
print("tabs", s.count(chr(9)), "bell", s.count(chr(7)))
print(s[s.find("## Files"):])
