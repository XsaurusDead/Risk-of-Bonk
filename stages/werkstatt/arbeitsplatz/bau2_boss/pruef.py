# Prüft die gebauten Dateien: Dreiecke, Größe, tiefster Punkt je Clip, letztes Bild von Death/Leap
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); import numpy as np, strahl
V='/home/user/Risk-of-Bonk/stages/2-reifkrone/Modelle/Kreaturen/'; B=os.path.dirname(os.path.abspath(__file__))+'/kreaturen/'; A=os.path.dirname(os.path.abspath(__file__))+'/vorher1/voll/'
for n in sys.argv[1:] or ('FrostColossus','FrostGiant','FrostKnight'):
    for art,p in (('voll',V+n+'.glb'),('pc',B+n+'.glb'),('q',B+n+'Quest.glb')):
        o=strahl.lade(p); P=o['P']; j=o['j']; print(n,art,len(o['F']),'Dreiecke',round(os.path.getsize(p)/1e6,2),'MB  Feld',P.min(0).round(3),P.max(0).round(3),'Texturen',o['fa'].shape[:2],o['re'].shape[:2] if o['re'] is not None else None,'Clips',len(j['animations']))
        if art=='voll': Q=strahl.lade(A+n+'.glb')['P']; print('   vorher Feld',Q.min(0).round(3),Q.max(0).round(3))
        L=[]
        for a in j['animations']:
            T=max(o['acc'](s['input']).max() for s in a['samplers']); y=[strahl.pose(o,a['name'],t)[0][:,1] for t in np.linspace(0,T,7 if art!='q' else 5)]; L.append(f"{a['name']} {T:.1f}s {min(q.min() for q in y):+.2f}"+(f" | letztes Bild: tief {y[-1].min():+.2f} hoch {y[-1].max():.2f} Mitte {y[-1].mean():.2f} (Stand {P[:,1].max():.2f}/{P[:,1].mean():.2f})" if a['name'] in ('Death','Leap') else ''))
        print('   '+'; '.join(L),flush=True)
