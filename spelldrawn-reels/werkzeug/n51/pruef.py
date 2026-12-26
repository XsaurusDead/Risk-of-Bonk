# pruef.py <nr...>: prüft fertige Reels: Größe, Maße, Lichtblitze (WCAG, höchstens 3 je Sekunde), dunkle Strecken, Ton (Lautheit, Spitze, Lücken, Ende)
import sys, subprocess, numpy as np, os, json
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + '/musik']
from beat import lufs, SR
O = os.path.dirname(os.path.abspath(__file__)) + '/out/'; w, h = 90, 160
for nr in sys.argv[1:]:
    p = f'{O}{nr}.mp4'; F = []; i = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', p], capture_output=True, text=True).stdout); v = [s for s in i['streams'] if s['codec_type'] == 'video'][0]; mb = int(i['format']['size']) / 1e6; d = float(v['duration'])
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', f'scale={w}:{h}', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout, np.uint8).reshape(-1, h, w, 3) / 255.; L = np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4) @ np.array([.2126, .7152, .0722])
    # Wechsel: Extremwerte je Bildpunkt verfolgen
    lo = hi = L[0].copy(); ri = np.zeros_like(lo); ex = L[0].copy(); T = np.zeros(len(L)); 
    for k in range(1, len(L)):
        a = L[k]; auf = (a - ex >= .1) & (ex < .8) & (ri <= 0); ab = (ex - a >= .1) & (a < .8) & (ri >= 0); T[k] = max(auf.mean(), 0) - 0; T[k] = np.maximum(auf.mean(), ab.mean()); ri = np.where(auf, 1, np.where(ab, -1, ri)); ex = np.where(auf | ab, a, np.where(ri > 0, np.maximum(ex, a), np.where(ri < 0, np.minimum(ex, a), ex)))
    W = [int((T[k:k + 30] >= .25).sum()) for k in range(max(1, len(T) - 29))]; bl = max(W) / 2; wo = int(np.argmax(W)) / 30
    m = L.mean((1, 2)); du = m < .012; lauf = 0; mx = (0, 0)
    for k, q in enumerate(du): lauf = lauf + 1 if q else 0; mx = max(mx, (lauf, k))
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).T; n = int(.1 * SR); r = np.array([np.sqrt((a[:, j:j + n] ** 2).mean()) for j in range(0, a.shape[1] - n, n)]); db = 20 * np.log10(r + 1e-9); still = [round(j * .1, 1) for j in range(1, len(db) - 4) if db[j] < -38]
    s = []; s += [f'{mb:.1f} MB ZU GROSS'] if mb >= 19.8 else []; s += [f'BLITZE {bl:.1f}/s bei {wo:.1f}s'] if bl > 3 else []; s += [f'DUNKEL {mx[0] / 30:.1f}s bis {mx[1] / 30:.1f}s'] if mx[0] > 20 else []; s += [f'STILL {still[:6]}'] if still else []; s += [f'SPITZE'] if np.abs(a).max() > .999 else []; s += ['MASS'] if (v['width'], v['height']) != (1080, 1920) else []; s += [f'Bild 0 dunkel {m[0]:.3f}'] if m[0] < .01 else []
    e = db[-4:]; s += ['ENDE hart'] if e[-1] > -24 else []
    print(f"{nr}: {d:.1f}s {mb:.1f}MB Blitze {bl:.1f}/s Ton {lufs(a.astype(float)):.1f} LUFS Spitze {20 * np.log10(np.abs(a).max()):.1f} Ende {e[-1]:.0f} dB | {'; '.join(s) or 'gut'}")
