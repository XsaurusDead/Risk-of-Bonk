# Dreiecke je Quellzeile eines Modells: python3 kosten.py art Name,Name
import sys; av=sys.argv; sys.argv=['x']; exec(open('/tmp/claude-0/s/770833075347/scratchpad/bau4_c/mass.py').read().split("nur=[")[0]); sys.argv=av
import collections, asset
def lauf(name,art):
    e=teile.REG[name]; k=dict(e['k']); k.pop('stufen',0); k.pop('fein',None); S.art=art; S.q=ding.STUFEN[art][0]; S.spar=False; S.rng=np.random.default_rng(zlib.crc32(name.encode())); a=ding.Ding(name,e['de'],e['gruppe'],e['ersetzt'],e['note'],**k); Z=collections.Counter()
    def such():
        f=sys._getframe(2); Lz=[]
        while f and 'mass' not in f.f_code.co_filename and f.f_code.co_name!='lauf':
            if '/m_' in f.f_code.co_filename: Lz.append(f.f_lineno)
            f=f.f_back
        return Lz[-1] if Lz else 0
    K=type(a)
    class L(K):
        def __iadd__(s,m): Z[such()]+=len(m.F); return super().__iadd__(m)
        def teil(s,m,*q,**w): Z[such()]+=len(m.F); return super().teil(m,*q,**w)
        def tuch(s,m,*q,**w): Z[such()]+=len(m.F); return super().tuch(m,*q,**w)
        def wiege(s,m,*q,**w): Z[such()]+=len(m.F); return super().wiege(m,*q,**w)
    a.__class__=L; e['fn'](a); return Z
import inspect
for n in av[2].split(','):
    for art in av[1].split(','):
        Z=lauf(n,art); src=open(inspect.getsourcefile(teile.REG[n]['fn'])).read().split('\n'); print('==',n,art,sum(Z.values()))
        for l,t in Z.most_common(14): print('  ',t,l,src[l-1].strip()[:130])
