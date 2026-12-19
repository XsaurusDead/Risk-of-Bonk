"""Builds quizmos/assets/data/questions.json: the handwritten questions (handwritten.json) plus thousands of
questions generated from the fact tables in data_*.py. Deterministic (fixed seed).

    python3 build.py

Arithmetic, Roman numerals, sequences and calendar puzzles are generated at runtime (js/quizgen.js).
Question format: { q, a: [correct, wrong, wrong, wrong], d: difficulty 1-3, f?: fun fact }.
"""
import json
import os
import random
import re

from data_culture import BOOKS, COMPOSERS, FILMS, GAMES, HISTORY, HISTORY_FACTS, INVENTIONS, PAINTINGS, SONGS
from data_geo import (BUNDESLAENDER, COUNTRIES, CURRENCIES, GEO_FACTS, LANDMARKS, LANGUAGES, OESTERREICH, RIVERS,
                      US_STATES)
from data_more import (BODY_FACTS, DISH_COUNTRIES, DISHES, FOOD_FACTS, GODS, GREEK_ROMAN, MOONS, MYTH_FACTS, PLANETS,
                       RECORDS, SPACE_FACTS)
import data_topics as T
import gen2
from data_misc import (ABBREVIATIONS, ANIMAL_CLASS_NAMES, ANIMAL_CLASSES, ANIMAL_YOUNG, ANTONYMS, ELEMENTS, EN, ES, FR, IT,
                       OLYMPICS, SCIENCE_FACTS, SPORT_FACTS, UNITS, WORLD_CUP, WORLD_CUP_TEAMS)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "data", "questions.json"))
rng = random.Random(4242)


def strip_article(s):
    return re.sub(r"^(der|die|das|den|dem) ", "", s)


def cap(s):
    return s[0].upper() + s[1:]


def wrong(correct, pool, n=3, prefer=None):
    """n distinct wrong answers from pool (preferring `prefer`), never equal to the correct one."""
    seen = {correct.lower()}
    out = []
    for group in ([prefer] if prefer else []) + [pool]:
        cand = [x for x in group if x.lower() not in seen]
        rng.shuffle(cand)
        for c in cand:
            if len(out) == n:
                break
            if c.lower() in seen:
                continue
            seen.add(c.lower())
            out.append(c)
    assert len(out) == n, (correct, pool[:5])
    return out


def Q(q, a, wr, d, f=None):
    item = {"q": q, "a": [a] + list(wr), "d": max(1, min(3, d))}
    if f:
        item["f"] = f
    return item


def years_near(y):
    out = set()
    while len(out) < 3:
        o = y + rng.choice([-1, 1]) * rng.choice([1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20])
        if o != y and o > 0:
            out.add(o)
    return [str(v) for v in out]


def fact_items(rows):
    return [Q(*r) for r in rows]


# ------------------------------------------------------------------ generators

def capitals():
    out = []
    caps = [c[2] for c in COUNTRIES]
    names = [strip_article(c[0]) for c in COUNTRIES]
    by_cont = {}
    for c in COUNTRIES:
        by_cont.setdefault(c[3], []).append(c)
    for nom, dat, cap_, cont, d in COUNTRIES:
        same = [x[2] for x in by_cont[cont] if x[2] != cap_]
        out.append(Q(f"Wie heißt die Hauptstadt von {dat}?", cap_, wrong(cap_, caps, prefer=same), d))
        if cap_ != strip_article(nom):
            same_n = [strip_article(x[0]) for x in by_cont[cont]]
            out.append(Q(f"{cap_} ist die Hauptstadt von …", strip_article(nom), wrong(strip_article(nom), names, prefer=same_n), d + 1 if d < 3 else 3))
    return out


PLURAL = {"die USA", "die Niederlande", "die Philippinen", "die Vereinigten Arabischen Emirate", "die Bahamas"}


def continents():
    out = []
    conts = ["Europa", "Asien", "Afrika", "Nordamerika", "Südamerika", "Ozeanien"]
    for nom, dat, cap_, cont, d in COUNTRIES:
        if "/" in cont:
            continue
        verb = "liegen" if nom in PLURAL else "liegt"
        out.append(Q(f"Auf welchem Kontinent {verb} {nom}?", cont, wrong(cont, conts), max(1, d - 1)))
    return out


def dative(country):
    for nom, dat, *_ in COUNTRIES:
        if nom == country:
            return dat
    return country


def currencies():
    out = []
    pool = sorted({c for _, c in CURRENCIES})
    for country, cur in CURRENCIES:
        d = 1 if cur == "Euro" else 2
        out.append(Q(f"Mit welcher Währung bezahlt man in {dative(country)}?", cur, wrong(cur, pool), d))
    return out


def languages():
    pool = sorted({l for _, l in LANGUAGES} | {"Französisch", "Italienisch", "Russisch", "Chinesisch", "Englisch"})
    return [Q(f"Welche Sprache spricht man hauptsächlich in {dative(c)}?", l, wrong(l, pool), 1 if l in ("Spanisch", "Englisch", "Deutsch") else 2) for c, l in LANGUAGES]


def states():
    out = []
    for rows, label, d in ((BUNDESLAENDER, "Landeshauptstadt des Bundeslandes", 1), (OESTERREICH, "Landeshauptstadt des österreichischen Bundeslandes", 2), (US_STATES, "Hauptstadt des US-Bundesstaats", 3)):
        caps = [c for _, c in rows]
        names = [n for n, _ in rows]
        for name, city in rows:
            if name == city:
                continue
            out.append(Q(f"Wie heißt die {label} {name}?", city, wrong(city, caps), d))
            if rows is not US_STATES:
                out.append(Q(f"{city} ist die {label} …", name, wrong(name, names), d))
    return out


def landmarks():
    pool = sorted({strip_article(c) for _, c in LANDMARKS} | {"Portugal", "Mexiko", "Japan", "Norwegen", "Kanada"})
    return [Q(f"In welchem Land {'befinden' if any(k in lm for k in ('Pyramiden', 'Towers', 'Statuen')) else 'befindet'} sich {lm}?", strip_article(c), wrong(strip_article(c), pool), 1 if lm.startswith(("der Eiffel", "das Kolos", "die Freiheits", "Big Ben", "die Pyramiden", "das Brandenburger")) else 2) for lm, c in LANDMARKS]


def rivers():
    pool = sorted({strip_article(c) for _, c in RIVERS} | {"Deutschland", "Österreich", "Ungarn", "Kanada"})
    return [Q(f"Durch welches Land fließt {r}?", strip_article(c), wrong(strip_article(c), pool), 2) for r, c in RIVERS]


def elements():
    out = []
    syms = [e[0] for e in ELEMENTS]
    names = [e[1] for e in ELEMENTS]
    for sym, name, z, d in ELEMENTS:
        out.append(Q(f"Für welches chemische Element steht das Symbol „{sym}“?", name, wrong(name, names), d))
        out.append(Q(f"Welches chemische Symbol hat {name}?", sym, wrong(sym, syms), d))
        if z <= 30 or d == 1:
            near = sorted({max(1, z + k) for k in (-3, -2, -1, 1, 2, 3, 5)} - {z})
            out.append(Q(f"Welche Ordnungszahl hat {name} im Periodensystem?", str(z), wrong(str(z), [str(v) for v in near]), min(3, d + 1)))
    return out


def units():
    pool = [u for _, u, _ in UNITS]
    return [Q(f"In welcher SI-Einheit misst man {q}?", u, wrong(u, pool), d) for q, u, d in UNITS]


def works(rows, ask, ask_rev=None, rev_label=None):
    out = []
    creators = sorted({r[1] for r in rows})
    titles = [r[0] for r in rows]
    for title, who, d in rows:
        out.append(Q(ask.format(t=title), who, wrong(who, creators), d))
        if ask_rev:
            others = [t for t, w, _ in rows if w != who]
            out.append(Q(ask_rev.format(w=who), f"„{title}“" if rev_label else title, [f"„{x}“" if rev_label else x for x in wrong(title, others)], min(3, d + 1)))
    return out


def history():
    out = [Q(q, str(y), years_near(y), d) for q, y, d in HISTORY]
    return out + fact_items(HISTORY_FACTS)


def worldcup():
    out = []
    for y, team in WORLD_CUP:
        out.append(Q(f"Wer wurde {y} Fußball-Weltmeister der Männer?", team, wrong(team, WORLD_CUP_TEAMS), 2 if y < 1990 else 1))
    for y, kind, city in OLYMPICS:
        label = "2020 (ausgetragen 2021)" if y == 2021 else str(y)
        pool = [c for _, k, c in OLYMPICS if k == kind]
        out.append(Q(f"Wo fanden die Olympischen {kind}spiele {label} statt?", city, wrong(city, pool), 2))
    return out


ARTICLES = {
    "Delfin": "der", "Wal": "der", "Fledermaus": "die", "Pinguin": "der", "Strauß": "der", "Kiwi": "der", "Krokodil": "das",
    "Schildkröte": "die", "Blindschleiche": "die", "Chamäleon": "das", "Frosch": "der", "Salamander": "der", "Axolotl": "der",
    "Molch": "der", "Seepferdchen": "das", "Hai": "der", "Aal": "der", "Rochen": "der", "Biene": "die", "Libelle": "die",
    "Marienkäfer": "der", "Ameise": "die", "Skorpion": "der", "Zecke": "die", "Vogelspinne": "die", "Tintenfisch": "der",
    "Schnecke": "die", "Muschel": "die", "Schnabeltier": "das", "Igel": "der", "Seekuh": "die", "Robbe": "die", "Emu": "der",
    "Leguan": "der", "Kröte": "die", "Schmetterling": "der", "Heuschrecke": "die", "Walhai": "der", "Kolibri": "der", "Komodowaran": "der",
}

FACT_FOR = {
    "Delfin": "Delfine atmen Luft und säugen ihre Jungen.", "Wal": "Wale sind Säugetiere und atmen durch ein Blasloch.",
    "Fledermaus": "Fledermäuse sind die einzigen Säugetiere, die richtig fliegen können.", "Pinguin": "Pinguine können nicht fliegen, aber hervorragend tauchen.",
    "Blindschleiche": "Die Blindschleiche ist eine Echse ohne Beine – keine Schlange.", "Axolotl": "Axolotl bleiben ihr Leben lang im Larvenstadium.",
    "Seepferdchen": "Beim Seepferdchen trägt das Männchen die Jungen aus.", "Walhai": "Der Walhai ist der größte Fisch der Welt.",
    "Tintenfisch": "Tintenfische sind Weichtiere – verwandt mit Schnecken.", "Schnabeltier": "Das Schnabeltier ist ein Säugetier, das Eier legt.",
    "Skorpion": "Skorpione haben wie Spinnen acht Beine.",
}


def animals():
    out = []
    for name, cls, d in ANIMAL_CLASSES:
        out.append(Q(f"Zu welcher Tiergruppe gehört {ARTICLES[name]} {name}?", cls, wrong(cls, ANIMAL_CLASS_NAMES), d, FACT_FOR.get(name)))
    young = sorted({y for _, y, _ in ANIMAL_YOUNG} | {"Welpe", "Junges", "Larve", "Nestling"})
    for where, y, d in ANIMAL_YOUNG:
        out.append(Q(f"Wie heißt das Jungtier {where}?", y, wrong(y, young), d))
    return out


def vocab():
    out = []
    for rows, lang, adj in ((EN, "Englisch", "englische"), (FR, "Französisch", "französische"), (ES, "Spanisch", "spanische"), (IT, "Italienisch", "italienische")):
        foreign = [r[1] for r in rows]
        german = [r[0] for r in rows]
        def kind(de):
            return "noun" if de[:1].isupper() and de not in ("Danke", "Bitte", "Ja", "Nein", "Hallo", "Tschüss", "Guten Tag", "Auf Wiedersehen", "Guten Morgen", "Gute Nacht", "Hallo/Tschüss", "Bitte (Bitte schön)") else "verb" if de.endswith("en") or de.endswith("ern") else "other"
        for de, fo, d in rows:
            same = [r for r in rows if kind(r[0]) == kind(de)]
            out.append(Q(f"Was heißt „{de}“ auf {lang}?", fo, wrong(fo, foreign, prefer=[r[1] for r in same]), d))
            out.append(Q(f"Was bedeutet das {adj} Wort „{fo}“?", de, wrong(de, german, prefer=[r[0] for r in same]), d))
    return out


def antonyms():
    out = []
    words = [w for w, _, _ in ANTONYMS] + [a for _, a, _ in ANTONYMS]
    for w, a, d in ANTONYMS:
        pairs = {w.lower(), a.lower()}
        pool = [x for x in words if x.lower() not in pairs]
        kind = lambda x: x[:1].isupper()
        out.append(Q(f"Was ist das Gegenteil von „{w}“?", a, wrong(a, pool, prefer=[x for x in pool if kind(x) == kind(a)]), d))
        out.append(Q(f"Was ist das Gegenteil von „{a}“?", w, wrong(w, pool, prefer=[x for x in pool if kind(x) == kind(w)]), d))
    return out


def abbreviations():
    return [Q(f"Wofür steht die Abkürzung „{ab}“?", m, w, d) for ab, m, w, d in ABBREVIATIONS]


def kitchen():
    out = [Q(f"Aus welchem Land stammt das Gericht „{dish}“?", c, wrong(c, DISH_COUNTRIES), d) for dish, c, d in DISHES]
    return out + fact_items(FOOD_FACTS)


def myths():
    out = []
    greek = [g for g, _ in GREEK_ROMAN]
    roman = [r for _, r in GREEK_ROMAN]
    for g, r in GREEK_ROMAN:
        out.append(Q(f"Wie heißt der griechische Gott bzw. die Göttin {g} bei den Römern?", r, wrong(r, roman), 2))
        out.append(Q(f"Welche griechische Gottheit entspricht dem römischen {r}?", g, wrong(g, greek), 3))
    for god, myth, dom in GODS:
        same = [d for g2, m2, d in GODS if m2 == myth]
        out.append(Q(f"Wofür steht {god} in der {myth} Mythologie?", dom, wrong(dom, [d for *_, d in GODS], prefer=same), 2))
        names = [g2 for g2, m2, _ in GODS if m2 == myth]
        out.append(Q(f"Welche Gottheit steht in der {myth} Mythologie für: {dom}?", god, wrong(god, names), 2))
    return out + fact_items(MYTH_FACTS)


ORD = ["erste", "zweite", "dritte", "vierte", "fünfte", "sechste", "siebte", "achte"]


def space():
    out = []
    for k, p in enumerate(PLANETS):
        out.append(Q(f"Der wievielte Planet von der Sonne aus ist {'die Erde' if p == 'Erde' else p}?", f"Der {ORD[k]}", wrong(f"Der {ORD[k]}", [f"Der {o}" for o in ORD]), 1 if k < 4 else 2))
        out.append(Q(f"Welcher Planet ist der {ORD[k]} von der Sonne aus?", p, wrong(p, PLANETS), 1 if k < 4 else 2))
    for m, p in MOONS:
        out.append(Q(f"Um welchen Planeten kreist der Mond {m}?", p, wrong(p, ["Mars", "Jupiter", "Saturn", "Uranus", "Neptun", "Venus"]), 2 if p in ("Mars", "Jupiter") else 3))
    return out + fact_items(SPACE_FACTS)


# split the mixed science list by topic
ASTRO = ("Planet", "Galaxie", "Stern", "Pluto", "Sonne", "Mond")
ANIMAL = ("Tier", "Spinne", "Insekt", "Oktopus", "Säugetier", "Panda", "Koala", "Kuh", "Vogel", "Wirbeltier")
BODY = ("Knochen", "Organ", "Zähne", "Zahn", "Herz", "Blut", "Auge", "Chromosom", "Milchzähne", "Insulin", "Niere", "Urin")


def science_split():
    astro, animal, body, lab = [], [], [], []
    for row in SCIENCE_FACTS:
        q = row[0]
        if any(k in q for k in ASTRO) and "Erdatmosphäre" not in q:
            astro.append(row)
        elif any(k in q for k in ANIMAL):
            animal.append(row)
        elif any(k in q for k in BODY):
            body.append(row)
        else:
            lab.append(row)
    return fact_items(astro), fact_items(animal), fact_items(body), fact_items(lab)


# ------------------------------------------------------------------ assemble

def main():
    hand = {c["id"]: c for c in json.load(open(os.path.join(HERE, "handwritten.json"), encoding="utf-8"))["categories"]}
    astro, animal, body, lab = science_split()
    add = {
        "sternenkunde": astro + space(),
        "galaktische_kueche": kitchen(),
        "mythen_legenden": myths(),
        "kurioses": fact_items(RECORDS),
        "planet_erde": fact_items(GEO_FACTS) + continents() + states(),
        "tierisch_verrueckt": animal + animals(),
        "zeitreise": history(),
        "laborkittel": lab + elements() + units(),
        "koerperwelten": body + fact_items(BODY_FACTS),
        "erfinderwerkstatt": works(INVENTIONS, "Wer ist bekannt für {t}?"),
        "sprachgewirr": antonyms(),
        "sportarena": fact_items(SPORT_FACTS) + worldcup(),
        "kinogalaxie": works(FILMS, "Wer führte Regie bei „{t}“?"),
        "ohrwurm": works(SONGS, "Von wem stammt der Hit „{t}“?") + works(COMPOSERS, "Wer komponierte „{t}“?", "Welches Werk komponierte {w}?", True),
        "pixel_joystick": [Q(f"Aus welcher Spielereihe {'stammen' if ' und ' in c else 'stammt'} {c}?", s, wrong(s, sorted({x[1] for x in GAMES})), d) for c, s, d in GAMES],
    }
    new = [
        {"id": "weltreise", "name": "Weltreise", "tagline": "Hauptstädte, Wahrzeichen, Flüsse und Währungen", "color": "#1FB5A8",
         "questions": capitals() + landmarks() + rivers() + currencies() + languages()},
        {"id": "vokabel_vulkan", "name": "Vokabel-Vulkan", "tagline": "Englisch, Französisch, Spanisch, Italienisch", "color": "#FF6F59",
         "questions": vocab()},
        {"id": "buecher_bilder", "name": "Bücher und Bilder", "tagline": "Romane, Gemälde und ihre Schöpfer", "color": "#B98CFF",
         "questions": works(BOOKS, "Wer schrieb „{t}“?", "Welches Werk stammt von {w}?", True) + works(PAINTINGS, "Von wem stammt das Kunstwerk „{t}“?")},
        {"id": "abkuerzungen", "name": "Abkürzungs-Allerlei", "tagline": "NASA, TÜV und Co. – wofür steht das?", "color": "#7AA2FF",
         "questions": abbreviations()},
        {"id": "technik", "name": "Technik und Computer", "tagline": "Bits, Bytes, Netze und Maschinen", "color": "#4FC3F7", "questions": fact_items(T.TECH)},
        {"id": "wirtschaft", "name": "Wirtschaft und Geld", "tagline": "Börse, Märkte, Steuern und Währungen", "color": "#8BC34A", "questions": fact_items(T.ECONOMY)},
        {"id": "politik", "name": "Politik und Gesellschaft", "tagline": "Staaten, Wahlen, EU und UNO", "color": "#B0BEC5", "questions": fact_items(T.POLITICS)},
        {"id": "philosophie", "name": "Denken und Fühlen", "tagline": "Philosophie und Psychologie", "color": "#CE93D8", "questions": fact_items(T.PHILOSOPHY)},
        {"id": "religionen", "name": "Religionen und Weltkulturen", "tagline": "Glaube, Feste und heilige Orte", "color": "#FFCC80", "questions": fact_items(T.RELIGION)},
        {"id": "medizin", "name": "Medizin und Gesundheit", "tagline": "Krankheiten, Erste Hilfe und Ärzte", "color": "#EF5350", "questions": fact_items(T.MEDICINE)},
        {"id": "umwelt", "name": "Umwelt und Klima", "tagline": "Treibhausgase, Energie und Naturschutz", "color": "#66BB6A", "questions": fact_items(T.ENVIRONMENT)},
        {"id": "architektur", "name": "Architektur und Bauwerke", "tagline": "Von der Pyramide bis zum Wolkenkratzer", "color": "#A1887F", "questions": fact_items(T.ARCHITECTURE)},
        {"id": "serien", "name": "Serien und Streaming", "tagline": "Von Springfield bis Westeros", "color": "#E57373", "questions": fact_items(T.SERIES)},
        {"id": "comics", "name": "Comics, Anime und Manga", "tagline": "Superhelden, Gallier und Shonen", "color": "#FFB74D", "questions": fact_items(T.COMICS)},
        {"id": "fahrzeuge", "name": "Autos, Züge und Flugzeuge", "tagline": "Alles, was fährt, fliegt und schwimmt", "color": "#90A4AE", "questions": fact_items(T.VEHICLES)},
        {"id": "deutsch", "name": "Deutsche Sprache", "tagline": "Grammatik, Rechtschreibung und Fremdwörter", "color": "#F48FB1", "questions": fact_items(T.GERMAN)},
        {"id": "redewendungen", "name": "Redewendungen und Sprichwörter", "tagline": "Wer anderen eine Grube gräbt …", "color": "#FFD54F", "questions": fact_items(T.PROVERBS)},
        {"id": "zitate", "name": "Berühmte Zitate", "tagline": "Wer hat das gesagt?", "color": "#80CBC4", "questions": fact_items(T.QUOTES)},
        {"id": "flaggen", "name": "Flaggen der Welt", "tagline": "Sterne, Streifen, Kreuze und Kreise", "color": "#FF8A65", "questions": fact_items(T.FLAGS)},
        {"id": "antike", "name": "Antike und Mittelalter", "tagline": "Pharaonen, Legionen und Ritter", "color": "#D4A373", "questions": fact_items(T.ANCIENT)},
        {"id": "zwanzigstes", "name": "Das 20. Jahrhundert", "tagline": "Weltkriege, Kalter Krieg und Wende", "color": "#9FA8DA", "questions": fact_items(T.MODERN)},
        {"id": "physik_chemie", "name": "Physik und Chemie", "tagline": "Kräfte, Teilchen und Reaktionen", "color": "#4DD0E1", "questions": fact_items(T.PHYSICS_CHEM)},
        {"id": "ozeane_wetter", "name": "Ozeane und Wetter", "tagline": "Meere, Stürme und Wolken", "color": "#29B6F6", "questions": fact_items(T.OCEANS_WEATHER)},
        {"id": "instrumente", "name": "Instrumente und Musiktheorie", "tagline": "Saiten, Tasten, Takte und Tonarten", "color": "#BA68C8", "questions": fact_items(T.INSTRUMENTS)},
        {"id": "zeitstrahl", "name": "Zeitstrahl", "tagline": "Was war zuerst? Wer lebte wann?", "color": "#C5A880", "questions": gen2.timeline()},
        {"id": "vergleich", "name": "Größer, länger, schneller", "tagline": "Vergleiche aus Zahlen und Fakten", "color": "#81D4FA", "questions": gen2.compare()},
        {"id": "logik", "name": "Logik-Labor", "tagline": "Knobeln, schließen, rechnen", "color": "#AED581", "questions": gen2.logic()},
    ]
    cats = []
    for cid, c in hand.items():
        qs = list(c["questions"]) + add.get(cid, [])
        cats.append({**c, "questions": qs})
    cats += new
    # no duplicate questions, no duplicate answers within a question
    total = 0
    for c in cats:
        seen, keep = set(), []
        for q in c["questions"]:
            assert len(q["a"]) == 4 and len({x.lower() for x in q["a"]}) == 4, q
            key = q["q"] + "|" + "|".join(sorted(q["a"]))
            if key in seen:
                continue
            seen.add(key)
            keep.append(q)
        c["questions"] = keep
        total += len(keep)
        print(f"  {c['name']:<28} {len(keep):>5}")
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"categories": cats}, f, ensure_ascii=False, separators=(",", ":"))
    print(f"{total} questions in {len(cats)} categories -> {os.path.relpath(OUT)} ({os.path.getsize(OUT) // 1024} KB)")


if __name__ == "__main__":
    main()
