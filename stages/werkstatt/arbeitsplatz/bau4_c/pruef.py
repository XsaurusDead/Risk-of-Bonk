import sys,os,time; os.environ.setdefault('BAU','/tmp/claude-0/s/770833075347/scratchpad/bau4_c'); av=sys.argv; sys.argv=['x']; exec(open('/tmp/claude-0/s/770833075347/scratchpad/bau4_c/mass.py').read().split("nur=[")[0]); sys.argv=['x','/home/user/Risk-of-Bonk/stages/4-duenenglanz']; import bauen
for n in av[2].split(','):
    r=[]
    for a in av[1].split(','):
        try: q=bauen.bauen((n,a)); A_=q[2]; P=f'{S0}/bau4_c/probe_{n}_{a}.glb'; A_.einzeln(P); r.append(f'{a}:{sum(len(m.F) for m in A_.netze())}'); os.remove(P)
        except Exception: r.append(a+':FEHLER'); traceback.print_exc(limit=-3)
    print(n,*r,flush=True)
