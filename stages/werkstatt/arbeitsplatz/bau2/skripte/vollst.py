import sys,re,glob; W='/home/user/Risk-of-Bonk/stages/werkstatt'; ST='/home/user/Risk-of-Bonk/stages/2-reifkrone'; sys.path[:0]=[W,ST+'/Quelle']; sys.dont_write_bytecode=True
import os,importlib,stage,teile
for f in sorted(glob.glob(ST+'/Quelle/m_*.py')): importlib.import_module(os.path.basename(f)[:-3])
b=set(re.findall(r'\b((?:RF|NZ)_[A-Za-z0-9ÄÖÜäöü]+)',open(ST+'/Quelle/BESTAND.md').read())); e={v['ersetzt'] for v in teile.REG.values()}
print('im Bestand',len(b),'ersetzt',len(e)); print('ohne Ersatz:',sorted(b-e)); print('Gruppen',sorted({v['gruppe'] for v in teile.REG.values()}))
import json,struct
def namen(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); return [j['nodes'][i].get('name','') for i in j['scenes'][j.get('scene',0)]['nodes']]
A=S0='/tmp/claude-0/s/770833075347/scratchpad/rw_2/v2/assets/'; rf=namen(A+'raureif.glb'); nz=[os.path.basename(p)[:-4] for p in glob.glob(A+'nordlicht/*.glb')]
print('alt',len(rf),len(nz),'ohne Ersatz:',[n for n in rf+nz if n not in e]); print('Ersatz ohne Vorbild:',sorted(x for x in e if x and x not in rf+nz))
