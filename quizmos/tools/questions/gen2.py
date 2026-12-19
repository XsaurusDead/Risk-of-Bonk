"""Generated, more demanding categories: timeline questions, comparisons from numeric tables, logic puzzles."""
import random

from data_culture import HISTORY
from data_numbers import ANIMAL_SPEEDS, BUILDINGS, COUNTRY_STATS, MOUNTAINS, PEOPLE, PLANET_STATS, RIVER_LENGTHS

rng = random.Random(777)


def Q(q, a, wr, d, f=None):
    item = {"q": q, "a": [a] + list(wr), "d": max(1, min(3, d))}
    if f:
        item["f"] = f
    return item


def yr(y):
    return f"{-y} v. Chr." if y < 0 else str(y)


def strip(c):
    for art in ("die ", "der ", "das ", "den ", "dem "):
        if c.startswith(art):
            return c[len(art):]
    return c


# ------------------------------------------------------------------ Zeitstrahl
def timeline():
    out = []
    events = [(q.replace("Wann ", "").rstrip("?"), y) for q, y, d in HISTORY]
    # "Was geschah zuerst?" from four events with clearly different years
    for _ in range(220):
        pick = rng.sample(events, 4)
        years = [y for _, y in pick]
        if len(set(years)) < 4 or min(abs(a - b) for i, a in enumerate(years) for b in years[i + 1:]) < 3:
            continue
        first = min(pick, key=lambda e: e[1])
        rest = [e for e in pick if e is not first]
        spread = max(years) - min(years)
        out.append(Q(rng.choice(["Was geschah zuerst?", "Welches dieser Ereignisse liegt am weitesten zurück?", "Welches Ereignis fand als Erstes statt?"]), cap(first[0]), [cap(e[0]) for e in rest], 1 if spread > 150 else 2 if spread > 40 else 3))
    for _ in range(120):
        pick = rng.sample(events, 4)
        years = [y for _, y in pick]
        if len(set(years)) < 4 or min(abs(a - b) for i, a in enumerate(years) for b in years[i + 1:]) < 3:
            continue
        last = max(pick, key=lambda e: e[1])
        rest = [e for e in pick if e is not last]
        spread = max(years) - min(years)
        out.append(Q(rng.choice(["Was geschah zuletzt?", "Welches dieser Ereignisse ist das jüngste?", "Welches Ereignis fand als Letztes statt?"]), cap(last[0]), [cap(e[0]) for e in rest], 1 if spread > 150 else 2 if spread > 40 else 3))
    # years between two events
    for _ in range(120):
        a, b = rng.sample(events, 2)
        if a[1] == b[1] or abs(a[1] - b[1]) > 400:
            continue
        first, second = sorted([a, b], key=lambda e: e[1])
        diff = second[1] - first[1]
        wrongs = sorted({diff + o for o in (-10, 10, -5, 5, -20, 20, -1, 1, -3, 3) if diff + o > 0 and diff + o != diff}, key=lambda v: rng.random())[:3]
        out.append(Q(f"Wie viele Jahre liegen zwischen diesen Ereignissen: {first[0]} ({yr(first[1])}) und {second[0]}?", str(diff), [str(w) for w in wrongs], 2 if diff < 50 else 3))
    # people: who was born first / who lived at the same time
    for _ in range(140):
        pick = rng.sample(PEOPLE, 4)
        born = [p[1] for p in pick]
        if min(abs(a - b) for i, a in enumerate(born) for b in born[i + 1:]) < 8:
            continue
        first = min(pick, key=lambda p: p[1])
        rest = [p for p in pick if p is not first]
        spread = max(born) - min(born)
        out.append(Q(rng.choice(["Wer wurde zuerst geboren?", "Wer von diesen Personen lebte am frühesten?", "Wer ist am längsten her geboren?"]), first[0], [p[0] for p in rest], 1 if spread > 300 else 2 if spread > 80 else 3))
    for _ in range(100):
        a = rng.choice(PEOPLE)
        same = [p for p in PEOPLE if p is not a and p[1] < a[2] and p[2] > a[1]]
        far = [p for p in PEOPLE if p is not a and (p[2] < a[1] - 60 or p[1] > a[2] + 60)]
        if not same or len(far) < 3:
            continue
        s = rng.choice(same)
        out.append(Q(f"Wer lebte zur gleichen Zeit wie {a[0]} ({yr(a[1])}–{yr(a[2])})?", s[0], [p[0] for p in rng.sample(far, 3)], 2))
    for p in PEOPLE:
        if p[1] > 1000:
            wrongs = [str(p[1] + o) for o in rng.sample([-100, 100, -50, 50, -30, 30, -200, 200, -10, 10], 3)]
            out.append(Q(f"In welchem Jahr wurde {p[0]} ({p[3]}) geboren?", str(p[1]), wrongs, 3))
    return out


def cap(s):
    return s[0].upper() + s[1:]


# ------------------------------------------------------------------ Vergleiche
def compare():
    out = []

    def more(rows, q_text, key, fmt, d_fn, label=None):
        variants = [q_text, q_text.replace("Welches ", "Welches dieser ").replace("Welcher ", "Welcher dieser ").replace(" Land ", " Länder ").replace(" Fluss ", " Flüsse ").replace(" Berg ", " Berge ").replace(" Tier ", " Tiere ").replace(" Bauwerk ", " Bauwerke ")]
        for _ in range(90):
            q_text = rng.choice(variants)
            pick = rng.sample(rows, 4)
            vals = [key(r) for r in pick]
            if len(set(vals)) < 4:
                continue
            ratio = sorted(vals)[-1] / max(1e-9, sorted(vals)[-2])
            if ratio < 1.08:
                continue
            best = max(pick, key=key)
            rest = [r for r in pick if r is not best]
            out.append(Q(q_text, fmt(best), [fmt(r) for r in rest], d_fn(ratio), f"{fmt(best)}: {label(best)}" if label else None))

    def fewer(rows, q_text, key, fmt, d_fn, label=None):
        variants = [q_text, q_text.replace("Welches ", "Welches dieser ").replace("Welcher ", "Welcher dieser ").replace(" Land ", " Länder ").replace(" Fluss ", " Flüsse ").replace(" Berg ", " Berge ").replace(" Tier ", " Tiere ").replace(" Bauwerk ", " Bauwerke ")]
        for _ in range(60):
            q_text = rng.choice(variants)
            pick = rng.sample(rows, 4)
            vals = [key(r) for r in pick]
            if len(set(vals)) < 4:
                continue
            ratio = sorted(vals)[1] / max(1e-9, sorted(vals)[0])
            if ratio < 1.08:
                continue
            best = min(pick, key=key)
            rest = [r for r in pick if r is not best]
            out.append(Q(q_text, fmt(best), [fmt(r) for r in rest], d_fn(ratio), f"{fmt(best)}: {label(best)}" if label else None))

    dz = lambda r: 1 if r > 3 else 2 if r > 1.5 else 3
    name = lambda r: strip(r[0])
    more(COUNTRY_STATS, "Welches Land hat die meisten Einwohner?", lambda r: r[1], name, dz, lambda r: f"rund {r[1]:g} Millionen Einwohner")
    more(COUNTRY_STATS, "Welches Land ist flächenmäßig am größten?", lambda r: r[2], name, dz, lambda r: f"rund {r[2]:,} km²".replace(",", "."))
    fewer(COUNTRY_STATS, "Welches Land ist flächenmäßig am kleinsten?", lambda r: r[2], name, dz, lambda r: f"rund {r[2]:,} km²".replace(",", "."))
    more(RIVER_LENGTHS, "Welcher Fluss ist am längsten?", lambda r: r[1], lambda r: r[0], dz, lambda r: f"rund {r[1]:,} km".replace(",", "."))
    fewer(RIVER_LENGTHS, "Welcher Fluss ist am kürzesten?", lambda r: r[1], lambda r: r[0], dz, lambda r: f"rund {r[1]:,} km".replace(",", "."))
    more(MOUNTAINS, "Welcher Berg ist am höchsten?", lambda r: r[1], lambda r: r[0], dz, lambda r: f"{r[1]:,} m".replace(",", "."))
    fewer(MOUNTAINS, "Welcher Berg ist am niedrigsten?", lambda r: r[1], lambda r: r[0], dz, lambda r: f"{r[1]:,} m".replace(",", "."))
    more(ANIMAL_SPEEDS, "Welches Tier ist am schnellsten?", lambda r: r[1], lambda r: r[0], dz, lambda r: f"bis zu {r[1]:g} km/h")
    fewer(ANIMAL_SPEEDS, "Welches Tier ist am langsamsten?", lambda r: r[1], lambda r: r[0], dz, lambda r: f"etwa {r[1]:g} km/h")
    more(BUILDINGS, "Welches Bauwerk ist am höchsten?", lambda r: r[1], lambda r: r[0], dz, lambda r: f"{r[1]} m")
    fewer(BUILDINGS, "Welches Bauwerk ist am niedrigsten?", lambda r: r[1], lambda r: r[0], dz, lambda r: f"{r[1]} m")
    # planets
    for i, (p, dia, moons, dist) in enumerate(PLANET_STATS):
        others = [x for j, x in enumerate(PLANET_STATS) if j != i]
        out.append(Q(f"Wie groß ist der Durchmesser von {p} ungefähr?", f"{dia:,} km".replace(",", "."), [f"{o[1]:,} km".replace(",", ".") for o in rng.sample(others, 3)], 3))
        out.append(Q(f"Wie weit ist {p} von der Sonne entfernt (ungefähr)?", f"{dist} Millionen km", [f"{o[3]} Millionen km" for o in rng.sample(others, 3)], 3))
    for _ in range(40):
        pick = rng.sample(PLANET_STATS, 4)
        best = max(pick, key=lambda r: r[1])
        out.append(Q("Welcher dieser Planeten ist der größte?", best[0], [r[0] for r in pick if r is not best], 2))
        best = min(pick, key=lambda r: r[1])
        out.append(Q("Welcher dieser Planeten ist der kleinste?", best[0], [r[0] for r in pick if r is not best], 2))
    # "Welches Land hat mehr Einwohner als X, aber weniger als Y?" (two-step)
    rows = sorted(COUNTRY_STATS, key=lambda r: r[1])
    for _ in range(60):
        i = rng.randrange(2, len(rows) - 3)
        lo, mid, hi = rows[i - 1], rows[i], rows[i + 1]
        if hi[1] / max(0.1, lo[1]) < 1.4:
            continue
        wrongs = [r for r in rows if r[1] < lo[1] * 0.8 or r[1] > hi[1] * 1.25]
        if len(wrongs) < 3:
            continue
        out.append(Q(f"Welches Land hat mehr Einwohner als {strip(lo[0])} ({lo[1]:g} Mio.), aber weniger als {strip(hi[0])} ({hi[1]:g} Mio.)?", strip(mid[0]), [strip(r[0]) for r in rng.sample(wrongs, 3)], 3))
    # density (people per km²): higher or lower
    for _ in range(50):
        pick = rng.sample(COUNTRY_STATS, 4)
        dens = [(r, r[1] * 1000 / r[2]) for r in pick]
        dens.sort(key=lambda x: x[1])
        if dens[-1][1] / max(1e-9, dens[-2][1]) < 1.5:
            continue
        out.append(Q("Welches Land ist am dichtesten besiedelt (Einwohner pro km²)?", strip(dens[-1][0][0]), [strip(r[0][0]) for r in dens[:-1]], 3, f"{strip(dens[-1][0][0])}: rund {dens[-1][1]:.0f} Einwohner pro km²"))
    return out


# ------------------------------------------------------------------ Logik-Labor
def logic():
    out = []
    used = set()

    def add(q, a, wr, d, f=None):
        if q in used or len({str(a), *[str(w) for w in wr]}) < 4:
            return
        used.add(q)
        out.append(Q(q, str(a), [str(w) for w in wr], d, f))

    names = ["Anna", "Ben", "Clara", "David", "Emma", "Finn", "Greta", "Hugo", "Ida", "Jonas", "Lina", "Max", "Mia", "Noah", "Paula", "Tim"]
    # age puzzles
    for _ in range(80):
        a, b = rng.sample(names, 2)
        k = rng.choice([2, 3])
        y = rng.randint(4, 15)
        total = y * (k + 1)
        add(f"{a} ist {'doppelt' if k == 2 else 'dreimal'} so alt wie {b}. Zusammen sind sie {total} Jahre alt. Wie alt ist {a}?", y * k, [y, y * k + 2, y * k - 3 if y * k - 3 != y else y * k + 5], 2)
    for _ in range(60):
        a, b = rng.sample(names, 2)
        diff = rng.randint(2, 9)
        yb = rng.randint(5, 30)
        total = 2 * yb + diff
        add(f"{a} ist {diff} Jahre älter als {b}. Zusammen sind sie {total} Jahre alt. Wie alt ist {b}?", yb, [yb + diff, yb - 1, yb + 2], 2)
    # handshakes
    for n in range(4, 13):
        add(f"{n} Personen geben sich alle gegenseitig einmal die Hand. Wie viele Händedrücke sind das?", n * (n - 1) // 2, [n * (n - 1), n * n // 2 if n * n // 2 != n * (n - 1) // 2 else n * n, n * (n - 1) // 2 + n], 2 if n < 8 else 3)
    # speed / distance / time
    for _ in range(70):
        v = rng.choice([40, 50, 60, 80, 90, 100, 120, 150, 200, 300])
        h = rng.choice([0.5, 1, 1.5, 2, 2.5, 3, 4])
        d = v * h
        hs = f"{h:g}".replace(".", ",")
        add(f"Ein Fahrzeug fährt mit {v} km/h. Wie weit kommt es in {hs} Stunden?", f"{d:g} km", [f"{d + v / 2:g} km", f"{d - v / 2:g} km" if d - v / 2 > 0 else f"{d * 2:g} km", f"{v + h:g} km"], 1 if h in (1, 2) else 2)
    for _ in range(50):
        v = rng.choice([50, 60, 80, 100, 120])
        d = v * rng.choice([2, 3, 4, 5, 6]) // 2
        t = d / v
        ts = f"{t:g}".replace(".", ",")
        add(f"Wie lange braucht man für {d} km bei {v} km/h?", f"{ts} Stunden", [f"{t + 1:g} Stunden".replace(".", ","), f"{t + 0.5:g} Stunden".replace(".", ","), f"{t * 2:g} Stunden".replace(".", ",")], 2)
    # percentage word problems
    for _ in range(80):
        price = rng.choice([20, 40, 50, 60, 80, 100, 120, 150, 200, 250, 300, 400])
        pct = rng.choice([10, 20, 25, 30, 40, 50, 75])
        new = price * (100 - pct) / 100
        add(f"Eine Jacke kostet {price} €. Im Schlussverkauf gibt es {pct} % Rabatt. Was kostet sie jetzt?", f"{new:g} €", [f"{price * pct / 100:g} €", f"{new + 10:g} €", f"{price - pct:g} €" if price - pct != new else f"{new - 5:g} €"], 1 if pct in (10, 50) else 2)
    for _ in range(50):
        price = rng.choice([50, 80, 100, 120, 200, 250, 500])
        pct = rng.choice([5, 10, 20, 25, 50])
        new = price * (100 + pct) / 100
        add(f"Ein Preis von {price} € steigt um {pct} %. Wie hoch ist der neue Preis?", f"{new:g} €", [f"{price + pct:g} €" if price + pct != new else f"{new + 15:g} €", f"{new - 10:g} €", f"{price * (100 - pct) / 100:g} €"], 2)
    # probability with dice and coins
    add("Wie groß ist die Wahrscheinlichkeit, mit einem Würfel eine 6 zu werfen?", "1/6", ["1/3", "1/2", "6/36"], 1)
    add("Wie groß ist die Wahrscheinlichkeit, mit einem Würfel eine gerade Zahl zu werfen?", "1/2", ["1/3", "1/6", "2/3"], 1)
    add("Wie groß ist die Wahrscheinlichkeit, mit zwei Würfeln die Augensumme 12 zu werfen?", "1/36", ["1/12", "1/6", "2/36"], 2)
    add("Wie groß ist die Wahrscheinlichkeit, mit zwei Würfeln die Augensumme 7 zu werfen?", "6/36 (1/6)", ["1/12", "7/36", "1/7"], 3)
    add("Wie groß ist die Wahrscheinlichkeit, zweimal hintereinander Kopf zu werfen?", "1/4", ["1/2", "1/3", "2/4"], 2)
    add("Wie groß ist die Wahrscheinlichkeit, dreimal hintereinander Kopf zu werfen?", "1/8", ["1/6", "1/3", "3/8"], 2)
    add("Welche Augensumme kommt bei zwei Würfeln am häufigsten vor?", "7", ["6", "8", "12"], 2)
    add("In einem Beutel sind 3 rote und 5 blaue Kugeln. Wie wahrscheinlich ist es, eine rote zu ziehen?", "3/8", ["3/5", "5/8", "1/3"], 2)
    add("In einem Beutel sind 4 grüne und 6 gelbe Kugeln. Wie wahrscheinlich ist es, eine gelbe zu ziehen?", "60 %", ["40 %", "50 %", "66 %"], 2)
    # geometry
    for name_, corners, edges, faces in (("Würfel", 8, 12, 6), ("Tetraeder", 4, 6, 4), ("Oktaeder", 6, 12, 8), ("Dodekaeder", 20, 30, 12), ("Ikosaeder", 12, 30, 20), ("quadratische Pyramide", 5, 8, 5), ("Dreiecksprisma", 6, 9, 5)):
        art = "Eine" if name_.startswith("quad") else "Ein"
        add(f"Wie viele Ecken hat {art.lower()} {name_}?", corners, [edges, faces, corners + 2], 2 if name_ in ("Würfel", "quadratische Pyramide") else 3)
        add(f"Wie viele Kanten hat {art.lower()} {name_}?", edges, [corners, faces, edges + 2], 3)
    for n, name_ in ((3, "Dreieck"), (4, "Viereck"), (5, "Fünfeck"), (6, "Sechseck"), (8, "Achteck"), (10, "Zehneck")):
        add(f"Wie groß ist die Innenwinkelsumme eines {name_}s?", f"{(n - 2) * 180}°", [f"{n * 180}°", f"{(n - 1) * 180}°", f"{(n - 2) * 90}°"], 2 if n <= 4 else 3)
    for _ in range(40):
        a, b = rng.randint(3, 20), rng.randint(3, 20)
        add(f"Ein Rechteck ist {a} cm lang und {b} cm breit. Wie groß ist sein Umfang?", f"{2 * (a + b)} cm", [f"{a * b} cm", f"{a + b} cm", f"{2 * a + b} cm"], 1)
        add(f"Ein Rechteck ist {a} cm lang und {b} cm breit. Wie groß ist seine Fläche?", f"{a * b} cm²", [f"{2 * (a + b)} cm²", f"{a * b + a} cm²", f"{(a + b) * 2 - 2} cm²"], 1)
    for s in (3, 4, 5, 6, 8, 10, 12):
        add(f"Ein Würfel hat die Kantenlänge {s} cm. Wie groß ist sein Volumen?", f"{s ** 3} cm³", [f"{s * s} cm³", f"{6 * s * s} cm³", f"{s * 3} cm³"], 2)
    # letter sequences and odd one out
    for _ in range(40):
        start = rng.randint(0, 15)
        step = rng.choice([1, 2, 3])
        seq = [chr(65 + start + k * step) for k in range(4)]
        nxt = chr(65 + start + 4 * step)
        add(f"Welcher Buchstabe folgt: {', '.join(seq)}, …?", nxt, [chr(ord(nxt) + 1), chr(ord(nxt) - 1), chr(ord(nxt) + 2)], 1 if step == 1 else 2)
    odd = [
        ("Apfel, Birne, Karotte, Kirsche", "Karotte", "Gemüse, die anderen sind Obst"), ("Hammer, Säge, Schraube, Zange", "Schraube", "kein Werkzeug"),
        ("Geige, Trompete, Cello, Kontrabass", "Trompete", "ein Blasinstrument"), ("Hund, Katze, Krokodil, Pferd", "Krokodil", "ein Reptil"),
        ("Rhein, Elbe, Bodensee, Donau", "Bodensee", "ein See"), ("Mars, Venus, Mond, Jupiter", "Mond", "kein Planet"),
        ("Kupfer, Eisen, Holz, Gold", "Holz", "kein Metall"), ("Paris, Rom, München, Madrid", "München", "keine Hauptstadt"),
        ("Dreieck, Quadrat, Würfel, Kreis", "Würfel", "ein Körper, keine Fläche"), ("Eule, Fledermaus, Adler, Spatz", "Fledermaus", "ein Säugetier"),
        ("Lachs, Hai, Delfin, Forelle", "Delfin", "ein Säugetier"), ("Tulpe, Rose, Eiche, Nelke", "Eiche", "ein Baum"),
        ("Auto, Fahrrad, Boot, Motorrad", "Boot", "fährt auf dem Wasser"), ("Mozart, Beethoven, Picasso, Bach", "Picasso", "ein Maler"),
        ("Fußball, Tennis, Schach, Handball", "Schach", "kein Ballsport"), ("Sonne, Sirius, Erde, Wega", "Erde", "kein Stern"),
        ("Wasserstoff, Sauerstoff, Wasser, Helium", "Wasser", "eine Verbindung, kein Element"), ("Lunge, Herz, Haut, Zahn", "Zahn", "kein Organ"),
        ("Montag, Mittwoch, März, Freitag", "März", "ein Monat"), ("Deutsch, Englisch, Europa, Spanisch", "Europa", "keine Sprache"),
    ]
    for items, answer, why in odd:
        parts = items.split(", ")
        add(f"Was passt nicht in die Reihe: {items}?", answer, [p for p in parts if p != answer], 1, f"{answer} ist {why}.")
    # time zones
    for _ in range(40):
        h = rng.randint(1, 12)
        diff = rng.choice([-9, -6, -5, 1, 2, 3, 8, 9])
        city = {-9: "Los Angeles", -6: "Chicago", -5: "New York", 1: "Athen", 2: "Moskau", 3: "Dubai", 8: "Tokio", 9: "Sydney"}[diff]
        res = (h + diff) % 24
        add(f"In Berlin ist es {h}:00 Uhr. {city} liegt {abs(diff)} Stunden {'vor' if diff > 0 else 'hinter'} Berlin. Wie spät ist es dort?", f"{res}:00 Uhr", [f"{(h - diff) % 24}:00 Uhr", f"{(res + 1) % 24}:00 Uhr", f"{(res - 2) % 24}:00 Uhr"], 2)
    # syllogisms
    syl = [
        ("Alle Katzen sind Tiere. Minka ist eine Katze. Was folgt daraus?", "Minka ist ein Tier.", ["Alle Tiere sind Katzen.", "Minka ist kein Tier.", "Nichts davon."]),
        ("Kein Fisch kann fliegen. Nemo ist ein Fisch. Was folgt?", "Nemo kann nicht fliegen.", ["Nemo kann fliegen.", "Alle Vögel sind Fische.", "Nemo ist kein Fisch."]),
        ("Wenn es regnet, ist die Straße nass. Die Straße ist trocken. Was folgt?", "Es regnet nicht.", ["Es regnet.", "Die Straße wird bald nass.", "Nichts davon."]),
        ("Wenn es regnet, ist die Straße nass. Die Straße ist nass. Was folgt sicher?", "Nichts Sicheres – sie könnte auch gewaschen worden sein.", ["Es regnet.", "Es hat geregnet.", "Es regnet nicht."]),
        ("Alle Quadrate sind Rechtecke. Was folgt?", "Jedes Quadrat ist ein Rechteck, aber nicht jedes Rechteck ein Quadrat.", ["Alle Rechtecke sind Quadrate.", "Kein Rechteck ist ein Quadrat.", "Quadrate sind keine Rechtecke."]),
        ("Anna ist größer als Ben. Ben ist größer als Clara. Wer ist am kleinsten?", "Clara", ["Anna", "Ben", "Nicht bestimmbar"]),
        ("Max ist jünger als Mia. Mia ist jünger als Noah. Wer ist am ältesten?", "Noah", ["Max", "Mia", "Nicht bestimmbar"]),
        ("Lina läuft schneller als Tim, aber langsamer als Ida. Wer ist am schnellsten?", "Ida", ["Lina", "Tim", "Nicht bestimmbar"]),
        ("Ein Vater hat drei Töchter. Jede Tochter hat einen Bruder. Wie viele Kinder hat der Vater?", "4", ["6", "3", "5"]),
        ("Zwei Väter und zwei Söhne essen drei Eier, jeder eins. Wie geht das?", "Es sind Großvater, Vater und Sohn.", ["Einer isst zwei.", "Ein Ei wird geteilt.", "Es geht nicht."]),
        ("Ein Bauer hat 17 Schafe. Alle bis auf 9 sterben. Wie viele bleiben?", "9", ["8", "17", "0"]),
        ("Wie viele Monate haben 28 Tage?", "Alle 12", ["Nur der Februar", "Einer", "Keiner"]),
        ("Was wiegt mehr: ein Kilo Federn oder ein Kilo Eisen?", "Beides gleich viel", ["Das Eisen", "Die Federn", "Kommt auf die Größe an"]),
        ("Ein Zug fährt von Berlin nach München, ein anderer von München nach Berlin. Welcher ist beim Treffen näher an Berlin?", "Beide gleich nah", ["Der Zug aus Berlin", "Der Zug aus München", "Der schnellere Zug"]),
        ("Wenn 3 Katzen in 3 Minuten 3 Mäuse fangen, wie lange brauchen 100 Katzen für 100 Mäuse?", "3 Minuten", ["100 Minuten", "300 Minuten", "33 Minuten"]),
        ("Ein Schläger und ein Ball kosten 1,10 €. Der Schläger kostet 1 € mehr als der Ball. Was kostet der Ball?", "5 Cent", ["10 Cent", "1 €", "15 Cent"]),
        ("In einem Teich verdoppelt sich die Seerosenfläche täglich. Nach 48 Tagen ist er voll. Wann war er halb voll?", "Nach 47 Tagen", ["Nach 24 Tagen", "Nach 46 Tagen", "Nach 12 Tagen"]),
        ("Ich habe Städte, aber keine Häuser; Wälder, aber keine Bäume; Wasser, aber keine Fische. Was bin ich?", "Eine Landkarte", ["Ein Traum", "Ein Buch", "Ein Fernseher"]),
        ("Was wird nasser, je mehr es trocknet?", "Ein Handtuch", ["Ein Schwamm", "Ein Regenschirm", "Die Sonne"]),
        ("Was hat Zähne, kann aber nicht beißen?", "Ein Kamm", ["Ein Hund", "Ein Löffel", "Eine Schere"]),
        ("Was geht morgens auf vier, mittags auf zwei und abends auf drei Beinen?", "Der Mensch", ["Der Hund", "Der Tisch", "Der Affe"]),
        ("Welche Zahl ist das Doppelte ihrer Hälfte?", "Jede Zahl", ["Nur 2", "Nur 0", "Nur 1"]),
        ("Ein Haus hat vier Wände, alle zeigen nach Süden. Ein Bär läuft vorbei. Welche Farbe hat er?", "Weiß – das Haus steht am Nordpol", ["Braun", "Schwarz", "Das geht nicht"]),
        ("Wie viele Tiere jeder Art nahm Moses mit auf die Arche?", "Keine – es war Noah", ["Zwei", "Sieben", "Eins"]),
        ("Du überholst im Rennen den Zweiten. Auf welchem Platz bist du jetzt?", "Zweiter", ["Erster", "Dritter", "Kommt darauf an"]),
    ]
    for q, a, w in syl:
        add(q, a, w, 2)
    # number properties
    for _ in range(40):
        n = rng.randint(12, 99)
        add(f"Wie groß ist die Summe aller Zahlen von 1 bis {n // 4 + 3}?", (n // 4 + 3) * (n // 4 + 4) // 2, [(n // 4 + 3) * (n // 4 + 3) // 2, (n // 4 + 3) * (n // 4 + 4), (n // 4 + 3) * (n // 4 + 4) // 2 + n // 4], 3)
    for n in range(2, 11):
        add(f"Wie viele Nullen hat eine Million hoch {n}? – also 10 hoch {6 * n}?", 6 * n, [n, 6 + n, 6 * n + 1], 3) if False else None
    for k in range(3, 12):
        add(f"Wie viele Möglichkeiten gibt es, {k} verschiedene Bücher in eine Reihe zu stellen?", f"{k}! = {__import__('math').factorial(k):,}".replace(",", "."), [f"{k * k}", f"{2 ** k}", f"{k * (k - 1)}"], 3)
    return out
