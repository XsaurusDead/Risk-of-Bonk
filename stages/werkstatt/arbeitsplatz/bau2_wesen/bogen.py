"""Filmbogen aus mehreren Kreaturen: bogen.py out spalten 'Name[:art] dir zoom Clip:t,t …' …"""
import sys, json, subprocess
out, cols = sys.argv[1], int(sys.argv[2]); L = []
for z in sys.argv[3:]:
    nm, d, zo, *cl = z.split(); n, _, a = nm.partition(':'); url = {'q': f'/b/kreaturen/{n}Quest.glb', 'pc': f'/b/kreaturen/{n}.glb', '': f'/m/Modelle/Kreaturen/{n}.glb'}[a]
    for c in cl: k, ts = c.split(':'); ts = [float(x) for x in ts.split(',')]; ts += [ts[-1]] * (-len(ts) % cols); L += [dict(url=url, name=f'{n} {k} {t}', clip=k, t=t, dir=json.loads(d), zoom=float(zo)) for t in ts]
json.dump(L, open(f'tools/.f.{out}.json', 'w')); w = 2000 // cols; print(subprocess.run(['node', 'tools/wiese.cjs', f'tools/.f.{out}.json', f'outh/{out}.png', str(cols), str(w), str(int(w * .82))], capture_output=True, text=True).stdout.strip().splitlines()[-1:])
