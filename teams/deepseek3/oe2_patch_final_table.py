s=open("oe2_final_table.py",encoding="utf-8").read()
s=s.replace('for pref,df in [("TESS",tt),("ASASSN",aa)]:\n        if len(df):\n            z=df.iloc[0]; row[pref+"_nblocks"]=int(z.n_blocks);',
'for pref,df,ncol in [("TESS",tt,"n_tess"),("ASASSN",aa,"n_blocks")]:\n        if len(df):\n            z=df.iloc[0]; row[pref+"_nblocks"]=int(z[ncol]);')
open("oe2_final_table.py","w",encoding="utf-8").write(s)
