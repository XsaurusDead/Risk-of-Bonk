"""Kreaturen der Reifkrone, Teil 2: Eisskorpion."""
import mimik
from k_wesen import *


@wesen('IceScorpion', 'Eisskorpion')
def skorpion():
    w = Wesen('IceScorpion', 'Eisskorpion', f'{ALT}/IceScorpion.json', 1.8, (12500, 4000), 1024, 3, .010); w.qteil = .50; g = w.g('leib', 'chitin', amp=1.1); A, D, P_, R_, B = '#2d6fb0', '#122650', '#5fa6da', '#d6efff', '#1b3f7c'
    wurzel(w); w.schwelle = .080; w.P['Tail0'] = V3(0, .430, -.600)
    for s in (1, -1): gelenk(w, f'Elle{s}', f'Arm{s}', f'Pincer{s}', (s * .640, .560, .690)); w.knochen(f'Finger{s}', f'Pincer{s}', (s * .800, .478, 1.165)); w.knochen(f'Kiefer{s}', 'Hip', (s * .070, .400, .560))
    w.P['Tail5'] = V3(0, 1.600, .010)
    # Kopfbrust, Hinterleib aus übereinander geschobenen Platten
    g.ei('Hip', (0, .400, .260), (.300, .150, .330), B); g.ei('Hip', (0, .455, .255), (.275, .125, .315), A, (4, 0, 0), .02); g.ei('Hip', (0, .505, .30), (.150, .075, .21), P_, (6, 0, 0), .03); g.ei('Hip', (0, .395, .500), (.185, .095, .120), D, None, .03); g.ei('Hip', (0, .345, -.20), (.250, .105, .40), B, None, .04)
    seg = [(.02, .315, .150), (-.115, .330, .158), (-.250, .325, .155), (-.380, .300, .145), (-.500, .255, .130), (-.600, .200, .112)]
    for i, (z, b, h) in enumerate(seg): g.ei('Hip', (0, .420, z), (b, h, .105), A if i % 2 else '#3a80c2', (-9, 0, 0), .010); g.ei('Hip', (0, .420 + h * .62, z + .01), (b * .48, h * .42, .080), P_, (-9, 0, 0), .020); [g.ei('Hip', (s * b * .84, .405, z - .01), (.055, .060, .070), D, (0, s * 20, 0), .014) for s in (1, -1)]
    for s in (1, -1): g.kette('Hip', [(s * .040, .545, .445, .030), (s * .130, .560, .420, .040), (s * .225, .525, .345, .022)], D, k=.016); g.ei(f'Kiefer{s}', (s * .072, .375, .590), (.058, .062, .085), A, None, .012); g.kette(f'Kiefer{s}', [(s * .080, .362, .640, .034), (s * .060, .325, .715, .022)], P_, k=.01)
    b_ = w.g('beine', 'chitin', mass=.6, anteil=1.35)
    zs = (-.46, -.228, .004, .236)
    for s in (1, -1):
        for i, z in enumerate(zs):   # acht Beine: Hüftring, Schenkel, Schiene, Eisspitze
            L, K = f'Leg{s}{i}', f'Knee{s}{i}'; a = w.P[L]; kn = V3(s * (.660, .715, .715, .670)[i], (.630, .660, .660, .640)[i], (-.800, -.370, .060, .480)[i]); w.P[K] = kn; E = V3(s * (.925, 1.028, 1.028, .925)[i], .012, (-1.080, -.500, .110, .690)[i]); beinchen(w, L, K, tuple(E), None, (0, 1, 0)); u = kn * .60 + E * .40 + V3(s * .035, .020, 0); v = kn * .54 + E * .46 + V3(s * .035, .012, 0); m1 = a * .45 + kn * .55 + V3(0, .040, 0)
            g.ei(L, a + V3(s * .01, 0, 0), (.070, .062, .066), D, k=.02); b_.kette(L, [(*(a + V3(s * .02, 0, 0)), .050), (*m1, .053), (*kn, .036)], [B, A], k=.014); b_.ei(K, kn, (.050, .048, .050), D, k=.014); b_.kette(K, [(*kn, .040), (*(kn * .72 + u * .28), .050), (*u, .036)], A, k=.014); b_.kette(K, [(*v, .042), (*(v * .60 + E * .40), .028), (*(v * .15 + E * .85), .012)], P_, k=.010)
            ax = norm(u - v); w.teil(reif(u * .5 + v * .5, ax, .036, .034, .013, GOLD, 10), K); w.teil(reif(a * .80 + kn * .20 + V3(0, .012, 0), norm(kn - a), .050, .022, .010, GOLD, 12, wulst=False), L); zacke(w, K, v * .30 + E * .70, E, .024, n=5, sch=.30, fuss=1.0, glow=.5, klein=False)
            for t, h in ((.32, .070), (.62, .085), (.88, .070)): p = a * (1 - t) + kn * t + V3(0, .16 * t * (1 - t) + .030, 0); zacke(w, L, p, p + V3(s * .025, h, -.018), .015, n=4)
            for t in (.18, .50): p = kn * (1 - t) + u * t + V3(s * .035, .022, 0); zacke(w, K, p, p + V3(s * .055, .040, 0), .012, n=4)
        # Scherenarm
        Ar, El, Pi, Fi = f'Arm{s}', f'Elle{s}', f'Pincer{s}', f'Finger{s}'; a, e, h = w.P[Ar], w.P[El], w.P[Pi]; q = lambda x, y, z: V3(s * x, y, z)
        g.ei(Ar, a, (.085, .080, .085), D, k=.02); b_.kette(Ar, [(*a, .068), (*(a * .5 + e * .5 + V3(0, .035, 0)), .074), (*e, .054)], [B, A], k=.014); b_.ei(El, e, (.070, .068, .070), D, k=.014); b_.kette(El, [(*e, .056), (*(e * .55 + h * .45 + V3(0, .02, 0)), .078), (*h, .056)], A, k=.014)
        w.teil(reif(e * .18 + h * .82, norm(h - e), .070, .040, .016, GOLD, 16), El); w.teil(reif(a * .72 + e * .28 + V3(0, .02, 0), norm(e - a), .072, .030, .014, GOLD, 16), Ar)
        g.ei(Pi, q(.745, .468, 1.075), (.150, .108, .190), A, (0, s * 8, 0), .02); g.ei(Pi, q(.755, .520, 1.075), (.105, .070, .150), P_, (0, s * 8, 0), .02); g.ei(Pi, q(.735, .420, 1.07), (.120, .070, .165), D, (0, s * 8, 0), .03)
        b_.kette(Pi, [(*q(.680, .465, 1.170), .078), (*q(.598, .465, 1.320), .056), (*q(.625, .462, 1.455), .036), (*q(.690, .458, 1.530), .018)], [A, P_, P_], sy=.9, k=.02); b_.kette(Fi, [(*q(.812, .470, 1.165), .062), (*q(.900, .468, 1.300), .050), (*q(.875, .465, 1.440), .032), (*q(.800, .460, 1.520), .015)], [A, P_, P_], sy=.9, k=.02); b_.ei(Fi, q(.812, .472, 1.165), (.070, .074, .070), D, k=.012)
        zacke(w, Pi, q(.640, .462, 1.475), q(.735, .456, 1.590), .032, n=5, sch=.25, fuss=1.0, glow=.55); zacke(w, Fi, q(.862, .465, 1.462), q(.775, .456, 1.580), .027, n=5, sch=.25, fuss=1.0, glow=.55); fassung(w, Pi, q(.748, .592, 1.075), (s * .10, 1, .02), (0, 0, 1), .034, .060, .024)
        for t in range(4): u_ = q(*[(.690, .462, 1.250), (.655, .462, 1.320), (.655, .462, 1.390), (.675, .460, 1.450)][t]); zacke(w, Pi, u_ - q(.020, 0, 0), u_ + q(.036, 0, .006), .014, n=4, c=('#9fc6e2', '#e6f4fc', '#ffffff'), glow=0); u_ = q(*[(.850, .468, 1.255), (.858, .468, 1.320), (.846, .466, 1.385), (.826, .464, 1.445)][t]); zacke(w, Fi, u_ + q(.018, 0, 0), u_ - q(.030, 0, -.006), .013, n=4, c=('#9fc6e2', '#e6f4fc', '#ffffff'), glow=0)
        for x, y, z, dx, dy, dz, l, r in ((.850, .510, 1.000, .75, .55, -.45, .15, .028), (.870, .490, 1.075, .90, .35, -.15, .12, .024), (.800, .555, .985, .40, .85, -.55, .13, .025), (.690, .565, 1.010, -.20, .90, -.35, .10, .020)): p = q(x, y, z); d = norm(q(dx, dy, dz)); zacke(w, Pi, p - d * .03, p + d * l, r, n=5)
        p = e + V3(0, .045, 0); zacke(w, El, p, p + norm(q(.35, .9, -.3)) * .15, .026, n=5); zacke(w, El, p + q(.03, -.02, .02), p + q(.115, .055, .0), .018, n=5)
        # Augen, Kiefer
        w.auge('Hip', (s * .105, .528, .478), .040, (s * .40, .40, .82), '#ffd23a', '#5a1808', '#fff6b8', gross=1.8, pup=.34, schlitz=.42, form=(1.30, .78), neig=20, platt=.7, glut='#ffc830')
        for x, y, z, r in ((.185, .505, .440, .018), (.218, .480, .395, .015), (.045, .562, .455, .016)): perlauge(w, 'Hip', (s * x, y, z), r, (s * .5, .5, .7))
        w.teil(dorn((s * .062, .340, .700), (s * .022, .262, .775), .026, '#8fb4d2', '#ffffff', (-s * .10, .10, .12), 8, 5, 'weiss', .7), f'Kiefer{s}'); w.teil(dorn((s * .092, .345, .690), (s * .080, .285, .745), .016, '#8fb4d2', '#ffffff', (0, .10, .10), 6, 4, 'weiss', .7), f'Kiefer{s}')
        for i, (z, b, h) in enumerate(seg[:5]):   # Randzacken und Kristallreihen auf den Platten
            p = V3(s * b * .93, .440, z); d = norm(V3(s * .85, .42, -.42)); zacke(w, 'Hip', p - d * .03, p + d * (.105 + .02 * (i % 2)), .024, n=5); p = V3(s * b * .55, .420 + h * .80, z - .02); d = norm(V3(s * .40, .85, -.55)); zacke(w, 'Hip', p - d * .035, p + d * (.15 - .012 * i), .027, n=5, glow=.45)
        for x, y, z, l in ((.235, .520, .170, .15), (.262, .500, .260, .12), (.205, .545, .100, .17)): d = norm(V3(s * .55, .75, -.40)); p = V3(s * x, y, z); zacke(w, 'Hip', p - d * .04, p + d * l, .030, n=5, glow=.45)
    fassung(w, 'Hip', (0, .578, .285), (0, 1, .16), (0, -.16, 1), .060, .105, .036); fassung(w, 'Hip', (0, .540, .478), (0, .72, .69), (0, .69, -.72), .026, .045, .018)
    for i, (z, b, h) in enumerate(seg): l = (.17, .21, .23, .21, .17, .13)[i]; zacke(w, 'Hip', (0, .400 + h, z), (0, .420 + h + l * .85, z - l * .62), .034, glow=.5)
    # Schweif: Tonnenglieder mit Goldreifen und Rückenzacken, Stachelblase mit glühendem Eisstachel
    T = [w.P[f'Tail{i}'] for i in range(6)] + [V3(0, 1.440, .245)]; r = (.112, .106, .100, .094, .090, .088)
    for i in range(6):
        p, q_ = T[i], T[i + 1]; ax = norm(q_ - p); nn = norm(np.cross([1, 0, 0], ax)); nn = nn if nn @ (p - V3(0, 1.0, -.35)) > 0 else -nn; kn = f'Tail{i}'; R = r[i]
        if i < 5: b_.kette(kn, [(*(p + ax * R * .35), R * .74), (*(p * .5 + q_ * .5 + nn * .012), R), (*(q_ - ax * R * .30), R * .70)], [A if i % 2 else '#3a80c2'] * 2, k=.012); b_.kette(kn, [(*(p * .72 + q_ * .28 + nn * R * .62), R * .42), (*(p * .28 + q_ * .72 + nn * R * .62), R * .40)], P_, k=.016); b_.ei(kn, p, (R * .68,) * 3, D, None, .010)
        else: b_.ei(kn, p, (R * .68,) * 3, D, None, .010); b_.ei(kn, V3(0, 1.545, .130), (.112, .105, .150), P_, (28, 0, 0), .02); b_.ei(kn, V3(0, 1.500, .150), (.085, .070, .115), B, (28, 0, 0), .02)
        w.teil(reif(p + ax * R * .18, ax, R * .74, .040, .015, GOLD, 18), kn)
        if i < 5:
            m = p * .5 + q_ * .5; [zacke(w, kn, m + nn * R * .75 + ax * o, m + nn * (R * .85 + l) + ax * (o - .05), .024, n=5, glow=.45) for o, l in ((-.06, .10), (.05, .13))]; [zacke(w, kn, m + nn * R * .35 + V3(s * R * .75, 0, 0), m + nn * (R * .5 + .06) + V3(s * (R + .075), 0, 0), .019, n=4) for s in (1, -1)]
    for s in (1, -1): zacke(w, 'Tail5', (s * .070, 1.590, .090), (s * .165, 1.690, .020), .026, n=5, glow=.5); zacke(w, 'Tail5', (s * .085, 1.545, .160), (s * .175, 1.575, .130), .020, n=5, glow=.5)
    zacke(w, 'Tail5', (0, 1.625, .070), (0, 1.790, -.010), .032, n=6, glow=.5); S0 = [V3(0, 1.500, .215), V3(0, 1.425, .315), V3(0, 1.310, .345), V3(0, 1.180, .300)]; w.teil(dorn(S0[0], S0[3], .060, '#46b8e6', '#f4ffff', (0, .10, .17), 9, 8, 'weiss', .62), 'Tail5', glut='#30b8e0'); w.teil(reif((0, 1.462, .262), (0, -.62, .78), .055, .034, .014, GOLD, 16), 'Tail5')
    def malen(P, C, N, g):
        x, y, z = P.T; q = np.abs(x); n = S3.nz(P, 7, 9, 3); C = misch(C, D, .6 * maske(-N[:, 1] + .25 * n, .10, .7) * maske(y, 1.0, .8)); m = maske(N[:, 1] + .30 * n + .40 * S3.nz(P, 22, 4, 2) + .2 * S3.nz(P, 60, 8, 2), .55, 1.25) * maske(y, .40, .46) * maske(y, 1.0, .8); C = misch(C, '#eef9ff', .62 * m)
        for zz, b, h in seg: C = misch(C, '#bfe8fa', .75 * maske(np.abs(z - (zz - .066 + .030 * (y - .42) / .15)), .013, .004) * maske(y, .43, .47) * maske(y, .75, .7) * maske(q, b, b - .02)); C = misch(C, '#081227', .8 * maske(np.abs(z - (zz - .088 + .030 * (y - .42) / .15)), .012, .003) * maske(y, .40, .44) * maske(y, .75, .7))
        C = misch(C, '#0a1730', maske(np.linalg.norm((np.c_[q, y, z] - [.108, .530, .488]) * [.85, 1.35, .8], axis=1), .080, .055) * maske(y, .47, .49)); d = zeichen(P); return misch(C, '#d8fbff', maske(d, .0125, .006))
    def zeichen(P): q = np.abs(P[:, 0]); d = np.minimum(flocke_ab(q - .165, P[:, 2] - .215, .080), 9); return np.where((P[:, 1] > .47) & (P[:, 1] < .62), d, 9)
    def glueht(P, C, N, g): d = zeichen(P); return lin(GLUT) * np.clip(maske(d, .0125, .006) + .28 * maske(d, .045, 0), 0, 1)[:, None]
    g.malen.append(malen); g.glut = glueht
    def glieder(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 8, 9, 3); C = misch(C, '#eef9ff', .40 * maske(N[:, 1] + .30 * n + .40 * S3.nz(P, 24, 4, 2) + .2 * S3.nz(P, 60, 8, 2), .55, 1.25)); return C * (1 + .16 * S3.nz(P, 26, 5, 2))[:, None]
    b_.malen.append(glieder); w.fokus((0, .50, .46), .26, 1.45); skorpion_bewegung(w); return mimik.mimik(w, kiefer=0, lider=mimik.lider(w, '#2c58a8', auf=38, welche=lambda p, r: r > .03))
