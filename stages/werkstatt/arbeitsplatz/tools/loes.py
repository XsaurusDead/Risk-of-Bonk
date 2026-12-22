import re,sys
def loes(p,fs):
    s=open(p).read(); i=[0]
    def r(m):
        f=fs[i[0]] if i[0]<len(fs) else None; i[0]+=1; return f(m.group(1),m.group(2)) if f else m.group(0)
    s=re.sub(r'<<<<<<< ours\n(.*?)=======\n(.*?)>>>>>>> theirs\n',r,s,flags=re.S); print(p,i[0]); open(p,'w').write(s)
def ers(o,a,b):
    assert a in o,(a,o[:300]); return o.replace(a,b)
