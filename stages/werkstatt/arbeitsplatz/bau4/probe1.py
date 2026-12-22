import sys; sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt','/home/user/Risk-of-Bonk/stages/4-duenenglanz/Quelle']; sys.argv=['x','/home/user/Risk-of-Bonk/stages/4-duenenglanz']
import stage,bau,asset,teile,ding,m_magie
from bau import S
for art in ('voll','pc','q','pcf'):
    S.art=art; S.q=ding.STUFEN[art][0]; e=teile.REG['Ankunft']; a=ding.Ding('Ankunft','','','','',ao=.4); e['fn'](a); print(art,a.tris())
