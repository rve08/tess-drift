s=open("oe2_clock_stats.py",encoding="utf-8").read()
s=s.replace('oc_tess.csv','oc_asassn.csv').replace('tess_clock_stats.csv','asassn_clock_stats.csv').replace('no usable TESS clock','no usable ASAS-SN clock').replace('skip TESS','skip ASAS-SN').replace('n_tess','n_blocks')
open("oe2_asassn_stats.py","w",encoding="utf-8").write(s)
