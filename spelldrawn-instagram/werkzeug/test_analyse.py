"""python3 -m unittest test_analyse  (Beispielzahlen hier sind erfunden und landen nie in daten/)"""
import copy
import datetime as dt
import random
import unittest

import analyse as A

Z, H = A.lade('zeiten.json'), A.lade('hashtags.json')
POST = dict(nr=1, titel='Magic', art='Bild', wann='2027-01-05T18:00', alt='A spell in the dark', dateien=[],
            tags='#gaming #vr #metaquest #vrgaming #magic',
            caption='Which spell first?\n\nA co-op VR magic game for Meta Quest, coming soon. Comment your pick, we read every single one.\n\n#gaming #vr #metaquest #vrgaming #magic')


def mit(**k):
    return {**copy.deepcopy(POST), **k}


class Zeiten(unittest.TestCase):
    def test_abend_schlaegt_vormittag_und_nacht(self):
        for i in range(21):
            d = dt.date(2026, 12, 25) + dt.timedelta(i)
            w = A.stundenwerte(Z, d)
            self.assertIn(w.index(max(w)), (17, 18) if d.isoformat() in Z['sondertage'] else (18, 19))
            self.assertLess(w[3], 0.1)

    def test_feiertag_zaehlt_wie_sonntag(self):
        self.assertEqual(A.stundenwerte(Z, dt.date(2027, 1, 1)), A.stundenwerte(Z, dt.date(2027, 1, 3)))

    def test_ergebnis_haengt_nicht_an_meinen_gewichten(self):
        zufall, abend = random.Random(1), 0
        for _ in range(300):
            z = copy.deepcopy(Z)
            for s in z['studien']:
                s['gewicht'] *= zufall.uniform(.4, 1.6)
            z['metricool_allgemein']['gewicht'] = zufall.uniform(.1, .5)
            tag = dt.date(2026, 12, 25) + dt.timedelta(zufall.randrange(20))
            abend += 17 <= A.empfehlung(z, tag) <= 20
        self.assertGreaterEqual(abend / 300, .95)

    def test_heiligabend_17_uhr_fast_gleichauf(self):
        w = A.stundenwerte(Z, dt.date(2026, 12, 24))
        self.assertGreater(w[17] / max(w), .9)  # fast gleichauf mit 18 und 19 Uhr

    def test_eigene_zahlen_verschieben_erst_mit_menge(self):
        def m(n):
            return [dict(nr=i, abruf='x', wann='2027-01-05T21:00' if i % 2 else '2027-01-05T18:00', leistung=4 if i % 2 else 1) for i in range(n)]
        d = dt.date(2027, 1, 5)
        self.assertEqual(A.empfehlung(Z, d, m(2)), 18)
        self.assertEqual(A.empfehlung(Z, d, m(60)), 21)


class Pruefung(unittest.TestCase):
    def test_guter_post(self):
        self.assertAlmostEqual(A.pruefe_tags(H, POST, [POST])[0], 1)
        self.assertAlmostEqual(A.pruefe_text(POST)[0], 1)

    def test_link_gibt_null(self):
        self.assertEqual(A.pruefe_text(mit(caption=POST['caption'] + ' https://example.org'))[0], 0)
        self.assertEqual(A.pruefe_text(mit(caption=POST['caption'] + ' play at foo.io'))[0], 0)

    def test_schlechte_tags(self):
        a = mit(tags='#gaming #gamer #videogames #vr #penguins')
        self.assertLess(A.pruefe_tags(H, a, [a])[0], .5)

    def test_dichte_termine(self):
        self.assertTrue(A.plan_pruefen([mit(nr=1), mit(nr=2, wann='2027-01-05T19:00')]))


class Zahlen(unittest.TestCase):
    EXPORT = {'headers': [{'columns': ['IGRE03', 'IGRE06', 'IGRE10', 'IGRE11', 'IGRE12', 'IGRE21', 'IGRE23', 'IGRE24', 'IGRE26']}],
              'rows': [[POST['caption'], 'u', '30', '900', '9', '18', '1000', '6.5', '20'], ['fremder Text', 'v'] + ['1'] * 7]}

    def test_uebernehmen(self):
        neu, fremd = A.uebernehmen(self.EXPORT, [POST], '2027-01-06T10:00')
        self.assertEqual((len(neu), fremd), (1, 1))
        self.assertEqual((neu[0]['aufrufe'], neu[0]['geteilt']), (1000, 18))
        self.assertGreater(A.leistung(neu[0]), 3)

    def test_ohne_zahlen(self):
        self.assertIn('Noch keine', A.lerne([])[0])
        self.assertIsNone(A.leistung({'aufrufe': None}))

    def test_wenige_posts_kein_schluss(self):
        m = [dict(nr=i, art='Reel', abruf='x', wann='2027-01-05T18:00', tags='#vr', aufrufe=100, leistung=2 + i) for i in range(3)]
        self.assertIn('Zufall', A.lerne(m)[-1])

    def test_vergleich_ab_sechs(self):
        m = [dict(nr=i, art='Reel' if i < 3 else 'Bild', abruf='x', wann='2027-01-05T18:00', tags='#vr', aufrufe=100, leistung=4 if i < 3 else 2, sehdauer=3, dauer=20) for i in range(6)]
        t = '\n'.join(A.lerne(m))
        self.assertIn('Format: Reel', t)
        self.assertIn('Anfang straffen', t)


if __name__ == '__main__':
    unittest.main()
