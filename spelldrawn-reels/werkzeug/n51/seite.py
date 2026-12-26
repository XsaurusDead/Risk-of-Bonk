# seite.py: Übersichtsseite bauen. Vorschauen aller fertigen Fassungen (out/<nr>_<p>.mp4) in seite/v, Daten aus texte.py und plan.py
import json, os, re, subprocess
from texte import R, text
from plan import A
HEUTE = [('y', 's03', '16:26'), ('i', 's01', '16:30'), ('t', 's02', '16:49'), ('i', 's02', '18:30'), ('y', 's01', '18:50'), ('t', 's03', '19:10'), ('y', 's02', '20:45'), ('i', 's03', '21:00'), ('t', 's01', '21:20')]
P = [dict(tag='2026-12-26', p=p, nr=n, zeit=z) for p, n, z in HEUTE] + A
neu = 0
for nr in sorted(R):
    for p in 'ity':
        q, z = f'out/{nr}_{p}.mp4', f'seite/v/{nr}_{p}'
        if os.path.exists(q) and (not os.path.exists(z + '.mp4') or os.path.getmtime(z + '.mp4') < os.path.getmtime(q)):
            if not os.path.exists(f'out/{nr}_{p}_cover.jpg') or subprocess.run(['ffprobe', '-v', 'error', q]).returncode: continue
            subprocess.run(['nice', 'ffmpeg', '-v', 'error', '-y', '-i', q, '-vf', 'scale=360:640', '-c:v', 'libx264', '-crf', '33', '-preset', 'fast', '-threads', '2', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', z + '.mp4'], check=True)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'out/{nr}_{p}_cover.jpg', '-vf', 'scale=360:-1', '-q:v', '4', z + '.jpg'], check=True); neu += 1
X = {}
for p, g in zip('ity', ('g1', 'g3', 'g5')):
    X[g] = []
    for a in sorted((a for a in P if a['p'] == p), key=lambda a: a['tag'] + a['zeit']):
        nr = a['nr']; r = R[nr]; f = os.path.exists(f'seite/v/{nr}_{p}.mp4'); X[g].append(dict(t=r['titel'] if p == 'i' else r[p][0], w=f"{a['tag']}T{a['zeit']}:00", c=text(nr, p)[0], **(dict(b=f'v/{nr}_{p}.jpg', v=f'v/{nr}_{p}.mp4') if f else {})))
H = open('../n50/seite/index.html').read(); i = H.index('<script>{const X=') + len('<script>{const X='); e = H.index(',$=i=>document'); H = H[:i] + json.dumps(X, ensure_ascii=False).replace('</', '<\\/') + H[e:]
S = lambda i, k, h, t, g: f'<section id="{i}"{k}><h2>{h}</h2><p>{t}</p><div class="g" id="{g}"></div></section>'
m = '<main>\n' + S('ig', '', '50 Reels, vier am Tag', 'Am 26. Dezember drei, ab dem 27. Dezember vier am Tag. Zur gleichen Zeit läuft auf jeder Plattform ein anderes Video.', 'g1') + '\n' + S('tt', ' hidden', '50 Videos, vier am Tag', 'Eigene Fassung für TikTok: weiße Untertitel, eigener Einstieg, Frage am Ende.', 'g3') + '\n' + S('yt', ' hidden', '50 Shorts, vier am Tag', 'Eigene Fassung für YouTube: große Schrift mit Umriss, Schleife ohne Ende, Aufruf zum Liken oder Abonnieren.', 'g5') + '\n</main>'
H = re.sub(r'<main>.*?</main>', lambda _: m, H, flags=re.S)
H = re.sub(r'content="Posting-Kalender[^"]*"', 'content="Posting-Kalender für das VR-Magie-Spiel Spelldrawn auf Instagram, TikTok und YouTube: 50 neue Reels in je drei Fassungen mit Termin, Titel, Text und Hashtags. Weinrote Seite mit korallenrotem Kopf. Auch: posting plan, content calendar, YouTube Shorts schedule, reel preview."', H)
H = H.replace('const B=r=>`<img loading="lazy" src="${r.b}" alt="">`;', 'const B=r=>r.b?`<img loading="lazy" src="${r.b}" alt="">`:`<em>wird gerade gedreht</em>`;').replace('data-i="${i}"><span>', 'data-i="${i}"${r.v?"":" disabled"}><span>')
H = H.replace('</style>', '.k em{display:grid;place-items:center;height:100%;padding:12px;text-align:center;font-style:normal;color:var(--leise)}.k[disabled]{cursor:default}\n</style>').replace("zeig=i=>{I=(i+L.length)%L.length;const r=L[I];", "zeig=(i,d=1)=>{I=(i+L.length)%L.length;if(!L[I].v)return zeig(I+d,d);const r=L[I];").replace("zeig(I-1)", "zeig(I-1,-1)")
open('seite/index.html', 'w').write(H); print('neu', neu, '| fertig', {g: sum('v' in r for r in X[g]) for g in X}, len(H))
