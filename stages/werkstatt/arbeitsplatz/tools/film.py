# film.py out Name[:art] dir zoom Clip:t,t,t … -> Filmstreifen, eine Zeile je Clip
import sys, json, subprocess
out, nm, d, z = sys.argv[1:5]; n, _, a = nm.partition(':'); a = a or 'q'; url = {'q': f'/b/kreaturen/{n}Quest.glb', 'pc': f'/b/kreaturen/{n}.glb', 'voll': f'/m/Modelle/Kreaturen/{n}.glb'}[a]; it = []; cols = 0
for c in sys.argv[5:]:
    k, ts = c.split(':'); ts = [float(x) for x in ts.split(',')]; cols = max(cols, len(ts)); it.append((k, ts))
L = []
for k, ts in it:
    for t in ts + [ts[-1]] * (cols - len(ts)): L.append(dict(url=url, name=f'{k} {t}', clip=k, t=t, dir=json.loads(d), zoom=float(z)))
json.dump(L, open(f'tools/.f.{out}.json', 'w')); print(subprocess.run(['node', 'tools/wiese.cjs', f'tools/.f.{out}.json', f'outh/{out}.png', str(cols), str(1920 // cols), str(int(1920 // cols * .92))], capture_output=True, text=True).stdout.strip().splitlines()[-1:])
