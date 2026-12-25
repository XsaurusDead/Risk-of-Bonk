#!/usr/bin/env python3
"""Analyse-Werkzeug für den Instagram-Account.

  python3 analyse.py zeiten  [von] [tage]    beste Uhrzeiten für Europa (deutsche Zeit)
  python3 analyse.py bewerten                alle Posts prüfen, schreibt BEWERTUNG.md und bewertung.json
  python3 analyse.py zahlen  export.json     Metricool-Zahlen übernehmen (Antwort von getAnalyticsDataByMetrics)
  python3 analyse.py lernen                  veröffentlichte Posts vergleichen, Schlüsse daraus

Die Punkte sind eine Checkliste mit Gewichten, keine Vorhersage der Aufrufe.
Sobald eigene Zahlen da sind, fließen sie in die Uhrzeiten ein (Gewicht n/(n+20)).
"""
import datetime as dt
import json
import math
import re
import statistics as st
import subprocess
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
KIT = HIER.parent
TAGE = ['', 'Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So']


def lade(name):
    return json.loads((HIER / 'daten' / name).read_text())


def sichere(name, d):
    (HIER / 'daten' / name).write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n')


# ---------- Uhrzeiten ----------

def studien_kurve(Z, tag, stunde):
    """0..1: wie viel Studiengewicht spricht an diesem Wochentag für diese Ortsstunde."""
    if not 0 <= stunde < 24:
        return 0.0
    summe = gesamt = 0.0
    for s in Z['studien']:
        fenster = [f for f in s['fenster'] if tag in f['tage']]
        if not fenster:
            continue
        gesamt += s['gewicht']
        wert = 0.0
        for f in fenster:
            if f['von'] <= stunde < f['bis']:
                wert = max(wert, 1.0 if f.get('spitze', stunde) == stunde else 0.85)
            elif stunde in (f['von'] - 1, f['bis']):
                wert = max(wert, 0.4)
        summe += s['gewicht'] * wert
    return summe / gesamt if gesamt else 0.0


def eigene_kurve(messungen):
    """Mittlere Leistung je Stunde aus eigenen Posts, plus Anzahl der Posts."""
    letzte = juengste(messungen)
    werte = {}
    for m in letzte:
        if m.get('leistung') is not None:
            werte.setdefault(int(m['wann'][11:13]), []).append(m['leistung'])
    n = sum(len(v) for v in werte.values())
    if not n:
        return {}, 0
    mittel = {h: st.mean(v) for h, v in werte.items()}
    spitze = max(mittel.values()) or 1
    return {h: v / spitze for h, v in mittel.items()}, n


def stundenwerte(Z, datum, messungen=()):
    """24 Werte 0..1 in deutscher Zeit für ein Datum, Publikum über Europa gewichtet."""
    tag = 7 if datum.isoformat() in Z['feiertage'] else datum.isoweekday()
    mc = Z['metricool_allgemein']
    roh = mc['werte'][str(tag)]
    hoch = max(roh)
    momentan = []
    for h in range(24):
        europa = sum(z['gewicht'] * studien_kurve(Z, tag, h + z['versatz']) for z in Z['zonen'])
        momentan.append((1 - mc['gewicht']) * europa + mc['gewicht'] * roh[h] / hoch)
    s = Z.get('sondertage', {}).get(datum.isoformat())
    if s:
        momentan = [m * (s['faktor'] if s['ab'] <= h < s['bis'] else 1) for h, m in enumerate(momentan)]
    # Ein Post sammelt sein Testpublikum in den ersten Stunden: die nächsten zwei zählen mit.
    werte = [0.6 * momentan[h] + 0.3 * momentan[min(h + 1, 23)] + 0.1 * momentan[min(h + 2, 23)] for h in range(24)]
    kurve, n = eigene_kurve(messungen)
    if n:
        g = n / (n + 20)
        werte = [(1 - g) * w + g * kurve[h] if h in kurve else w for h, w in enumerate(werte)]
    f = Z['tage_faktor'][str(tag)]
    return [w * f for w in werte]


def slotwert(Z, wann, messungen=()):
    t = dt.datetime.fromisoformat(wann)
    w = stundenwerte(Z, t.date(), messungen)
    a, b = w[t.hour], w[min(t.hour + 1, 23)]
    return a + (b - a) * t.minute / 60


def empfehlung(Z, datum, messungen=()):
    """Beste Stunde. Bei fast gleichem Wert (ab 95 %) die spätere: Um 18 Uhr werden laut
    Metricool die meisten Reels hochgeladen, und um 19 Uhr deutscher Zeit ist es auch in
    Großbritannien schon Abend."""
    w = stundenwerte(Z, datum, messungen)
    return max(h for h in range(24) if w[h] >= 0.95 * max(w))


def tagesbeste(Z, datum, messungen=()):
    return max(stundenwerte(Z, datum, messungen))


# ---------- Posts prüfen ----------

def pruefe_zeit(Z, p, messungen):
    d = dt.datetime.fromisoformat(p['wann'])
    w, beste = slotwert(Z, p['wann'], messungen), tagesbeste(Z, d.date(), messungen)
    q = min(1, w / beste)
    hinweise = []
    if q < 0.9:
        hinweise.append(f"Uhrzeit nur {q:.0%} vom besten Slot des Tages, besser {empfehlung(Z, d.date(), messungen)}:00")
    return q, hinweise


def pruefe_tags(H, p, alle):
    tags = re.findall(r'#(\w+)', p['tags'])
    info = {t: H['tags'].get(t) for t in tags}
    text = (p['caption'].split('#')[0] + ' ' + p['alt'] + ' ' + p['titel']).lower()
    punkte, hin = 0.0, []

    def teil(gut, wert, grund):
        nonlocal punkte
        if gut:
            punkte += wert
        else:
            hin.append(grund)

    teil(len(tags) == 5 and len(set(tags)) == 5, .15, f'{len(set(tags))} verschiedene Hashtags statt 5')
    teil(all(info.values()), .10, 'unbekannter Hashtag: ' + ', '.join(t for t, i in info.items() if not i))
    bek = [i for i in info.values() if i]
    riesig = sum(i['stufe'] == 'riesig' for i in bek)
    teil(riesig == 1, .20, f'{riesig} riesige allgemeine Tags, ideal ist einer')
    teil('metaquest' in tags or 'metaquest3' in tags, .15, 'Meta-Quest-Tag fehlt')
    teil(sum(i['art'] == 'plattform' for i in bek) >= 2, .10, 'nur ein VR-Tag')
    teil(any(i['stufe'] in ('mittel', 'nische') for i in bek), .10, 'kein kleiner Tag, in dem ein neuer Account sichtbar bleibt')
    themen = [t for t, i in info.items() if i and i['art'] == 'thema']
    passend = [t for t in themen if any(re.search(rf'\b{w}s?\b', text) for w in H['tags'][t]['passt'])]
    teil(bool(passend) and len(passend) == len(themen), .10, 'Thementag fehlt oder passt nicht zum Text: ' + ', '.join(t for t in themen if t not in passend))
    gleich = sum(q is not p and q['tags'] == p['tags'] for q in alle)
    teil(gleich == 0, .10, f'gleiche Hashtags wie {gleich} anderer Post')
    return punkte, hin


CTA = r'\b(comment|tag|send|save|follow|name|tell)\b'


def pruefe_text(p):
    c = p['caption']
    eins = c.split('\n')[0]
    klein = c.lower()
    punkte, hin = 0.0, []
    regeln = [
        (len(eins) <= 125, .15, f'erste Zeile hat {len(eins)} Zeichen, sichtbar sind etwa 125'),
        (bool(re.search(r"[?!:]|\bnot?\b|\b(one|four|five|ten)\b|\d|\.\.\.", eins.lower())), .15, 'erste Zeile ohne Frage, Zahl oder Gegensatz (von Hand prüfen)'),
        (bool(re.search(r'\bvr\b', klein)) and 'meta quest' in klein, .20, 'Suchwörter VR und Meta Quest fehlen im Text'),
        (bool(re.search(r'\b(magic|spells?|wizard)\b', klein)) and bool(re.search(r'\b(game|adventure|co-op)', klein)), .10, 'Suchwörter magic und game fehlen im Text'),
        (bool(re.search(CTA, klein)), .15, 'keine Aufforderung (comment, tag, send, save, follow)'),
        ('?' in c or bool(re.search(r'\b(tag|name|comment)\b', klein)), .10, 'keine Frage, auf die man antworten kann'),
        ('coming' in klein or 'still building' in klein, .05, 'kein Hinweis, dass das Spiel noch kommt'),
        (80 <= len(c) <= 900, .10, f'{len(c)} Zeichen, sinnvoll sind 80 bis 900'),
    ]
    for gut, wert, grund in regeln:
        if gut:
            punkte += wert
        else:
            hin.append(grund)
    if re.search(r'https?://|www\.|\.(io|com|gg)\b', klein):
        return 0.0, ['ENTHÄLT EINEN LINK: vor dem Release nicht erlaubt']
    return punkte, hin


def ff(*a):
    return subprocess.run(a, capture_output=True, text=True)


def video(pfad):
    """Technische Werte eines Reels: Format, Lautheit, Spitze, Ende, Bewegung am Anfang."""
    j = json.loads(ff('ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(pfad)).stdout)
    v = next(s for s in j['streams'] if s['codec_type'] == 'video')
    a = next((s for s in j['streams'] if s['codec_type'] == 'audio'), None)
    d = dict(b=v['width'], h=v['height'], codec=v['codec_name'], fps=round(eval_bruch(v['r_frame_rate']), 2),
             dauer=round(float(j['format']['duration']), 1), mb=round(int(j['format']['size']) / 1e6, 1), ton=bool(a))
    if a:
        e = ff('ffmpeg', '-hide_banner', '-nostats', '-i', str(pfad), '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr
        e = e[e.rindex('Summary:'):]
        d['lufs'] = float(re.search(r'I:\s+(-?[\d.]+)', e)[1])
        d['spitze'] = float(re.search(r'Peak:\s+(-?[\d.]+)', e)[1])
        e = ff('ffmpeg', '-hide_banner', '-nostats', '-sseof', '-0.15', '-i', str(pfad), '-vn', '-af', 'volumedetect', '-f', 'null', '-').stderr
        m = re.search(r'mean_volume:\s+(-?[\d.]+)', e)
        d['ende_db'] = float(m[1]) if m else None
    e = ff('ffmpeg', '-hide_banner', '-nostats', '-t', '1.5', '-i', str(pfad), '-an', '-vf',
           'scale=270:-2,signalstats,metadata=print:key=lavfi.signalstats.YDIF:file=-', '-f', 'null', '-').stdout
    y = [float(x) for x in re.findall(r'YDIF=([\d.]+)', e)][1:]
    d['bewegung'] = round(st.mean(y), 2) if y else 0
    return d


def eval_bruch(s):
    z, _, n = s.partition('/')
    return int(z) / int(n or 1)


def pruefe_medien(p):
    punkte, hin, werte = 0.0, [], {}
    ordner = KIT / 'posts'
    fehlt = [f for f in p['dateien'] if not (ordner / f).exists()]
    if fehlt:
        return 0.0, ['Datei fehlt: ' + ', '.join(fehlt)], werte
    if p['art'] == 'Reel':
        w = werte = video(ordner / p['dateien'][0])
        cover = ordner / p.get('cover', '-')
        regeln = [
            ((w['b'], w['h']) == (1080, 1920), .15, f"{w['b']}x{w['h']} statt 1080x1920"),
            (w['codec'] == 'h264' and w['fps'] in (30.0, 60.0), .05, f"{w['codec']} mit {w['fps']} Bildern"),
            (7 <= w['dauer'] <= 30, .15, f"{w['dauer']} s lang, für Fremde sind 7 bis 30 s besser"),
            (w['ton'] and abs(w['lufs'] + 14) <= 1.5, .15, f"Lautheit {w.get('lufs')} LUFS statt etwa -14"),
            (w['ton'] and w['spitze'] <= -0.5, .10, f"Tonspitze {w.get('spitze')} dB, Gefahr von Verzerrung"),
            (w['ton'] and (w['ende_db'] is None or w['ende_db'] < -35), .15, f"Ton endet abrupt ({w.get('ende_db')} dB in den letzten 0,15 s)"),
            (w['bewegung'] >= 0.8, .15, f"wenig Bewegung in den ersten 1,5 s ({w['bewegung']})"),
            (cover.is_file(), .10, 'Titelbild fehlt'),
        ]
    else:
        from PIL import Image
        g = {Image.open(ordner / f).size for f in p['dateien']}
        n = len(p['dateien'])
        werte = dict(bilder=n)
        regeln = [
            (g == {(1080, 1350)}, .50, f'Bildgröße {g} statt 1080x1350'),
            (n >= 3 or p['art'] == 'Bild', .20, f'Karussell mit nur {n} Bildern'),
            (20 <= len(p['alt']) <= 1000, .30, 'Alternativtext fehlt'),
        ]
    for gut, wert, grund in regeln:
        if gut:
            punkte += wert
        else:
            hin.append(grund)
    return punkte, hin, werte


GEWICHT = dict(zeit=30, hashtags=20, text=25, medien=25)


def bewerte(posts=None, medien=True):
    Z, H, messungen = lade('zeiten.json'), lade('hashtags.json'), lade('zahlen.json')['messungen']
    P = posts or [p for p in json.loads((KIT / 'posts.json').read_text())['posts'] if p.get('status') != 'zurückgezogen']
    aus = []
    for p in P:
        z, hz = pruefe_zeit(Z, p, messungen)
        t, ht = pruefe_tags(H, p, P)
        c, hc = pruefe_text(p)
        m, hm, werte = pruefe_medien(p) if medien else (1.0, [], {})
        teile = dict(zeit=z, hashtags=t, text=c, medien=m)
        aus.append(dict(nr=p['nr'], titel=p['titel'], art=p['art'], wann=p['wann'], tags=p['tags'],
                        punkte=round(sum(GEWICHT[k] * v for k, v in teile.items())),
                        teile={k: round(v * 100) for k, v in teile.items()},
                        hinweise=hz + ht + hc + hm, technik=werte))
    return aus


def plan_pruefen(P):
    """Fehler, die den ganzen Plan betreffen: doppelte oder zu dichte Termine."""
    zeiten = sorted((dt.datetime.fromisoformat(p['wann']), p['nr']) for p in P)
    fehler = []
    for (a, x), (b, y) in zip(zeiten, zeiten[1:]):
        if (b - a) < dt.timedelta(hours=5):
            fehler.append(f'Post {x} und {y} liegen nur {(b - a)} auseinander')
    return fehler


def bericht(B, P):
    Z = lade('zeiten.json')
    o = ['# Bewertung der geplanten Posts', '',
         'Erstellt mit `python3 werkzeug/analyse.py bewerten`. Die Punkte sind eine gewichtete Checkliste (Uhrzeit 30, Text 25, Medien 25, Hashtags 20), keine Vorhersage der Aufrufe.', '',
         '| Termin (deutsche Zeit) | Post | Punkte | Zeit | Text | Medien | Hashtags |', '|---|---|--:|--:|--:|--:|--:|']
    for b in sorted(B, key=lambda b: b['wann']):
        d = dt.datetime.fromisoformat(b['wann'])
        t = b['teile']
        o.append(f"| {TAGE[d.isoweekday()]} {d:%d.%m. %H:%M} | {b['titel']} ({b['art']}) | **{b['punkte']}** | {t['zeit']} | {t['text']} | {t['medien']} | {t['hashtags']} |")
    hin = [(b['titel'], h) for b in B for h in b['hinweise']]
    o += ['', '## Hinweise', ''] + ([f'- {t}: {h}' for t, h in hin] or ['Keine.'])
    o += [f'- Plan: {f}' for f in plan_pruefen(P)]
    o += ['', '## Grundlage der Uhrzeiten', '',
          f"Publikum: " + ', '.join(f"{z['name']} {z['gewicht']:.0%}" for z in Z['zonen']) + '. ' + Z['zonen_hinweis'], '',
          Z['metricool_allgemein']['hinweis'], '', Z['studien_hinweis'], '']
    o += [f"- [{s['name']}]({s['url']}), Gewicht {s['gewicht']}" for s in Z['studien']]
    o += ['', '## Regel für Hashtags', '', lade('hashtags.json')['regel'] + f" [Quelle]({lade('hashtags.json')['quelle_regel']})", '']
    (KIT / 'BEWERTUNG.md').write_text('\n'.join(o))
    (HIER / 'daten' / 'bewertung.json').write_text(json.dumps(B, ensure_ascii=False, indent=1) + '\n')


# ---------- Echte Zahlen ----------

FELDER = {
    'IGRE02': 'zeit', 'IGRE03': 'text', 'IGRE06': 'url', 'IGRE07': 'kommentare', 'IGRE10': 'likes', 'IGRE11': 'reichweite',
    'IGRE12': 'gespeichert', 'IGRE21': 'geteilt', 'IGRE23': 'aufrufe', 'IGRE24': 'sehdauer', 'IGRE26': 'dauer', 'IGRE30': 'uebersprungen',
    'IGPO02': 'zeit', 'IGPO03': 'text', 'IGPO06': 'url', 'IGPO08': 'kommentare', 'IGPO13': 'likes', 'IGPO14': 'reichweite',
    'IGPO15': 'gespeichert', 'IGPO27': 'geteilt', 'IGPO28': 'aufrufe', 'IGPO29': 'neue_follower'}


def zahl(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def norm(s):
    return re.sub(r'\W+', '', s or '').lower()[:40]


def uebernehmen(export, posts, abruf):
    """Metricool-Antwort in Messungen umwandeln. Zuordnung über den Anfang der Caption."""
    kopf = export['headers'][0]['columns']
    aus, fremd = [], 0
    for r in export['rows']:
        m = {FELDER[k]: v for k, v in zip(kopf, r) if k in FELDER}
        p = next((p for p in posts if norm(p['caption']) == norm(m.get('text'))), None)
        if not p:
            fremd += 1
            continue
        e = dict(nr=p['nr'], art=p['art'], wann=p['wann'], tags=p['tags'], abruf=abruf)
        e.update({k: zahl(m.get(k)) for k in set(FELDER.values()) - {'zeit', 'text', 'url'} if k in m})
        aus.append(e)
    return aus, fremd


def juengste(messungen):
    j = {}
    for m in messungen:
        if m['nr'] not in j or m['abruf'] >= j[m['nr']]['abruf']:
            j[m['nr']] = m
    return list(j.values())


def leistung(m):
    """Eine Zahl je Post: Aufrufe (gedämpft) mal Qualität. Teilen zählt am meisten, dann Speichern."""
    if not m.get('aufrufe'):
        return None
    r = m.get('reichweite') or m['aufrufe']
    q = (5 * (m.get('geteilt') or 0) + 3 * (m.get('gespeichert') or 0) + 2 * (m.get('kommentare') or 0) + (m.get('likes') or 0)) / r
    return math.log10(1 + m['aufrufe']) * (1 + min(q, 1))


def lerne(messungen):
    """Vergleicht die letzten Messungen. Schlüsse erst ab einer vernünftigen Menge."""
    J = [m for m in juengste(messungen) if m.get('leistung') is not None]
    if not J:
        return ['Noch keine eigenen Zahlen. Nach dem ersten Post Metricool abrufen und mit "zahlen" übernehmen.']
    med = st.median(m['leistung'] for m in J)
    o = [f'{len(J)} Posts mit Zahlen, mittlere Leistung {med:.2f}', '']
    for m in sorted(J, key=lambda m: -m['leistung']):
        r = m.get('reichweite') or m['aufrufe']
        z = f"{m['leistung'] / med:4.0%}  Post {m['nr']:>2} {m['art']:<9} {m['wann'][5:16]}  {m['aufrufe']:.0f} Aufrufe, geteilt {100 * (m.get('geteilt') or 0) / r:.1f} %"
        if m.get('sehdauer') and m.get('dauer'):
            z += f", gesehen {m['sehdauer'] / m['dauer']:.0%}"
        if m.get('uebersprungen') is not None:
            z += f", übersprungen {m['uebersprungen']:.0f} %"
        o.append(z)
    o.append('')
    if len(J) < 6:
        o.append(f'Erst {len(J)} Posts: Unterschiede können Zufall sein, noch nichts ändern.')
        return o
    for name, schluessel in (('Format', lambda m: [m['art']]), ('Stunde', lambda m: [m['wann'][11:13] + ' Uhr']), ('Hashtag', lambda m: re.findall(r'#\w+', m['tags']))):
        g = {}
        for m in J:
            for k in schluessel(m):
                g.setdefault(k, []).append(m['leistung'] / med)
        gut = sorted(((st.mean(v), k, len(v)) for k, v in g.items() if len(v) >= 2 and len(v) < len(J)), reverse=True)
        if gut:
            o.append(f'{name}: ' + ', '.join(f'{k} {w:.0%} ({n}x)' for w, k, n in gut))
    for m in J:
        if m['art'] == 'Reel' and m.get('sehdauer') and m.get('dauer') and m['sehdauer'] / m['dauer'] < .35:
            o.append(f"Post {m['nr']}: wird im Schnitt nur {m['sehdauer'] / m['dauer']:.0%} gesehen, Anfang straffen oder kürzer schneiden")
    return o


# ---------- Befehle ----------

def main(a):
    if not a or a[0] not in ('zeiten', 'bewerten', 'zahlen', 'lernen'):
        print(__doc__)
        return 1
    posts = [p for p in json.loads((KIT / 'posts.json').read_text())['posts'] if p.get('status') != 'zurückgezogen']
    speicher = lade('zahlen.json')
    if a[0] == 'zeiten':
        Z = lade('zeiten.json')
        von = dt.date.fromisoformat(a[1]) if len(a) > 1 else dt.date.today()
        print('Datum         ' + ' '.join(f'{h:>3}' for h in range(7, 24)) + '   Empfehlung')
        for i in range(int(a[2]) if len(a) > 2 else 7):
            d = von + dt.timedelta(days=i)
            w = stundenwerte(Z, d, speicher['messungen'])
            f = '*' if d.isoformat() in Z['feiertage'] else ' '
            print(f'{TAGE[d.isoweekday()]} {d:%d.%m.%y}{f} ' + ' '.join(f'{100 * w[h]:3.0f}' for h in range(7, 24)) + f'   {empfehlung(Z, d, speicher["messungen"])}:00')
        print('* Feiertag, wird wie Sonntag gerechnet')
    elif a[0] == 'bewerten':
        B = bewerte(posts)
        bericht(B, posts)
        for b in sorted(B, key=lambda b: b['wann']):
            print(f"{b['punkte']:>3}  {b['wann']}  {b['titel'][:40]:<40} {b['teile']}")
            for h in b['hinweise']:
                print('       -', h)
        for f in plan_pruefen(posts):
            print('PLAN:', f)
        print('Schnitt', round(st.mean(b['punkte'] for b in B), 1))
    elif a[0] == 'zahlen':
        neu, fremd = uebernehmen(json.loads(Path(a[1]).read_text()), posts, dt.datetime.now().isoformat(timespec='minutes'))
        for m in neu:
            m['leistung'] = leistung(m)
        speicher['messungen'] += neu
        sichere('zahlen.json', speicher)
        print(f'{len(neu)} Messungen übernommen, {fremd} ohne passenden Post')
    else:
        print('\n'.join(lerne(speicher['messungen'])))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
