import sys,time; sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt','/home/user/Risk-of-Bonk/stages/4-duenenglanz/Quelle']
import numpy as np, stage, bau, ding
from bau import S
from wueste import *
def T(m): return len(m.F) if hasattr(m,'F') else sum(len(x.F) for x in m)
D={'inschrift 7.5x.42':lambda: inschrift(7.5,.42,1),'inschrift sp .5x2.5':lambda: inschrift(.5,2.5,1,spalten=True),'figur falke 2.6':lambda: figur('falke',2.6,.1),'fluegelsonne 3.5':lambda: fluegelsonne(3.5,.95,.09),'fluegelsonne 2.1 o':lambda: fluegelsonne(2.1,.46,.05,schlangen=False),'quaderwand 7.9x5.4':lambda: quaderwand(7.9,5.4,11,.95,1),'quaderwand hinten':lambda: quaderwand(7.9,5.4,11,1.2,1,fein=.3),'kranz 7.9x1.2':lambda: kranz(7.9,1.2,.62,.2),'ankh':lambda: ankh(1.35,.13),'uraeus':lambda: uraeus(.6),'kapitell':lambda: kapitell(.6,1.15),'saeule':lambda: saeule(5.75,.6),'zeichen auge':lambda: zeichen('auge',1,.04),'pharao':lambda: pharao(1.0),'wehenring':lambda: wehenring(4,.7),'fahne-zeichen ankh':lambda: zeichen('ankh',.8,.006),'feder':lambda: feder(1,.2),'block1':lambda: block(1,.5,.12,1,ab=1),'skarab':lambda: skarabaeus(.4),'edelstein':lambda: edelstein(.1)}
for k,f in D.items():
    r=[]
    for a in ('voll','pc','q','pcf','qf'):
        S.art=a; S.q=ding.STUFEN[a][0]; S.spar=False; S.rng=np.random.default_rng(1)
        try: r.append(T(f()))
        except Exception as e: r.append(repr(e)[:60])
    print(f'{k:24s}',*r)
D={'leiste 7':lambda: leiste(7,.045,.075,GOLD),'block sockel':lambda: block(7.9,.42,1.3,1,ab=5),'tafel':lambda: tafel(7,4.2),'block 0.05 .42':lambda: block(.05,.42,.07,3,HELLS,.008,0),'rundst':lambda: rohr([(0,0,0),(0,5.6,0)],.055,seg(12,6,4),zu=False)}
for k,f in D.items():
    r=[]
    for a in ('voll','pc','q','pcf','qf'):
        S.art=a; S.q=ding.STUFEN[a][0]; S.spar=False; S.rng=np.random.default_rng(1); r.append(T(f()))
    print(f'{k:24s}',*r)
