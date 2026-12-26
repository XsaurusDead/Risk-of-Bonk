# stille.py <rXX…>: findet leise Stellen (< -38 dB) im fertigen Ton, bevor das Bild gerechnet wird
import sys, wave, numpy as np
for r in sys.argv[1:]:
    w = wave.open(f'out/{r}.wav'); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).T / 32768.; n = 4800
    db = [20 * np.log10(np.sqrt((a[:, j:j + n] ** 2).mean()) + 1e-9) for j in range(0, a.shape[1] - n, n)]
    print(r, round(a.shape[1] / 48000, 1), 's leise bei', [round(j * .1, 1) for j in range(1, len(db) - 4) if db[j] < -37.5] or 'nichts')
