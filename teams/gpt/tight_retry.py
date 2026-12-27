from tight_get import *
from lens_inventory import inventory
def batch(ids,key):
 if len(ids)<25:return inventory(ids,key)
 def sub(i):
    try:return inventory(ids[i:i+24],key+'_'+str(i))
    except Exception as e:
        print(e,flush=True)
        return inventory(ids[i:i+24],key+'_'+str(i))
 with dg.ThreadPoolExecutor(4) as pool:return sum(pool.map(sub,range(0,len(ids),24)),[])
dg.inventory=batch
dg.mast()
