import sys,os,importlib,zlib,collections
sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import stage,bau,ding,teile; import numpy as np; from bau import S,M
for m in ('m_lager','m_lager2','m_lager3'): importlib.import_module(m)
C=collections.Counter(); alt=M.__add__
import linecache
def add(s,o):
    f=sys._getframe(1)
    while f and 'm_lager' not in f.f_code.co_filename: f=f.f_back
    return alt(s,o)
DI=ding.Ding.__iadd__
def iadd(s,o):
    f=sys._getframe(1)
    if o is not None and hasattr(o,'tris'): C[(f.f_code.co_name,f.f_lineno)]+=o.tris
    return DI(s,o)
ding.Ding.__iadd__=iadd
for n in sys.argv[2].split(','):
    e=teile.REG[n]; k=dict(e['k']); k.pop('stufen',0); k.pop('fein',None); C.clear(); S.art=sys.argv[1]; S.q=ding.STUFEN[S.art][0]; S.spar=False; S.rng=np.random.default_rng(1); a=ding.Ding(n,e['de'],e['gruppe'],e['ersetzt'],e['note'],**k); e['fn'](a)
    print(n,sum(m.tris for m in a.netze()),'teile',[t['m'].tris for t in a.teile],[(l,c,linecache.getline(sys.modules[e['fn'].__module__].__file__,l).strip()[:48]) for (_,l),c in C.most_common(9)])
