import sys;ARG=sys.argv[1:];exec(open('/home/claude/rv/we/run.py').read());import io,contextlib
KW={'394277090':dict(wd=.012,start=(.645,.355,.46)),'196433833':dict(wd=.05,half=.7,start=(.66,.34,.33)),'283270571':dict(wd=.12,J=.5,rounds=2),'107947020':dict(wd=.12,rounds=2,skip=(34,),start=(.6,.4,1.1)),'283027405':dict(wd=.2,fixsec=.328,start=(.58,.42,.7)),'143149326':dict(wd=.1),'287996698':dict(wd=.1),'9825807':dict(wd=.12,J=1.),'400590337':dict(half=2.6,wide=4.,wd=.1,J=1.,binm=20),'357031563':dict(wd=.1),'218256281':dict(half=2.6,wide=4.,wd=.1,J=1.,binm=20),'346695400':dict(half=4.,wide=5.,wd=.1,J=1.,binm=30),'100527598':dict(wd=.1,J=.7)}
for t in ARG:
    b=io.StringIO()
    try:
        with contextlib.redirect_stdout(b): S,R=full(t,**KW.get(t,{}))
        print('\n###',t,'\n'.join(l[:420] for l in b.getvalue().splitlines() if 'main' in l or 'rms' in l or 'size ratio' in l));W=weights(pickle.load(open(f'/home/claude/rv/we/res_{t}.pkl','rb')),S.D['g']);json.dump(W,open(f'/home/claude/rv/we/w_{t}.json','w'))
    except Exception as x: print('\n###',t,'FAILED',repr(x)[:300],b.getvalue()[-600:])
    sys.stdout.flush()
