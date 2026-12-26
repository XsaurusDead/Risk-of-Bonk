import json,sys,collections as C
D=[]
for f in sys.argv[1:]:
    D+=json.load(open(f))['data']
t=C.defaultdict(C.Counter);z=C.Counter();T=C.defaultdict(C.Counter);bad=[]
for p in D:
    d=p['publicationDate']['dateTime'];n=p['providers'][0]['network'];s=p['providers'][0]['status']
    if p['draft'] or d<'2026-12-26T18': continue
    t[d[:10]][n]+=1;z[(d,n)]+=1;T[n][p['text']]+=1
    if d<'2026-12-27': print(d[5:16],n,s,p['providers'][0].get('detailedStatus'),repr(p['text'][:40]))
    w=p['text'].count('#')
    if w!=5 or 'oming soon' not in p['text'] or not p['media'] or not p['autoPublish'] or s not in('PENDING','PUBLISHED'): bad.append((d,n,s,w))
for k in sorted(t): print(k,dict(t[k]))
print('doppelte Texte je Netz',[(n,x[:40]) for n in T for x,c in T[n].items() if c>1],'gleiche Zeit im Netz',[k for k,c in z.items() if c>1],'auffaellig',bad)
