import re,sys
def loes(p,fs):
    s=open(p).read(); i=iter(fs)
    s=re.sub(r'<<<<<<< [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n',lambda m:next(i)(m[1],m[2]),s,flags=re.S)
    assert '<<<<<<<' not in s and next(i,None) is None; open(p,'w').write(s)
def layout(a,b):
    a=''.join(l for l in a.splitlines(True) if 'const dp =' not in l); return a+b
def level(a,b):
    return b+''.join(l for l in a.splitlines(True) if 'gangart(' in l)
def welt2(a,b):
    A=a.splitlines(True); B=b.splitlines(True); return A[0]+''.join(l for l in B if 'L.flowers' not in l and 'L.small' not in l)+A[1]
loes('v2/js/layout1.js',[layout]); loes('v2/js/level1.js',[level]); loes('v2/js/world1.js',[lambda a,b:a+b,welt2])
s=open('v2/js/world1.js').read(); n='L.pond.r + 1.5 && H(o.x, o.z) < wasserY'; assert s.count(n)==1; s=s.replace(n,'L.pond.r + 3.5 && H(o.x, o.z) < wasserY'); open('v2/js/world1.js','w').write(s)
