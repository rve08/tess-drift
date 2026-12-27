"""Additional pixels for ambiguous transients and LP's restart."""
from r2_fetch import products,attempt,ThreadPoolExecutor,out
targets=[('427240420',77),('30313682',8),('220397947',3),('278296621',64)]
items={(o['target_name'],o['sequence_number']):o for o in products() if (o['target_name'],o['sequence_number']) in targets}
if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool:
        for name,result in zip(items,pool.map(attempt,items.values())):print(name,result)
