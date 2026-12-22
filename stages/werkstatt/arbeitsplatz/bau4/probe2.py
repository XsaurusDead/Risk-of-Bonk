import sys; sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt','/tmp/claude-0/s/770833075347/scratchpad/bau4/mein/Quelle']; sys.argv=['x','/tmp/claude-0/s/770833075347/scratchpad/bau4/mein']
import stage,bau,asset,teile,ding,m_tempel,m_statuen,m_pyramiden,m_magie
from bau import S
for n in ('Hallensaeule','Banner','Saeule'):
  for art in ('pc','q','qf'):
    S.art=art; S.q=ding.STUFEN[art][0]; e=teile.REG[n]; a=ding.Ding(n,'','','','',ao=.4); e['fn'](a); print(n,art,a.tris())
