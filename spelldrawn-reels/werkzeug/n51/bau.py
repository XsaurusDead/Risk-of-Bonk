# bau.py: baut jedes Reel, sobald alle seine Szenen gedreht sind. Reihenfolge in bau.txt (eine Nummer je Zeile, jederzeit erweiterbar), Protokoll in bau.log; "stopp" beendet
import re, os, sys, time, glob, subprocess as sp
os.chdir('/tmp/reelwerkstatt/n51'); PY = '../tr/v/bin/python'
MUST = re.compile(r"'((?:d|de|w\d[a-z]?|e\d|m\d|o\d|h\d?|g|r\d|k|sk|s|m)_[a-z0-9]+)'")
def szenen(nr):
    t = open(f'reels/{nr}.py').read(); S = set(MUST.findall(t))
    if nr == 's37': S |= {f'm{i}_{k}' for i in range(1, 6) for k in ('hin', 'vor')}
    if nr == 's47': S |= {'m_' + n for n in ('kael', 'niva', 'sylva', 'orin', 'vesper', 'corvin', 'naia', 'tiko')}; S.discard('m_')
    return S
def fertig():
    F = set()
    for p in glob.glob('a*.log'):
        for z in open(p, errors='ignore'):
            m = re.match(r'"?([a-z]+\d?[a-z]?_[a-z0-9]+) (\d+) .*in \d+ s', z)
            if m and os.path.exists(f'film/{m[1]}_{int(m[2]) - 1:04d}.jpg'): F.add(m[1])
    return F
def fehlt(nr): return sorted(szenen(nr) - fertig())
if __name__ == '__main__':
    if len(sys.argv) > 1:
        F = fertig()
        for nr in (sys.argv[1:] if sys.argv[1] != 'alle' else sorted(os.path.basename(p)[:-3] for p in glob.glob('reels/s*.py'))): print(nr, 'fehlt:', ' '.join(sorted(szenen(nr) - F)) or '-')
        sys.exit()
    log = open('bau.log', 'a', buffering=1)
    while True:
        L = [l.strip() for l in open('bau.txt') if l.strip()]
        if L and L[0] == 'stopp': break
        F = fertig(); n = next((x for x in L if not szenen(x) - F and os.path.exists(f'out/{x}.wav')), None)
        if not n: time.sleep(4); continue
        t = time.time(); r = sp.run(['nice', '-n', '5', PY, f'reels/{n}.py', 'film'], capture_output=True, text=True)
        q = sp.run(['./pruef3.sh', n], capture_output=True, text=True) if r.returncode == 0 else r
        log.write(f"== {n} {time.time() - t:.0f} s {'FEHLER' if r.returncode else 'GEBAUT'}\n{(q.stdout + q.stderr)[-900:] if r.returncode else q.stdout[-900:]}\n")
        L = [l.strip() for l in open('bau.txt') if l.strip() and l.strip() != n]; open('bau.txt', 'w').write('\n'.join(L) + '\n')
