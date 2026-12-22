# Dreiecke je Bauteil-Aufruf
import sys; sys.argv=['x','Kiesel','qf']; exec(open('/tmp/claude-0/s/770833075347/scratchpad/bau4_c/mass.py').read().split("nur=[")[0])
import m_natur as N, m_hoehle as H, m_lager as L
D={'fels 11 lagen fein1':lambda:N.felsstock(8,1,1.3,1,11,7),'fels 5 fein.6':lambda:N.felsstock(3,1,1,1,5,7,fein=.6),'fels 8':lambda:N.felsstock(2.5,1.5,1.5,1,8,8),'wackerstein':lambda:N.wackerstein(.3,1),'zapfen gross':lambda:N.zapfen(4,.5,1,True,nr=48,ny=44),'pad':lambda:N.pad(.3),'lotus':lambda:N.lotus_(.2),'agave':lambda:N.agave(.9,9,1,3),'krug':lambda:L.krug(1,0,'#c86a3a'),'krug24':lambda:L.krug(1,0,'#c86a3a',n=24),'fahne':lambda:L.fahnennetz(.7,1.4),'teppich':lambda:L.teppich_(2.4,1.6),'kiste':lambda:L.kiste(.9,.65,.9),'pfosten':lambda:L.pfosten((0,0,0),2,.05),'lampe':lambda:L.haengelampe(.3),'saeule':lambda:saeule(1.72,.105,1,stiele=6),'ringmauer':lambda:L.ringmauer(.7,.98,0,.26,14,1,['#ffffff']),'rad':lambda:L.speichenrad(.5),'inschrift15':lambda:inschrift(2,.15,1,15),'kranz':lambda:hohlkehle(4.46,.42,.2),'staender':lambda:staender(1.1,.3,.26),'flsonne':lambda:sum(fluegelsonne(2.6,.5,.05,n=9),bau.M()),'inschr sp7':lambda:inschrift(.4,3.1,1,7,spalten=True),'gefaess30':lambda:gefaess([(0,0),(.12,.02),(.3,.12),(.34,.22),(.3,.22),(.1,.12),(0,.1)],GOLD,30),'edelstein':lambda:edelstein(.05),'quaste':lambda:L.quaste((0,0,0)),'wehe':lambda:wehe(2,1,.3),'wehenring':lambda:wehenring(1.8,1.7),'grus80':lambda:H.grus(80,1,.05,1),'block pc':lambda:block(1,1,1,1,ab=3)}
from wueste import *
for k,f in D.items():
    r=[]
    for a in ('voll','pc','q','pcf','qf'):
        S.art=a; S.q=ding.STUFEN[a][0]; S.spar=False; S.rng=np.random.default_rng(1)
        try: r.append(len(f().F))
        except Exception as e: r.append(repr(e)[:50])
    print(f'{k:22s}',*r)
