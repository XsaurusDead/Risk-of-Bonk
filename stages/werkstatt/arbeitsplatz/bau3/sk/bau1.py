"""bauen.py mit Auswahl der Modellmodule: MOD=m_fels,m_tore python3 bau1.py <Ordner> Namen …"""
import sys, os, glob, runpy
W='/home/user/Risk-of-Bonk/stages/werkstatt'; sys.path.insert(0,W); g0=glob.glob; mod=os.environ.get('MOD')
if mod: glob.glob=lambda p,**k:[f for f in g0(p,**k) if not p.endswith('m_*.py') or os.path.basename(f)[:-3] in mod.split(',')]
sys.argv=[W+'/bauen.py']+sys.argv[1:]; runpy.run_path(W+'/bauen.py',run_name='__main__')
