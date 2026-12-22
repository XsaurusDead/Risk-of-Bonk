"""Welche Bauteile kosten wie viele Dreiecke? (Aufrufe in m_burg* zählen)"""
import sys,os; sys.argv=[sys.argv[0]]+sys.argv[1:]; exec(open(os.environ['BAU']+'/kurz.py').read().split("N=[n for n")[0])
import collections, m_burg, inspect
Z=collections.Counter(); tief=[0]
def wickel(n,f):
    def g(*a,**k):
        tief[0]+=1
        try: r=f(*a,**k)
        finally: tief[0]-=1
        if (tief[0]==DEPTH or os.environ.get("ALLES") and n not in ("rundturm",)) and isinstance(r,bau.M): Z[n]+=r.tris
        return r
    return g
DEPTH=int(os.environ.get('TIEFE','1'))
mods=[m for k,m in sys.modules.items() if k.startswith('m_burg')]
for m in mods:
    for n,f in list(vars(m).items()):
        if inspect.isfunction(f) and n in ('rundturm','ringprofil','schneekranz','zapfenkranz','bfenster','konsolen','goldreif','lisenen','wandring','steinhaut','kegeldach','fahne','stange','decke','zapfenreihe','kasten','stein','flocke','raute','gewaende','spitzfenster','schneelauf','klotz','druse','eiskristall','kugel','dreh','rohr','leiste','quader','platte','flaeche'): setattr(m,n,wickel(n,f))
for art in sys.argv[2].split(','):
    Z.clear(); n=sys.argv[1]; e=teile.REG[n]; k=dict(e['k']); k.pop('stufen',0); S.art=art; S.q=ding.STUFEN[art][0]; S.rng=np.random.default_rng(1); a=ding.Ding(n,'','',None,'',**k); e['fn'](a); print(n,art,a.tris(),dict(Z.most_common()))
