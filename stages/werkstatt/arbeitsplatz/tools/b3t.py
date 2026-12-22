"""Fehlertest ohne Schatten: b3t.py art,art Name,Name"""
import sys, os, time, zlib, traceback
ST = '/home/user/Risk-of-Bonk/stages/3-erzherz'; arts, namen = sys.argv[1].split(','), sys.argv[2:]; sys.path[:0] = ['/home/user/Risk-of-Bonk/stages/werkstatt', ST + '/Quelle']; sys.dont_write_bytecode = True
import stage, bau, asset, teile, ding, numpy as np; from bau import S; import m_technik
for n, e in teile.REG.items():
    if namen and n not in namen[0].split(','): continue
    z = []
    for art in arts:
        S.art = art; S.q = ding.STUFEN[art][0]; S.spar = False; S.rng = np.random.default_rng(zlib.crc32(n.encode())); k = dict(e['k']); k.pop('stufen', 0); a = ding.Ding(n, e['de'], e['gruppe'], e['ersetzt'], e['note'], **k); t = time.time()
        try: e['fn'](a); lo, hi = a.ganz().box(); z.append(f'{art}:{int(a.tris())} ({time.time() - t:.1f}s)')
        except Exception as x: tb = traceback.extract_tb(x.__traceback__); z.append(f'{art} FEHLER {x!r} ' + ' < '.join(f'{os.path.basename(q.filename)}:{q.lineno}' for q in tb[::-1][:4])[:200])
    print(n.ljust(20), ' '.join(z), lo.round(3).tolist(), hi.round(3).tolist())
