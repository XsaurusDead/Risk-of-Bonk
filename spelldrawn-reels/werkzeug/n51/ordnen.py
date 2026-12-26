# ordnen.py: haengt je Welt alle noch fehlenden Szenen an die Warteschlange, in der Reihenfolge des Postingplans
import re,subprocess,plan
F={}
for z in subprocess.run(['../tr/v/bin/python','bau.py','alle'],capture_output=True,text=True).stdout.splitlines():
    m=re.match(r'(s\d+) fehlt: (.*)',z)
    if m:F[m[1]]=[x for x in m[2].split() if x!='-']
def welt(n):
    m=re.match(r'[a-z]+(\d)[a-z]?_',n)
    if m:return int(m[1])
    return 1 if n[:2]=='g_' else 3 if n[:3]=='sk_' else 4 if n[:2]=='d_' else 0
W={i:[] for i in range(6)}
nr=[x for t in plan.TAGE for x in t.split()]
nr=[x for x in nr if x in F]+[x for x in F if x not in nr]
for s in nr:
    for n in F[s]:
        if n not in W[welt(n)]:W[welt(n)].append(n)
for i in (1,2,3,5,0):
    p=f'q{i}.txt';alt=[z for z in open(p).read().splitlines() if z.startswith('!')]
    open(p,'w').write('\n'.join(alt+W[i])+'\n');print(i,len(W[i]),' '.join(W[i]))
