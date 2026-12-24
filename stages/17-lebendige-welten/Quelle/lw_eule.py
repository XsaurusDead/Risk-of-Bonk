"""Eule für mehrere Welten (Waldkauz, Schneeeule, Schlosseule). Farben: Grund, hell, dunkel, Brust, Schleier."""
from tierbau import *


def eule_bauen(name, de, F, iris='#ffc020', ohren=False, gr=.60, extra=None):
    A, H, D, B, S_ = F; Y = '#e8b040'
    G = dict(br=(.240, -.010), ha=(.360, .010), ko=(.405, .020), ki=(.400, .100), schw=(.165, -.105), auge=(.047, .452, .100), fl=((.118, .345, .005), (.150, .215, -.030)), b=((.055, .125, .010), (.056, .075, .030), (.056, .020, .015)))
    w = zweibein(name, de, gr, G, (7500, 2300)); g = w.g('leib', 'federn', amp=.75)
    g.ei('Body', (0, .245, -.012), (.132, .160, .122), A, (6, 0, 0)); g.ei('Body', (0, .225, .050), (.105, .125, .085), B, None, .03); g.kette(['Body', 'Neck', 'Head'], [(0, .330, .005, .105), (0, .380, .012, .100)], A, k=.03)
    g.ei('Head', (0, .440, .015), (.122, .102, .102), A, None, .03)
    for s in SEITEN: g.ei('Head', (s * .050, .448, .070), (.062, .062, .042), S_, (0, s * 14, 0), .014); g.ei('Head', (s * .050, .448, .112), (.036, .036, .018), S_, (0, s * 14, 0), .014, op=1); g.ei(f'Wing{s}', (s * .122, .255, -.022), (.026, .105, .080), A, (12, s * -8, s * 5), .014); g.ei(f'B{s}', (s * .056, .108, .018), (.040, .050, .042), B, None, .02); g.kette([f'K{s}', f'F{s}'], [(s * .056, .075, .028, .022), (s * .056, .030, .018, .018)], B, k=.012)
    g.kette('Tail', [(0, .190, -.090, .052), (0, .105, -.140, .032)], A, sx=1.2, k=.02)
    for s in SEITEN:
        f = w.P[f'F{s}']
        for a, l in ((-.45, .046), (.10, .052), (.60, .044), (np.pi, .030)): d = V3(np.sin(a), 0, np.cos(a)); q = V3(f[0], .010, f[2]); g.kette(f'F{s}', [(*(q + V3(0, .008, 0)), .0135), (*(q + d * l), .0095)], Y, k=.005); w.teil(dorn(q + d * l, q + d * (l + .022) + V3(0, -.007, 0), .0065, '#4a3a44', '#181018', (0, .3, 0), 6, 2, 'weiss'), f'F{s}')
    def malen(P, C, N, g):
        x, y, z = P.T; n = S3.nz(P, 17, 5, 3); q = S3.zellen(P * [1, .75, 1], 30, 4); vorn = maske(z + .010 * n, .015, .060) * maske(y, .375, .345); C = misch(C, B, .85 * vorn); C = misch(C, D, .72 * maske(q[:, 0], .38, .24) * (1 - vorn) * maske(y, .53, .51)); C = misch(C, D, .50 * maske(np.abs(sin(y * 210 + 2.2 * n)), .45, .15) * vorn * maske(np.abs(x), .015, .05))
        for s in SEITEN: d = np.linalg.norm((P - [s * .050, .448, .095]) * [1, 1, .55], axis=1); C = misch(C, S_, .95 * maske(d, .070, .058)); C = misch(C, D, .55 * maske(np.abs(d - .067), .009, .003) * maske(z, .02, .05)); C = misch(C, D, .30 * maske(np.abs(sin(d * 330)), .4, .1) * maske(d, .062, .05) * maske(d, .03, .036))
        return misch(C, H, .5 * maske(np.abs(x), .016, .006) * maske(z, .07, .09) * maske(y, .44, .47))
    g.malen.append(malen); augen(w, g, (.0500, .451, .0960), .0285, (.16, .02, 1), iris, S_, .96, -6, pup=.62, gross=1.12, platt=.8)
    w.teil(dorn((0, .438, .112), (0, .400, .134), .0150, Y, '#5a4030', (0, .45, .25), 9, 5, 'weiss', .8), 'Head'); w.teil(dorn((0, .418, .108), (0, .402, .122), .0085, '#c89030', Y, (0, 0, 0), 7, 3, 'weiss', .8), 'Kiefer')
    hx = lambda a, b, t: '#' + ''.join(f'{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02x}' for i in (1, 3, 5)); M1, M2 = hx(B, A, .10), hx(B, A, .30); ob = [(A, H), (hx(A, D, .45), A), (A, H)]
    for s in SEITEN:
        if ohren:
            for i in range(4): w.teil(blatt3((s * (.060 + .010 * i), .520 - .005 * i, .025 - .008 * i), (s * (.35 + .1 * i), 1, .05), (0, .1, 1), .085 - .010 * i, .024, D, A, 'oval', 4, .10, .2, .05, 'weiss', .05), 'Head')
        for j, (y0, z0, n, l, c) in enumerate(((.335, .040, 5, .070, (A, H)), (.305, .022, 6, .080, (D, A)), (.270, .000, 6, .092, (A, H)), (.235, -.020, 6, .108, (D, H)), (.195, -.035, 5, .120, (D, A)))): t = np.linspace(-1, 1, n); gefieder(w, g, np.stack([0 * t + s * .160, y0 + 0 * t, z0 - .062 * t], 1), (s * .02, -1, -.28), l, .040, [c], f'Wing{s}' if j < 3 else f'Spitze{s}', .10 + .02 * j, tief=.03, zeich=(D, .62, H), leicht='beide')
        # Strahlen im Schleier
        for w_ in np.linspace(0, TAU, 15)[:-1]: q = V3(s * .050 + np.cos(w_) * .036, .448 + np.sin(w_) * .036, .098); w.teil(blatt3(q, (np.cos(w_), np.sin(w_), -.25), (s * .15, 0, 1), .034, .017, S_, H, 'oval', 3, .08, 0, .04, 'weiss', .03), 'Head')
    for j, (y, R_, m_) in enumerate(((.330, .10, 9), (.295, .11, 10), (.260, .12, 11), (.222, .12, 11), (.185, .115, 10), (.150, .10, 9))): b = np.linspace(-1, 1, m_) * 1.05 + (j % 2) * .10; gefieder(w, g, np.stack([np.sin(b) * R_, 0 * b + y, np.cos(b) * R_ + .02], 1), np.stack([np.sin(b) * .25, 0 * b - 1, np.cos(b) * .25], 1), .056, .040, [(M1, H), (M2, H)] if j % 2 else [(M2, H), (M1, H)], 'Body', .13, tief=.04, zeich=(D, (.34, .50, .62)[j // 2], H), leicht=True)
    for j, z in enumerate((-.055, -.095, -.120)): x = np.linspace(-1, 1, 6); gefieder(w, g, np.stack([x * .080, .345 - .055 * j + 0 * x, 0 * x + z - .02], 1), (0, -1, -.35), .080, .046, ob, 'Body', .10, tief=.04, zeich=(D, .60, H), leicht=True)
    for i, x in enumerate(np.linspace(-1, 1, 7)): w.teil(blatt3((x * .030, .150, -.112), (x * .32, -1, -.62), (x * .3, .3, -1), .125, .036, D if i % 2 else A, H, 'oval', 5, .10, .1, .04, 'weiss'), 'Tail')
    for i in range(7): x = (i - 3) / 3; w.teil(blatt3((x * .055, .531 - .014 * x * x, .050 - .02 * abs(x)), (x * .25, .02, -1), (0, 1, .2), .060, .034, ob[i % 2][0], ob[i % 2][1], 'oval', 4, .08, .2, .04, 'weiss'), 'Head')
    w.fokus((0, .445, .10), .10, 1.7); zwei_leben(w, 5.0, .020, 16, (18, 26), dict(T=.80, schritt=.045, hub=.035, stand=.62, fuss=24, wipp=.05, nick=3), dict(T=.42, schritt=.085, hub=.060, stand=.46, wipp=.14, nick=5, fl=62, vor=8), watschel=5, fluegel=4, dreh=78, ruck=False, schwanz=3)
    # Flügel strecken und aufplustern
    O = {}; gr_ = {'Wing1': (0, 0, 78), 'Wing-1': (0, 0, -78), 'Spitze1': (0, 0, 34), 'Spitze-1': (0, 0, -34), 'Head': (-10, 0, 0), 'Body': (6, 0, 0), 'Tail': (-14, 0, 0)}; nu_ = {k: (0, 0, 0) for k in gr_}
    posen(w, 'Strecken', 3.2, [(0, nu_), (.5, gr_), (.85, {**gr_, 'Wing1': (0, 0, 44), 'Wing-1': (0, 0, -44)}), (1.15, gr_), (1.5, {**gr_, 'Wing1': (0, 0, 44), 'Wing-1': (0, 0, -44)}), (1.8, gr_), (2.4, {**nu_, 'Head': (0, 0, 24)}), (3.2, nu_)]); return w
