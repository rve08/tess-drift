"""every TESS sector of the chosen stars"""
import sys,json,os,concurrent.futures as cf
sys.path.insert(0,'/home/claude/rv/dep')
from tess2 import names,grab
D='/home/claude/rv/te/';P=json.load(open(D+'plan.json'));U={u['tic']:u for k in 'EFN' for u in P[k]}
def one(t):
    u=U[t];d=D+f'lc/{t}/';n=0
    for s in u['sec']:
        for p,uu in names(t,s):
            if grab(uu,d+f's{s:04d}_{p}.fits'): n+=1;break
    return t,n,u['sec'],u['id'],round(u['Plap'],2)
with cf.ThreadPoolExecutor(5) as ex:
    for r in ex.map(one,sys.argv[1:]): print(*r)
