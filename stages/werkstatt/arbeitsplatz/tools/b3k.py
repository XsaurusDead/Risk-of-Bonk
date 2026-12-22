"""Skizze: b3k.py wie b3b.py, aber ohne Schatten, ohne Dateien, ein Prozess – nur zum Prüfen der Form."""
src = open('/tmp/claude-0/s/770833075347/scratchpad/tools/b3b.py').read().replace("n, art, a, dt = bauen.eins((n, art))", "n, art, a, dt = roh(n, art)").replace("a.einzeln(p); ", "").replace("get('PROZ', 2)", "get('PROZX', 1)")
kopf, rest = src.split("def job(j):"); exec(kopf + '''
import zlib, teile, ding, traceback; from bau import S
def roh(n, art):
    e = teile.REG[n]; k = dict(e['k']); k.pop('stufen', 0); k.pop('fein', 0); S.art = art; S.q = ding.STUFEN[art][0]; S.spar = False; S.rng = np.random.default_rng(zlib.crc32(n.encode())); a = ding.Ding(n, e['de'], e['gruppe'], e['ersetzt'], e['note'], **k)
    try: e['fn'](a); a.heilen(); return n, art, a, 0
    except Exception as x: traceback.print_exc(); return n, art, None, repr(x)
def job(j):''' + rest)
