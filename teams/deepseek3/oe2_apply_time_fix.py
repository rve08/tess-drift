import pathlib
for fn in ["oe2_clock_stats.py","oe2_asassn_stats.py","oe2_combined.py","oe2_final_table.py","oe2_asassn_570.py","oe2_asassn_outliers.py","oe2_test_L.py","oe2_print_L.py"]:
    p=pathlib.Path(fn); s=p.read_text(encoding="utf-8")
    s=s.replace("tp = tp_gaia - 1802.5","tp = tp_gaia + 936.875").replace("tp_gaia-1802.5","tp_gaia+936.875").replace("tp=s.tperi-1802.5","tp=s.tperi+936.875").replace("s.tperi-1802.5","s.tperi+936.875")
    s=s.replace("Gaia tp is BJD-2455197.5, so tp_btjd=tp-1802.5","Gaia orbit-table tp counts from 2017.5 per board correction: tp_btjd=tp+936.875")
    p.write_text(s,encoding="utf-8")
