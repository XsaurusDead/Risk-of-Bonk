"""zaehlm.py Name [stufe] – welche Zeile eines Modells wieviele Dreiecke beiträgt."""
import sys,os,glob,importlib,zlib,collections,traceback; ST='/home/user/Risk-of-Bonk/stages/4-duenenglanz'; sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',ST+'/Quelle']
import numpy as np, stage, bau, ding, teile, asset
from bau import S
for f in sorted(glob.glob(ST+'/Quelle/m_*.py')): importlib.import_module(os.path.basename(f)[:-3])
n=sys.argv[1]; art=sys.argv[2] if len(sys.argv)>2 else 'voll'; e=teile.REG[n]; k=dict(e['k']); [k.pop(x,0) for x in('stufen','fein')]; S.art=art; S.q=ding.STUFEN[art][0]; S.spar=False; S.rng=np.random.default_rng(zlib.crc32(n.encode())); a=ding.Ding(n,e['de'],e['gruppe'],e['ersetzt'],e['note'],**k)
C=collections.Counter(); K=type(a); o1=K.__iadd__; o2=K.teil
def wo(): 
    for f in traceback.extract_stack()[::-1]:
        if '/m_' in f.filename or 'wueste' in f.filename: return f'{os.path.basename(f.filename)}:{f.lineno} {f.line[:90]}'
def ia(s,m): C[wo()]+=len(m.F); return o1(s,m)
def te(s,m,*x,**y): C[wo()]+=len(m.F); return o2(s,m,*x,**y)
K.__iadd__=ia; K.teil=te; e['fn'](a)
for z,c in C.most_common(14): print(c,z)
print('Summe',sum(C.values()))
