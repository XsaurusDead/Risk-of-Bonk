import sys,re
def lies(f):
    t=open(f).read(); d={}
    for q in t.split('REST')[0].replace('|',';').split(';'):
        m=re.match(r'\s*(\S.*?) (\d+)/(\d+)/(\d+)/(\d+)/(\d+)/(\d+)\s*$',q)
        if m: d[m[1]]=[int(x) for x in m.groups()[1:]]
    return d
a,b=lies(sys.argv[1]),lies(sys.argv[2]); print(open(sys.argv[1]).read()[:40],'|',open(sys.argv[2]).read()[:40])
for i,n in ((0,'gesamt'),(1,'nah'),(2,'S1'),(3,'S2'),(4,'S3')): print(n,sum(v[i] for v in a.values()),sum(v[i] for v in b.values()))
for k in sorted(set(a)|set(b),key=lambda k:-abs(b.get(k,[0]*6)[0]-a.get(k,[0]*6)[0]))[:30]: print(k,a.get(k),b.get(k))
