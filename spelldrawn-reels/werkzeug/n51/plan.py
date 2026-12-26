# plan.py: Postplan ab 27.12.2026, 4 Posts am Tag je Plattform. "plan.py" zeigt ihn, "plan.py tag 2026-12-27 <commit>" gibt die Karten eines Tages aus, "plan.py json" schreibt plan.json
import sys, json, datetime as D, subprocess
from texte import R
TAGE = """s04 s09 s05 s08|s14 s06 s10 s13|s12 s07 s17 s19|s15 s11 s18 s20|s21 s16 s22 s26|s40 s28 s33 s23|s32 s24 s44 s31|s35 s27 s38 s37|s47 s25 s48 s29|s36 s39 s42 s34|s41 s45 s30 s49|s43 s46 s50""".split('|')
ZEIT = dict(i=dict(mo='10:00 12:30 17:00 19:00', so='10:00 12:30 15:30 18:30', x='10:00 12:00 15:30 18:00'),
            t=dict(sa='10:20 13:30 17:00 20:00', so='10:20 13:40 16:30 20:00', x='10:20 14:00 18:20 20:30'),
            y=dict(x='09:40 13:00 16:00 19:20'))
DREH = [dict(i=0, t=2, y=3), dict(i=1, t=3, y=2), dict(i=2, t=0, y=1), dict(i=3, t=1, y=0)]
def plan():
    A = []; d = D.date(2026, 12, 27)
    for k, z in enumerate(TAGE):
        T = z.split(); w = 'mo di mi do fr sa so'.split()[d.weekday()]
        for p in 'ity':
            Z = ZEIT[p].get(w, ZEIT[p]['x']).split()
            for s in range(4):
                j = (s + DREH[k % 4][p]) % 4
                if j < len(T): A.append(dict(tag=str(d), p=p, zeit=Z[s], nr=T[j], slot=s))
        d += D.timedelta(1)
    return A
A = plan()
for p in 'ity':
    N = [a['nr'] for a in A if a['p'] == p]; assert len(N) == len(set(N)) == 47 and set(N) == set(R) - {'s01', 's02', 's03'}, (p, len(N), set(R) - set(N))
for t in {a['tag'] for a in A}:
    for s in range(4): X = [a['nr'] for a in A if a['tag'] == t and a['slot'] == s]; assert len(X) == len(set(X)), (t, s, X)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'tag':
        for x in A:
            if x['tag'] == a[1] and (len(a) < 4 or x['p'] in a[3]): print('##', x['p'], x['nr'], x['zeit']); print(subprocess.run([sys.executable, 'karte.py', a[2], x['nr'], x['p'], f"{x['tag']}T{x['zeit']}:00"], capture_output=True, text=True).stdout)
    elif a and a[0] == 'json': json.dump([x | dict(name=R[x['nr']]['name']) for x in A], open('plan.json', 'w')); print(len(A))
    else:
        for t in sorted({x['tag'] for x in A}): print(t, *[p + ': ' + ' '.join(f"{x['zeit']}={x['nr']}" for x in A if x['tag'] == t and x['p'] == p) for p in 'ity'], sep='  ')
