import os,sys,time,cProfile,pstats
os.environ['NUMBA_NUM_THREADS']='4'; W='/home/user/Risk-of-Bonk/stages'; sys.path[:0]=[W+'/werkstatt',W+'/1-morgenhain/Quelle']
import stage,wteile,wesen,k_tiere
w=wteile.REG['fox']['fn']()
def lauf(): w.netz(); w.abwickeln(); w.federn(); w.fein=w.feiner(w.unter); P,N,UV,F,PG=w.fein; w.aov=w.ao(P,N,F,PG); w.backen(1024)
p=cProfile.Profile(); p.runcall(lauf); print(w.zeit); pstats.Stats(p).sort_stats('tottime').print_stats(14)
