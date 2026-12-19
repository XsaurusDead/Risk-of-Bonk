"""Composes the Quizmos music with a small numpy synthesizer and writes loopable MP3s to quizmos/assets/audio/.

    python3 compose.py [track ...]        (needs numpy and ffmpeg)

Tracks: menu, moon, asteroids, blackhole, sun, quiz, finale – one mood per world plus menu, quiz and results.
Everything is generated from code (fixed seeds), so the music is free to use (CC0).
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "audio"))
TMP = os.environ.get("QZ_TMP", os.path.join(HERE, "tmp"))
os.makedirs(OUT, exist_ok=True)
os.makedirs(TMP, exist_ok=True)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
CHORDS = {"": [0, 4, 7], "m": [0, 3, 7], "7": [0, 4, 7, 10], "m7": [0, 3, 7, 10], "maj7": [0, 4, 7, 11], "sus2": [0, 2, 7], "sus4": [0, 5, 7], "dim": [0, 3, 6], "add9": [0, 4, 7, 14], "m9": [0, 3, 7, 10, 14], "6": [0, 4, 7, 9], "m6": [0, 3, 7, 9], "5": [0, 7]}
SCALES = {"major": [0, 2, 4, 5, 7, 9, 11], "minor": [0, 2, 3, 5, 7, 8, 10], "dorian": [0, 2, 3, 5, 7, 9, 10], "lydian": [0, 2, 4, 6, 7, 9, 11], "mixo": [0, 2, 4, 5, 7, 9, 10], "harm": [0, 2, 3, 5, 7, 8, 11], "pent": [0, 2, 4, 7, 9], "mpent": [0, 3, 5, 7, 10]}


def midi(name, octave):
    return 12 * (octave + 1) + NOTE[name]


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def chord_notes(root_midi, quality):
    return [root_midi + i for i in CHORDS[quality]]


# ------------------------------------------------------------------ dsp
def env(n, a, d, s, r, curve=1.0):
    """ADSR over n samples (times in seconds); the release eats into the end."""
    a_n, d_n, r_n = int(a * SR), int(d * SR), int(r * SR)
    out = np.ones(n, np.float32) * s
    a_n = min(a_n, n)
    out[:a_n] = np.linspace(0, 1, a_n, endpoint=False) ** curve
    if a_n < n:
        dd = min(d_n, n - a_n)
        out[a_n:a_n + dd] = np.linspace(1, s, dd, endpoint=False)
    rr = min(r_n, n)
    if rr > 0:
        out[n - rr:] *= np.linspace(1, 0, rr) ** 1.5
    return out


def osc(kind, f, n, phase=0.0, drift=0.0):
    t = np.arange(n, dtype=np.float64) / SR
    if drift:
        f = f * (1 + drift * np.sin(2 * np.pi * 5.3 * t) )
        ph = 2 * np.pi * np.cumsum(f) / SR + phase
    else:
        ph = 2 * np.pi * f * t + phase
    if kind == "sine":
        return np.sin(ph)
    x = (ph / (2 * np.pi)) % 1.0
    if kind == "saw":
        return 2 * x - 1
    if kind == "square":
        return np.where(x < 0.5, 1.0, -1.0)
    if kind == "pulse":
        return np.where(x < 0.3, 1.0, -1.0)
    if kind == "tri":
        return 4 * np.abs(x - 0.5) - 1
    raise ValueError(kind)


def lowpass(x, cutoff, order=2):
    """Gentle Butterworth-shaped lowpass through the FFT (fine for notes and whole tracks)."""
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X *= 1 / np.sqrt(1 + (f / max(20.0, cutoff)) ** (2 * order))
    return np.fft.irfft(X, n)


def highpass(x, cutoff, order=2):
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X *= 1 / np.sqrt(1 + (max(1.0, cutoff) / np.maximum(f, 1e-3)) ** (2 * order))
    return np.fft.irfft(X, n)


def bandpass(x, lo, hi):
    return highpass(lowpass(x, hi), lo)


def soft(x, drive=1.0):
    return np.tanh(x * drive) / np.tanh(drive)


def reverb_ir(seconds, decay, rng, bright=0.5):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n) * np.exp(-t * decay)
    noise[: int(0.01 * SR)] *= np.linspace(0, 1, int(0.01 * SR))
    noise = lowpass(noise, 1500 + 6000 * bright, 1)
    return noise / (np.abs(noise).sum() ** 0.5 + 1e-9)


def convolve(x, ir):
    n = len(x) + len(ir) - 1
    N = 1 << (n - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[: len(x)]
    return y


def delay(x, seconds, feedback, taps=6):
    d = int(seconds * SR)
    y = np.zeros_like(x)
    g = 1.0
    for k in range(1, taps + 1):
        g *= feedback
        if k * d >= len(x):
            break
        y[k * d:] += x[: len(x) - k * d] * g
    return y


# ------------------------------------------------------------------ instruments (mono note renderers)
class Inst:
    def __init__(self, fn, gain=1.0, pan=0.0, width=0.0, cutoff=None, send=0.3):
        self.fn, self.gain, self.pan, self.width, self.cutoff, self.send = fn, gain, pan, width, cutoff, send


def i_pad(f, n, vel):
    w = osc("saw", f, n, 0.1) + osc("saw", f * 1.004, n, 1.7) + osc("saw", f * 0.996, n, 2.9) + 0.6 * osc("sine", f * 0.5, n)
    w = lowpass(w, 500 + 2500 * vel, 2)
    return w * env(n, 0.5, 0.6, 0.75, 0.9) * 0.22


def i_warm(f, n, vel):
    w = osc("tri", f, n) + 0.5 * osc("sine", f * 2, n, 0.3) + 0.4 * osc("tri", f * 1.003, n, 1.1)
    return lowpass(w, 1200 + 2000 * vel) * env(n, 0.25, 0.4, 0.8, 0.6) * 0.35


def i_bell(f, n, vel):
    t = np.arange(n) / SR
    w = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) + 0.45 * np.sin(2 * np.pi * f * 2.76 * t + 0.4) * np.exp(-t * 5.5) + 0.25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 9) + 0.2 * np.sin(2 * np.pi * f * 0.5 * t) * np.exp(-t * 2)
    return w * env(n, 0.002, 0.1, 1.0, 0.05) * 0.6


def i_box(f, n, vel):
    """music box"""
    t = np.arange(n) / SR
    w = np.sin(2 * np.pi * f * t) * np.exp(-t * 4) + 0.5 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 10) + 0.3 * np.sin(2 * np.pi * f * 6.3 * t) * np.exp(-t * 14)
    return w * env(n, 0.001, 0.05, 1.0, 0.03) * 0.55


def i_pluck(f, n, vel):
    t = np.arange(n) / SR
    w = osc("saw", f, n) * 0.6 + osc("square", f, n, 0.5) * 0.4
    w = lowpass(w, 600 + 3500 * vel * np.exp(-3 * t[-1]) + 200, 2)
    return w * (np.exp(-t * 5.5) * 0.85 + 0.15) * env(n, 0.002, 0.08, 0.7, 0.08) * 0.55


def i_arp(f, n, vel):
    t = np.arange(n) / SR
    w = osc("pulse", f, n) + 0.5 * osc("saw", f * 1.005, n, 0.7)
    return lowpass(w, 900 + 3000 * vel) * np.exp(-t * 7) * env(n, 0.002, 0.05, 0.6, 0.04) * 0.4


def i_bass(f, n, vel):
    w = osc("sine", f, n) * 0.8 + osc("saw", f, n) * 0.35 + osc("square", f * 0.5, n) * 0.2
    return lowpass(w, 260 + 500 * vel, 2) * env(n, 0.005, 0.15, 0.75, 0.08) * 0.75


def i_subbass(f, n, vel):
    w = osc("sine", f, n) + 0.3 * osc("tri", f, n)
    return w * env(n, 0.01, 0.2, 0.8, 0.15) * 0.8


def i_lead(f, n, vel):
    w = osc("square", f, n, 0.0, 0.004) * 0.55 + osc("saw", f * 1.003, n, 0.9, 0.004) * 0.45
    w = lowpass(w, 1800 + 2500 * vel, 2)
    return w * env(n, 0.02, 0.15, 0.7, 0.12) * 0.4


def i_flute(f, n, vel):
    w = osc("sine", f, n, 0.0, 0.006) + 0.25 * osc("tri", f * 2, n, 0.3, 0.006) + 0.08 * np.random.default_rng(int(f)).standard_normal(n)
    return lowpass(w, 2200, 1) * env(n, 0.08, 0.2, 0.8, 0.15) * 0.45


def i_brass(f, n, vel):
    t = np.arange(n) / SR
    w = osc("saw", f, n) + osc("saw", f * 1.006, n, 1.3) + 0.5 * osc("saw", f * 0.5, n)
    sweep = 400 + 2600 * vel * (1 - np.exp(-t * 12))
    w = lowpass(w, float(sweep.mean()), 2)
    return w * env(n, 0.05, 0.2, 0.8, 0.15, 0.7) * 0.32


def i_choir(f, n, vel):
    w = sum(osc("sine", f * r, n, p) * g for r, p, g in ((1, 0, 1), (1.002, 1, 0.8), (0.998, 2, 0.8), (2, 0.5, 0.35), (3, 1.5, 0.15), (0.5, 0.2, 0.4)))
    return lowpass(w, 1800, 1) * env(n, 0.6, 0.5, 0.8, 1.0) * 0.26


def i_organ(f, n, vel):
    w = sum(osc("sine", f * r, n) * g for r, g in ((1, 1), (2, 0.6), (3, 0.35), (4, 0.25), (0.5, 0.5)))
    return w * env(n, 0.02, 0.1, 0.9, 0.08) * 0.3


def i_drone(f, n, vel):
    w = osc("saw", f, n) * 0.4 + osc("saw", f * 1.002, n, 1) * 0.4 + osc("sine", f * 0.5, n) * 0.8 + osc("square", f * 0.5005, n) * 0.15
    return lowpass(w, 220 + 300 * vel, 2) * env(n, 1.2, 1.0, 0.8, 1.5) * 0.4


# ------------------------------------------------------------------ drums
def d_kick(vel, rng):
    n = int(0.42 * SR)
    t = np.arange(n) / SR
    f = 42 + 140 * np.exp(-t * 28)
    w = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5)
    click = rng.standard_normal(n) * np.exp(-t * 300) * 0.4
    return soft((w + click) * 1.6) * vel * 0.9


def d_snare(vel, rng):
    n = int(0.28 * SR)
    t = np.arange(n) / SR
    noise = bandpass(rng.standard_normal(n), 900, 7500) * np.exp(-t * 16)
    tone = np.sin(2 * np.pi * 185 * t) * np.exp(-t * 22) * 0.8
    return (noise * 0.9 + tone) * vel * 0.65


def d_clap(vel, rng):
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    w = np.zeros(n)
    for k, off in enumerate((0, 0.012, 0.024)):
        o = int(off * SR)
        w[o:] += (bandpass(rng.standard_normal(n - o), 1200, 6000) * np.exp(-(t[: n - o]) * (60 if k < 2 else 14)))
    return w * vel * 0.45


def d_hat(vel, rng, open_=False):
    n = int((0.32 if open_ else 0.07) * SR)
    t = np.arange(n) / SR
    w = highpass(rng.standard_normal(n), 7000) * np.exp(-t * (7 if open_ else 55))
    return w * vel * (0.35 if open_ else 0.3)


def d_shaker(vel, rng):
    n = int(0.09 * SR)
    t = np.arange(n) / SR
    return bandpass(rng.standard_normal(n), 3000, 9000) * np.exp(-t * 35) * vel * 0.22


def d_tom(vel, rng, f=110):
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    w = np.sin(2 * np.pi * (f + 60 * np.exp(-t * 18)) * t) * np.exp(-t * 6)
    return w * vel * 0.7


def d_perc(vel, rng):
    """a wooden block / rim"""
    n = int(0.08 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 820 * t) * np.exp(-t * 60) + bandpass(rng.standard_normal(n), 2000, 5000) * np.exp(-t * 90) * 0.5) * vel * 0.4


DRUMS = {"kick": d_kick, "snare": d_snare, "clap": d_clap, "hat": d_hat, "ohat": lambda v, r: d_hat(v, r, True), "shaker": d_shaker, "tom": d_tom, "tomlo": lambda v, r: d_tom(v, r, 70), "perc": d_perc}


# ------------------------------------------------------------------ the song
class Song:
    def __init__(self, bpm, bars, seed, swing=0.0):
        self.bpm, self.bars, self.swing = bpm, bars, swing
        self.spb = 60.0 / bpm  # seconds per beat
        self.n = int(bars * 4 * self.spb * SR)
        self.tail = int(3.0 * SR)
        self.L = np.zeros(self.n + self.tail)
        self.R = np.zeros(self.n + self.tail)
        self.rng = np.random.default_rng(seed)
        self.sendL = np.zeros(self.n + self.tail)
        self.sendR = np.zeros(self.n + self.tail)
        self.cache = {}

    def at(self, beat):
        if self.swing and abs(beat * 2 - round(beat * 2)) < 1e-6 and round(beat * 2) % 2 == 1:
            beat += self.swing * 0.5
        return int(beat * self.spb * SR)

    def mix(self, w, start, pan, gain, send):
        if start >= self.n + self.tail:
            return
        end = min(len(w), self.n + self.tail - start)
        l = math.cos((pan + 1) * math.pi / 4) * gain
        r = math.sin((pan + 1) * math.pi / 4) * gain
        self.L[start:start + end] += w[:end] * l
        self.R[start:start + end] += w[:end] * r
        if send:
            self.sendL[start:start + end] += w[:end] * l * send
            self.sendR[start:start + end] += w[:end] * r * send

    def note(self, inst, beat, m, dur, vel=0.8, pan=None):
        n = max(int(dur * self.spb * SR), int(0.05 * SR))
        key = (id(inst), m, n, round(vel, 2))
        if key not in self.cache:
            w = inst.fn(hz(m), n, vel)
            if inst.cutoff:
                w = lowpass(w, inst.cutoff)
            self.cache[key] = w
        w = self.cache[key]
        p = inst.pan if pan is None else pan
        if inst.width:
            # a second, slightly detuned voice on the other side
            key2 = key + ("w",)
            if key2 not in self.cache:
                self.cache[key2] = inst.fn(hz(m) * (1 + 0.0015 * inst.width), n, vel)
            self.mix(w, self.at(beat), p - inst.width, inst.gain * vel * 0.7, inst.send)
            self.mix(self.cache[key2], self.at(beat), p + inst.width, inst.gain * vel * 0.7, inst.send)
        else:
            self.mix(w, self.at(beat), p, inst.gain * vel, inst.send)

    def chord(self, inst, beat, notes, dur, vel=0.7, spread=0.0):
        for k, m in enumerate(notes):
            self.note(inst, beat + k * spread, m, dur - k * spread, vel)

    def drum(self, name, beat, vel=0.9, pan=0.0, send=0.08):
        w = DRUMS[name](vel, self.rng)
        self.mix(w, self.at(beat), pan, 1.0, send)

    def render(self, reverb_s=2.0, reverb_decay=3.0, reverb_mix=0.35, delay_s=None, delay_fb=0.35, delay_mix=0.2, bright=0.5, master=0.9):
        L, R = self.L.copy(), self.R.copy()
        ir1 = reverb_ir(reverb_s, reverb_decay, np.random.default_rng(1), bright)
        ir2 = reverb_ir(reverb_s, reverb_decay, np.random.default_rng(2), bright)
        L += convolve(self.sendL, ir1) * reverb_mix
        R += convolve(self.sendR, ir2) * reverb_mix
        if delay_s:
            L += delay(self.sendL, delay_s, delay_fb) * delay_mix
            R += delay(self.sendR, delay_s * 1.5, delay_fb) * delay_mix
        # fold the tail (reverb, releases) back onto the start so the loop is seamless
        L[: self.tail] += L[self.n:]
        R[: self.tail] += R[self.n:]
        L, R = L[: self.n], R[: self.n]
        L, R = highpass(L, 28, 1), highpass(R, 28, 1)
        peak = max(np.abs(L).max(), np.abs(R).max(), 1e-6)
        L, R = soft(L / peak * 1.25) * master, soft(R / peak * 1.25) * master
        return np.stack([L, R], 1)


def write(name, stereo):
    wav = os.path.join(TMP, name + ".wav")
    with wave.open(wav, "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes((np.clip(stereo, -1, 1) * 32767).astype("<i2").tobytes())
    mp3 = os.path.join(OUT, f"music_{name}.mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-codec:a", "libmp3lame", "-b:a", "112k", "-joint_stereo", "1", mp3], check=True)
    os.remove(wav)
    print(f"  wrote audio/music_{name}.mp3 ({os.path.getsize(mp3) // 1024} KB, {len(stereo) / SR:.1f} s)")


# ------------------------------------------------------------------ musical helpers
def prog(bars_spec, key_root):
    """[(root offset in semitones, quality, bars), ...] -> list per bar of (root midi, quality)."""
    out = []
    for off, q, bars in bars_spec:
        out += [(key_root + off, q)] * bars
    return out


def scale_notes(root, scale, lo, hi):
    out = []
    for m in range(lo, hi + 1):
        if (m - root) % 12 in SCALES[scale]:
            out.append(m)
    return out


def play_melody(song, inst, start_beat, notes, vel=0.8, legato=0.95, pan=None):
    """notes: list of (midi or None for rest, beats)."""
    b = start_beat
    for m, d in notes:
        if m is not None:
            song.note(inst, b, m, d * legato, vel, pan)
        b += d


# ------------------------------------------------------------------ the tracks
def track_menu():
    # dreamy and inviting: F lydian colours over C, music-box arps, soft pads, brushed hats
    S = Song(92, 32, 101, swing=0.08)
    pad = Inst(i_pad, 0.8, 0, 0.5, send=0.5)
    box = Inst(i_box, 0.75, 0.25, 0, send=0.45)
    bell = Inst(i_bell, 0.5, -0.3, 0, send=0.5)
    bass = Inst(i_subbass, 0.8, 0, 0, send=0.05)
    flute = Inst(i_flute, 0.55, 0.1, 0, send=0.4)
    C = midi("C", 3)
    P = prog([(5, "maj7", 2), (7, "6", 2), (9, "m7", 2), (0, "add9", 2)], C) * 4
    arp_pat = [0, 1, 2, 3, 2, 1, 0, 2]
    for bar, (root, q) in enumerate(P):
        b0 = bar * 4
        notes = chord_notes(root + 12, q)
        S.chord(pad, b0, notes, 4.2, 0.55, 0.03)
        S.note(bass, b0, root - 12, 3.8, 0.7)
        S.note(bass, b0 + 2.5, root - 12, 1.2, 0.45)
        if bar >= 4:
            for k, p in enumerate(arp_pat):
                m = notes[p % len(notes)] + 12 + (12 if p == 3 else 0)
                S.note(box, b0 + k * 0.5, m, 0.6, 0.5 + 0.2 * (k % 2 == 0))
        if bar % 8 == 7:
            S.note(bell, b0 + 2, root + 24, 2.0, 0.6)
        if bar >= 8:
            S.drum("hat", b0 + 1, 0.35)
            S.drum("hat", b0 + 3, 0.3)
            S.drum("shaker", b0 + 2.5, 0.4)
            if bar % 2 == 1:
                S.drum("kick", b0, 0.45)
    # a gentle melody in the second half
    F, G, A, Bf, Cc, D, E = midi("F", 5), midi("G", 5), midi("A", 5), midi("B", 5), midi("C", 6), midi("D", 6), midi("E", 6)
    mel = [(A, 1.5), (Bf, 0.5), (Cc, 2), (G, 1), (A, 1), (F, 2), (E, 1.5), (D, 0.5), (E, 2), (None, 4), (Cc, 1), (D, 1), (E, 2), (D, 1), (Cc, 1), (A, 2), (G, 3), (None, 5)]
    play_melody(S, flute, 16 * 4, mel, 0.6)
    play_melody(S, flute, 24 * 4, mel, 0.5)
    write("menu", S.render(2.6, 2.2, 0.45, delay_s=S.spb * 0.75, delay_mix=0.18, bright=0.7, master=0.72))


def track_moon():
    # calm and wide: A aeolian, slow pads, music box, deep soft kick, celestial bells
    S = Song(84, 32, 202)
    pad = Inst(i_choir, 0.8, 0, 0.55, send=0.55)
    warm = Inst(i_warm, 0.5, 0, 0.3, send=0.4)
    box = Inst(i_box, 0.7, -0.2, 0, send=0.5)
    bell = Inst(i_bell, 0.45, 0.3, 0, send=0.6)
    bass = Inst(i_subbass, 0.75, 0, 0, send=0.0)
    A = midi("A", 2)
    P = prog([(0, "m9", 2), (8, "maj7", 2), (3, "add9", 2), (10, "sus2", 1), (10, "", 1)], A) * 4
    for bar, (root, q) in enumerate(P):
        b0 = bar * 4
        notes = chord_notes(root + 12, q)
        S.chord(pad, b0, notes, 4.3, 0.5, 0.05)
        S.note(bass, b0, root - 12, 4.0, 0.6)
        if bar >= 4 and bar % 2 == 0:
            S.chord(warm, b0 + 2, [n + 12 for n in notes[:3]], 2.0, 0.4, 0.02)
        if bar >= 8:
            pat = [0, 2, 1, 3] if bar % 2 else [2, 0, 3, 1]
            for k in range(8):
                p = pat[k % 4] % len(notes)
                m = notes[p] + 24
                if k in (3, 7):
                    continue
                S.note(box, b0 + k * 0.5, m, 0.7, 0.45 + 0.15 * (k % 4 == 0))
        if bar >= 12:
            S.drum("kick", b0, 0.5)
            S.drum("kick", b0 + 2.5, 0.35)
            S.drum("hat", b0 + 1, 0.22)
            S.drum("hat", b0 + 3, 0.22)
            S.drum("shaker", b0 + 3.5, 0.3)
        if bar % 4 == 2:
            S.note(bell, b0 + 1, root + 36, 3.0, 0.5)
    # a floating melody
    mel = [(midi("E", 5), 2), (midi("G", 5), 1), (midi("A", 5), 3), (midi("B", 5), 1), (midi("C", 6), 1), (midi("B", 5), 2), (midi("A", 5), 2), (None, 4),
           (midi("C", 6), 2), (midi("B", 5), 1), (midi("A", 5), 1), (midi("G", 5), 2), (midi("E", 5), 2), (midi("F", 5), 2), (midi("E", 5), 4), (None, 2)]
    play_melody(S, Inst(i_flute, 0.5, 0.15, 0, send=0.5), 16 * 4, mel, 0.55)
    write("moon", S.render(3.2, 1.6, 0.55, delay_s=S.spb, delay_mix=0.15, bright=0.6, master=0.72))


def track_asteroids():
    # adventurous: D dorian, driving bass and drums, pluck arps, a heroic lead
    S = Song(128, 32, 303)
    pad = Inst(i_pad, 0.6, 0, 0.5, send=0.35)
    pluck = Inst(i_pluck, 0.75, 0.2, 0, send=0.3)
    arp = Inst(i_arp, 0.55, -0.3, 0, send=0.3)
    bass = Inst(i_bass, 0.8, 0, 0, send=0.02)
    lead = Inst(i_lead, 0.6, 0.05, 0, send=0.35)
    brass = Inst(i_brass, 0.6, 0, 0.4, send=0.3)
    D = midi("D", 3)
    P = prog([(0, "m", 2), (3, "", 1), (10, "", 1), (0, "m", 2), (5, "", 1), (7, "", 1)], D) * 4
    for bar, (root, q) in enumerate(P):
        b0 = bar * 4
        notes = chord_notes(root + 12, q)
        # bass: driving eighths with an octave hop
        for k in range(8):
            m = root - 12 + (12 if k in (3, 7) else 0)
            S.note(bass, b0 + k * 0.5, m, 0.45, 0.75 if k % 2 == 0 else 0.55)
        S.chord(pad, b0, notes, 4.1, 0.45, 0.02)
        for k in range(16):
            if k % 2 == 0 or bar >= 8:
                p = [0, 2, 1, 2][k % 4]
                S.note(arp if bar % 2 else pluck, b0 + k * 0.25, notes[p % len(notes)] + 12 + (12 if k % 8 == 6 else 0), 0.3, 0.45 + 0.2 * (k % 4 == 0))
        # drums
        S.drum("kick", b0, 0.95)
        S.drum("kick", b0 + 1.5, 0.6)
        S.drum("kick", b0 + 2, 0.9)
        S.drum("snare", b0 + 1, 0.8)
        S.drum("snare", b0 + 3, 0.85)
        for k in range(8):
            S.drum("hat", b0 + k * 0.5, 0.5 if k % 2 == 0 else 0.3)
        if bar % 4 == 3:
            S.drum("ohat", b0 + 3.5, 0.5)
            S.drum("tom", b0 + 3.25, 0.6)
            S.drum("tomlo", b0 + 3.75, 0.6)
        if bar % 8 in (6, 7):
            S.chord(brass, b0, [n for n in notes], 2.0 if bar % 8 == 6 else 1.0, 0.6)
            if bar % 8 == 7:
                S.chord(brass, b0 + 2, [n + 2 if q == "m" else n for n in notes], 2.0, 0.7)
    # lead melody (16 bars), heroic
    d, e, f, g, a, b, c = (midi(x, 5) for x in ("D", "E", "F", "G", "A", "B", "C"))
    c6, d6 = midi("C", 6), midi("D", 6)
    mel = [(d, 0.5), (f, 0.5), (a, 1), (g, 0.5), (a, 1.5), (None, 0.5), (c6, 0.5), (a, 0.5), (g, 1), (f, 0.5), (e, 1.5), (None, 1),
           (f, 0.5), (g, 0.5), (a, 1), (d6, 1), (c6, 1), (a, 2), (None, 0.5), (g, 0.5), (f, 0.5), (e, 0.5), (d, 3), (None, 2),
           (a, 0.5), (a, 0.5), (c6, 1), (d6, 1.5), (c6, 0.5), (a, 1.5), (None, 0.5), (g, 0.5), (a, 0.5), (b, 1), (a, 0.5), (g, 1.5), (None, 1),
           (f, 0.5), (e, 0.5), (d, 1), (f, 1), (a, 1), (d6, 2.5), (None, 0.5), (c6, 0.5), (a, 0.5), (g, 0.5), (e, 0.5), (d, 3), (None, 2)]
    play_melody(S, lead, 16 * 4, mel, 0.7, 0.9)
    write("asteroids", S.render(1.6, 3.5, 0.3, delay_s=S.spb * 0.75, delay_fb=0.3, delay_mix=0.22, bright=0.6, master=0.78))


def track_blackhole():
    # mysterious and deep: C minor with harmonic colours, drones, slow arps, distant toms, rising swells
    S = Song(100, 32, 404)
    drone = Inst(i_drone, 0.9, 0, 0.6, send=0.5)
    pad = Inst(i_choir, 0.55, 0, 0.5, send=0.6)
    arp = Inst(i_arp, 0.5, 0.25, 0, send=0.5)
    bell = Inst(i_bell, 0.4, -0.3, 0, send=0.6)
    organ = Inst(i_organ, 0.35, 0, 0.3, send=0.5)
    bass = Inst(i_subbass, 0.8, 0, 0, send=0.0)
    Cm = midi("C", 2)
    P = prog([(0, "m", 2), (8, "", 2), (5, "m", 2), (7, "", 1), (7, "7", 1)], Cm) * 4
    for bar, (root, q) in enumerate(P):
        b0 = bar * 4
        notes = chord_notes(root + 24, q)
        S.note(drone, b0, root, 4.4, 0.6)
        S.note(bass, b0, root, 4.0, 0.5)
        S.chord(pad, b0, notes, 4.3, 0.45, 0.05)
        if bar >= 4:
            pat = [0, 2, 1, 2, 0, 1, 2, 1]
            for k in range(8):
                if bar % 4 == 3 and k > 5:
                    continue
                m = notes[pat[k] % len(notes)] + 12
                S.note(arp, b0 + k * 0.5, m, 0.55, 0.4 + 0.15 * (k % 2 == 0))
        if bar >= 8 and bar % 2 == 0:
            S.chord(organ, b0 + 2, [n - 12 for n in notes], 2.0, 0.35, 0.01)
        if bar >= 12:
            S.drum("kick", b0, 0.6)
            S.drum("kick", b0 + 2.75, 0.4)
            S.drum("perc", b0 + 1.5, 0.35, 0.3)
            S.drum("perc", b0 + 3.5, 0.3, -0.3)
            S.drum("hat", b0 + 1, 0.2)
            S.drum("hat", b0 + 3, 0.2)
            if bar % 4 == 3:
                S.drum("tomlo", b0 + 3, 0.6, -0.2)
                S.drum("tom", b0 + 3.5, 0.6, 0.2)
        if bar % 8 == 4:
            S.note(bell, b0, root + 36, 4.0, 0.45)
    # an eerie theme
    c, d, ef, f, g, af, b = (midi(x, 5) for x in ("C", "D", "Eb", "F", "G", "Ab", "B"))
    mel = [(g, 2), (af, 1), (g, 1), (ef, 2), (c, 2), (None, 2), (d, 1), (ef, 1), (f, 2), (ef, 1), (d, 1), (c, 2), (b - 12, 2), (None, 4),
           (c, 1), (ef, 1), (g, 2), (af, 2), (g, 2), (f, 1), (ef, 1), (d, 2), (None, 2), (ef, 1), (d, 1), (c, 4), (None, 4)]
    play_melody(S, Inst(i_flute, 0.45, -0.1, 0, send=0.6), 16 * 4, mel, 0.5, 0.95)
    write("blackhole", S.render(4.0, 1.3, 0.6, delay_s=S.spb * 1.5, delay_fb=0.4, delay_mix=0.2, bright=0.35, master=0.75))


def track_sun():
    # hot and energetic: C mixolydian, brass stabs, latin percussion, bright lead
    S = Song(136, 32, 505, swing=0.0)
    brass = Inst(i_brass, 0.7, 0, 0.4, send=0.3)
    pluck = Inst(i_pluck, 0.6, -0.25, 0, send=0.25)
    organ = Inst(i_organ, 0.45, 0.25, 0, send=0.3)
    bass = Inst(i_bass, 0.85, 0, 0, send=0.02)
    lead = Inst(i_lead, 0.6, 0.1, 0, send=0.3)
    pad = Inst(i_pad, 0.4, 0, 0.5, send=0.35)
    C = midi("C", 3)
    P = prog([(0, "", 2), (10, "", 1), (5, "", 1), (0, "", 2), (7, "7", 1), (10, "", 1)], C) * 4
    for bar, (root, q) in enumerate(P):
        b0 = bar * 4
        notes = chord_notes(root + 12, q)
        # bass: syncopated
        for beat, m, v in ((0, 0, 0.8), (0.75, 0, 0.55), (1.5, 7, 0.65), (2.5, 0, 0.7), (3, 12, 0.5), (3.5, 10 if q == "7" else 7, 0.55)):
            S.note(bass, b0 + beat, root - 12 + m, 0.45, v)
        S.chord(pad, b0, notes, 4.1, 0.4, 0.02)
        # brass stabs
        for beat in (0, 1.5, 3) if bar % 2 == 0 else (0.5, 2, 3.5):
            S.chord(brass, b0 + beat, notes, 0.45, 0.75, 0.0)
        if bar >= 8:
            for k in range(8):
                S.note(pluck, b0 + k * 0.5, notes[[0, 1, 2, 1][k % 4] % len(notes)] + 24, 0.35, 0.45 + 0.2 * (k % 2 == 0))
        if bar % 4 == 3:
            S.chord(organ, b0 + 2, [n + 12 for n in notes], 2.0, 0.5, 0.0)
        # drums: four on the floor with latin percussion
        for k in range(4):
            S.drum("kick", b0 + k, 0.9)
        S.drum("clap", b0 + 1, 0.7)
        S.drum("clap", b0 + 3, 0.75)
        for k in range(8):
            S.drum("hat", b0 + k * 0.5 + 0.25, 0.35)
        for k in (0, 0.75, 1.5, 2.25, 3, 3.5):
            S.drum("shaker", b0 + k, 0.4)
        for k, p in ((0.5, 0.4), (1.25, -0.4), (2.75, 0.4), (3.25, -0.4)):
            S.drum("perc", b0 + k, 0.45, p)
        if bar % 8 == 7:
            S.drum("ohat", b0 + 3.5, 0.6)
            S.drum("tom", b0 + 2.5, 0.6, -0.3)
            S.drum("tom", b0 + 3, 0.6, 0.3)
            S.drum("tomlo", b0 + 3.5, 0.7)
    c, d, e, f, g, a, bf = (midi(x, 5) for x in ("C", "D", "E", "F", "G", "A", "Bb"))
    c6, d6, e6 = midi("C", 6), midi("D", 6), midi("E", 6)
    mel = [(g, 0.5), (g, 0.5), (a, 0.5), (c6, 1), (bf, 0.5), (a, 1), (None, 1), (e, 0.5), (g, 0.5), (a, 0.5), (g, 1), (e, 0.5), (d, 1), (None, 1),
           (c, 0.5), (e, 0.5), (g, 0.5), (c6, 1), (d6, 0.5), (e6, 1), (None, 1), (d6, 0.5), (c6, 0.5), (bf, 0.5), (a, 1), (g, 0.5), (f, 1), (None, 1),
           (e, 0.5), (f, 0.5), (g, 0.5), (a, 1), (g, 0.5), (e, 1), (None, 1), (c6, 0.5), (bf, 0.5), (a, 0.5), (g, 1), (a, 0.5), (bf, 1), (None, 1),
           (c6, 0.5), (c6, 0.5), (d6, 0.5), (e6, 1.5), (d6, 0.5), (c6, 1), (None, 0.5), (bf, 0.5), (a, 0.5), (g, 0.5), (e, 0.5), (c, 2.5), (None, 1)]
    play_melody(S, lead, 16 * 4, mel, 0.7, 0.9)
    write("sun", S.render(1.4, 4.0, 0.28, delay_s=S.spb * 0.5, delay_fb=0.25, delay_mix=0.15, bright=0.7, master=0.78))


def track_quiz():
    # tense but playful: E minor, ticking hats, pulsing bass, suspense pads, a question-mark motif
    S = Song(120, 32, 606)
    pad = Inst(i_pad, 0.55, 0, 0.5, send=0.4)
    bass = Inst(i_bass, 0.8, 0, 0, send=0.02)
    arp = Inst(i_arp, 0.5, -0.2, 0, send=0.35)
    bell = Inst(i_bell, 0.45, 0.25, 0, send=0.45)
    organ = Inst(i_organ, 0.35, 0.1, 0.3, send=0.35)
    E = midi("E", 2)
    P = prog([(0, "m", 2), (8, "maj7", 1), (10, "", 1), (0, "m", 2), (5, "m", 1), (7, "7", 1)], E) * 4
    for bar, (root, q) in enumerate(P):
        b0 = bar * 4
        notes = chord_notes(root + 24, q)
        for k in range(8):
            S.note(bass, b0 + k * 0.5, root + (12 if k == 7 else 0), 0.4, 0.7 if k % 2 == 0 else 0.5)
        S.chord(pad, b0, notes, 4.1, 0.45, 0.02)
        for k in range(16):
            if k % 4 in (0, 1, 3):
                S.note(arp, b0 + k * 0.25, notes[[0, 2, 1, 2][k % 4] % len(notes)] + 12, 0.28, 0.4 + 0.2 * (k % 4 == 0))
        if bar >= 8 and bar % 2 == 1:
            S.chord(organ, b0 + 2, notes, 2.0, 0.4)
        # the clock
        for k in range(8):
            S.drum("hat", b0 + k * 0.5, 0.45 if k % 2 == 0 else 0.25)
        S.drum("perc", b0 + 1, 0.5, 0.3)
        S.drum("perc", b0 + 3, 0.5, -0.3)
        S.drum("kick", b0, 0.75)
        S.drum("kick", b0 + 2.5, 0.55)
        S.drum("snare", b0 + 3, 0.5) if bar >= 16 else None
        if bar % 4 == 3:
            S.note(bell, b0 + 3, root + 36 + (3 if q == "m" else 4), 1.0, 0.5)
            S.note(bell, b0 + 3.5, root + 36 + 7, 1.0, 0.45)
    e, fs, g, a, b, c, d = (midi(x, 5) for x in ("E", "F#", "G", "A", "B", "C", "D"))
    mel = [(b, 0.5), (g, 0.5), (a, 1), (None, 2), (b, 0.5), (c + 12 - 12, 0.5), (b, 1), (None, 2), (g, 0.5), (a, 0.5), (b, 1), (a, 0.5), (g, 0.5), (fs, 1), (None, 1), (e, 2), (None, 2)]
    play_melody(S, Inst(i_flute, 0.45, 0, 0, send=0.4), 16 * 4, mel, 0.5)
    play_melody(S, Inst(i_flute, 0.45, 0, 0, send=0.4), 24 * 4, mel, 0.55)
    write("quiz", S.render(1.8, 3.0, 0.3, delay_s=S.spb * 0.75, delay_fb=0.3, delay_mix=0.18, bright=0.55, master=0.77))


def track_finale():
    # triumphant: C major fanfare, brass, bells, big drums (a short loop for the results and the final ranking)
    S = Song(120, 16, 707)
    brass = Inst(i_brass, 0.75, 0, 0.45, send=0.4)
    bell = Inst(i_bell, 0.55, 0.2, 0, send=0.5)
    pad = Inst(i_choir, 0.5, 0, 0.5, send=0.5)
    bass = Inst(i_bass, 0.8, 0, 0, send=0.02)
    pluck = Inst(i_pluck, 0.55, -0.2, 0, send=0.3)
    C = midi("C", 3)
    P = prog([(0, "", 1), (7, "", 1), (9, "m", 1), (5, "", 1), (0, "", 1), (7, "", 1), (5, "", 1), (7, "7", 1)], C) * 2
    for bar, (root, q) in enumerate(P):
        b0 = bar * 4
        notes = chord_notes(root + 12, q)
        S.chord(pad, b0, notes, 4.1, 0.5, 0.02)
        for beat, m in ((0, 0), (1, 0), (2, 7), (3, 0)):
            S.note(bass, b0 + beat, root - 12 + m, 0.8, 0.75)
        S.chord(brass, b0, notes, 1.4, 0.75, 0.0)
        S.chord(brass, b0 + 2, [n + (2 if bar % 2 else 0) for n in notes], 1.0, 0.65, 0.0)
        S.chord(brass, b0 + 3, notes, 0.8, 0.7, 0.0)
        for k in range(8):
            S.note(pluck, b0 + k * 0.5, notes[[0, 1, 2, 1][k % 4] % len(notes)] + 24, 0.35, 0.45)
        S.drum("kick", b0, 0.95)
        S.drum("kick", b0 + 2, 0.9)
        S.drum("snare", b0 + 1, 0.85)
        S.drum("snare", b0 + 3, 0.9)
        for k in range(8):
            S.drum("hat", b0 + k * 0.5, 0.4)
        if bar % 8 == 7:
            S.drum("tom", b0 + 3, 0.7, -0.3)
            S.drum("tomlo", b0 + 3.5, 0.8, 0.3)
            S.drum("ohat", b0 + 3.5, 0.6)
    c, e, g = midi("C", 5), midi("E", 5), midi("G", 5)
    c6, d6, e6, g6 = midi("C", 6), midi("D", 6), midi("E", 6), midi("G", 6)
    fan = [(c, 0.5), (e, 0.5), (g, 0.5), (c6, 1.5), (None, 1), (g, 0.5), (c6, 0.5), (e6, 2), (None, 1), (d6, 0.5), (c6, 0.5), (d6, 0.5), (e6, 0.5), (g6, 2), (None, 1),
           (e6, 0.5), (d6, 0.5), (c6, 1), (g, 1), (c6, 3), (None, 2), (g, 0.5), (c6, 0.5), (e6, 0.5), (g6, 2.5), (None, 2), (e6, 1), (d6, 1), (c6, 2), (None, 2)]
    play_melody(S, bell, 0, fan, 0.7)
    play_melody(S, bell, 32, fan, 0.75)
    write("finale", S.render(2.2, 2.5, 0.4, delay_s=S.spb * 0.5, delay_mix=0.15, bright=0.7, master=0.78))


TRACKS = {"menu": track_menu, "moon": track_moon, "asteroids": track_asteroids, "blackhole": track_blackhole, "sun": track_sun, "quiz": track_quiz, "finale": track_finale}

if __name__ == "__main__":
    only = sys.argv[1:]
    for name, fn in TRACKS.items():
        if only and name not in only:
            continue
        print("composing", name)
        fn()
