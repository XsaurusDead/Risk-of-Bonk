# Leichte Prüfung des ganzen Bauwegs mit winzigen Texturen (ein Prozess), Ergebnis nur nach $BAU/klein
import sys,os,time
os.environ['NUMBA_NUM_THREADS']='1'; sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import resource,stage,wteile,importlib; importlib.import_module('k_boss'); importlib.import_module('k_boss_riese')
Z=os.environ['BAU']+'/klein'
for n in sys.argv[1:]:
    t=time.time(); w=wteile.REG[n]['fn'](); w.tex=1024; z=w.bauen(Z+'/voll',Z+'/kreaturen',tex_voll=1024); print(n,z,round(time.time()-t),'s',w.zeit,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,'MB',flush=True)
