from slide_asas import *
from slide_vet import vet
from slide_joint import joint
def run(s,asas=False):
    tic=ids[s]['tic']
    for name,fn in [('vet_',vet),('joint_',joint)]:
        path0=R/(name+s+'.json')
        if not path0.exists():
            x=fn(s)
            path0.write_text(json.dumps(x))
    if not asas:return
    try:retrieve(tic)
    except Exception as e:
        print(tic,str(e)[:140],flush=True);return
    for band,nh,k in [('g',8,False),('g',5,False),('V',6,False),('g',8,True),('V',6,True)]:
        file=R/(f'slide_{tic}_{band}_{nh}'+('_joint' if k else '')+'.json')
        if file.exists():continue
        try:timing(s,band,nh,k)
        except Exception as e:print(tic,band,str(e)[:100],flush=True)
if __name__=='__main__':
    for r in csv.DictReader(open('slide_results.csv')):
        if r['status']=='pass' or r['tic'] in sys.argv[1:]:
            run(r['source'],'asas' in sys.argv or r['tic'] in sys.argv[1:])
