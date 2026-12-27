p="oe2_final_table.py"; s=open(p,encoding="utf-8").read()
s=s.replace('as2=pd.concat([as_,extra],ignore_index=True)','as2=pd.concat([as_[as_.n_blocks>0],extra],ignore_index=True)')
open(p,"w",encoding="utf-8").write(s)
