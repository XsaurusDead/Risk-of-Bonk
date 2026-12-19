"""Synthesizes the Quizmos sound effects and the ambient music loop (pure Python, no dependencies).

    python3 Tools/make_sounds.py            -> writes RawAssets/Audio/*.wav

The editor script Content/Python/init_unreal.py imports them as SoundWaves on the first start.
All sounds are generated here, so they are free to use and to change.
"""
import math
import os
import random
import struct
import wave

RATE = 22050
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "RawAssets", "Audio")


def write(name, samples, rate=RATE):
    os.makedirs(OUT, exist_ok=True)
    peak = max(1e-9, max(abs(s) for s in samples))
    gain = 0.89 / peak if peak > 0.89 else 1.0
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s * gain)) * 32767)) for s in samples))
    print(f"{name}.wav  {len(samples) / rate:.2f}s")


def env(i, n, attack=0.01, release=0.2):
    t = i / RATE
    total = n / RATE
    a = min(1.0, t / attack) if attack > 0 else 1.0
    r = min(1.0, (total - t) / release) if release > 0 else 1.0
    return max(0.0, min(a, r))


def tone(freq, dur, kind="sine", vol=0.5, attack=0.005, release=0.1, vibrato=0.0):
    n = int(dur * RATE)
    out = []
    phase = 0.0
    for i in range(n):
        f = freq * (1.0 + vibrato * math.sin(2 * math.pi * 6 * i / RATE))
        phase += 2 * math.pi * f / RATE
        if kind == "sine":
            v = math.sin(phase)
        elif kind == "square":
            v = 0.6 * (1 if math.sin(phase) >= 0 else -1) + 0.4 * math.sin(phase)
        elif kind == "tri":
            v = 2 / math.pi * math.asin(math.sin(phase))
        else:
            v = math.sin(phase) + 0.3 * math.sin(2 * phase) + 0.15 * math.sin(3 * phase)
        out.append(v * vol * env(i, n, attack, release))
    return out


def mix(*tracks):
    n = max(len(t) for t in tracks)
    out = [0.0] * n
    for t in tracks:
        for i, v in enumerate(t):
            out[i] += v
    return out


def seq(*parts):
    out = []
    for p in parts:
        out.extend(p)
    return out


def at(offset, samples):
    return [0.0] * int(offset * RATE) + samples


def silence(dur):
    return [0.0] * int(dur * RATE)


def noise(dur, vol=0.4, attack=0.002, release=0.05, lowpass=0.5):
    n = int(dur * RATE)
    out = []
    last = 0.0
    for i in range(n):
        last = last + lowpass * (random.uniform(-1, 1) - last)
        out.append(last * vol * env(i, n, attack, release))
    return out


def sweep(f0, f1, dur, vol=0.5, kind="sine"):
    n = int(dur * RATE)
    out = []
    phase = 0.0
    for i in range(n):
        f = f0 + (f1 - f0) * (i / n)
        phase += 2 * math.pi * f / RATE
        v = math.sin(phase) if kind == "sine" else 2 / math.pi * math.asin(math.sin(phase))
        out.append(v * vol * env(i, n, 0.01, dur * 0.4))
    return out


NOTE = {"C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23, "G4": 392.0, "A4": 440.0, "B4": 493.88,
        "C5": 523.25, "D5": 587.33, "E5": 659.25, "F5": 698.46, "G5": 783.99, "A5": 880.0, "B5": 987.77,
        "C6": 1046.5, "E6": 1318.5, "A3": 220.0, "F3": 174.61, "C3": 130.81, "G3": 196.0, "E3": 164.81, "D3": 146.83}


def main():
    random.seed(7)
    write("SFX_Click", tone(1250, 0.05, "sine", 0.5, 0.001, 0.04))
    write("SFX_Tick", tone(2100, 0.03, "sine", 0.35, 0.001, 0.025))

    dice = []
    t = 0.0
    gap = 0.045
    while t < 0.75:
        dice.append(at(t, noise(0.03, 0.55, 0.001, 0.025, 0.7)))
        t += gap
        gap *= 1.13
    write("SFX_Dice", mix(*dice))

    write("SFX_Step", mix(sweep(190, 80, 0.09, 0.6), noise(0.05, 0.12, 0.001, 0.04, 0.2)))
    write("SFX_Coin", seq(tone(NOTE["B5"], 0.07, "square", 0.32, 0.002, 0.02), tone(NOTE["E6"], 0.22, "square", 0.32, 0.002, 0.18)))
    write("SFX_CoinLoss", sweep(650, 220, 0.32, 0.5, "tri"))
    write("SFX_Correct", mix(*[at(i * 0.075, tone(NOTE[n], 0.28, "bell", 0.35, 0.003, 0.2)) for i, n in enumerate(["C5", "E5", "G5", "C6"])]))
    write("SFX_Wrong", seq(tone(196, 0.16, "square", 0.3, 0.004, 0.05), tone(147, 0.32, "square", 0.3, 0.004, 0.2)))

    fanfare = mix(
        *[at(i * 0.11, tone(NOTE[n], 0.5, "tri", 0.3, 0.004, 0.3)) for i, n in enumerate(["C5", "E5", "G5"])],
        at(0.33, tone(NOTE["C6"], 1.1, "bell", 0.38, 0.004, 0.8, vibrato=0.004)),
        at(0.33, tone(NOTE["E5"], 1.1, "tri", 0.18, 0.004, 0.8)),
        at(0.33, tone(NOTE["G5"], 1.1, "tri", 0.18, 0.004, 0.8)),
    )
    write("SFX_Fanfare", fanfare)

    whoosh = []
    n = int(0.8 * RATE)
    last = 0.0
    for i in range(n):
        cutoff = 0.05 + 0.6 * math.sin(math.pi * i / n)
        last += cutoff * (random.uniform(-1, 1) - last)
        whoosh.append(last * 0.6 * env(i, n, 0.15, 0.3))
    write("SFX_Whoosh", mix(whoosh, sweep(300, 900, 0.8, 0.12)))

    write("SFX_Item", mix(*[at(i * 0.06, tone(f, 0.18, "sine", 0.28, 0.002, 0.14, vibrato=0.01)) for i, f in enumerate([880, 1175, 1480, 1760, 2349])]))
    write("SFX_Event", mix(*[at(i * 0.14, tone(NOTE[n], 0.35, "bell", 0.33, 0.004, 0.25)) for i, n in enumerate(["A4", "C5", "E5"])]))
    write("SFX_Bad", mix(sweep(420, 140, 0.7, 0.4, "tri"), at(0.05, sweep(445, 150, 0.65, 0.25, "tri"))))

    # ---- ambient music loop: Am - F - C - G pads with soft plucks (32 s, seamless) ----
    bars = [("A3", "C4", "E4"), ("F3", "A3", "C4"), ("C4", "E4", "G4"), ("G3", "B4", "D4")]
    bar_len = 8.0
    total = int(bar_len * len(bars) * RATE)
    music = [0.0] * total
    for b, chord in enumerate(bars):
        start = b * bar_len
        for note in chord:
            f = NOTE[note]
            pad_len = bar_len + 1.0
            n = int(pad_len * RATE)
            for i in range(n):
                tt = i / RATE
                amp = 0.07 * min(1.0, tt / 1.5) * min(1.0, (pad_len - tt) / 1.5)
                v = amp * (math.sin(2 * math.pi * f * tt) + 0.35 * math.sin(2 * math.pi * f * 2.003 * tt)) * (0.85 + 0.15 * math.sin(2 * math.pi * 0.25 * tt))
                idx = (int(start * RATE) + i) % total
                music[idx] += v
        # sparkle plucks
        rng = random.Random(b)
        for k in range(6):
            note = rng.choice(chord)
            f = NOTE[note] * 2
            p = tone(f, 1.6, "bell", 0.05, 0.003, 1.4)
            off = int((start + k * 1.3 + rng.uniform(0, 0.4)) * RATE)
            for i, v in enumerate(p):
                music[(off + i) % total] += v
    write("MUS_Space", music)


if __name__ == "__main__":
    main()
