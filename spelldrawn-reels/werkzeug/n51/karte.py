# karte.py <commit> <nr> <i|t|y> <JJJJ-MM-TTTHH:MM:SS>: Metricool-Daten eines Posts ausgeben
import sys, json; from texte import R, K, text
c, nr, p, wann = sys.argv[1:5]; r = R[nr]; u = f"https://raw.githubusercontent.com/XsaurusDead/Risk-of-Bonk/{c}/spelldrawn-reels/posts/{nr}_{r['name']}"; pl = dict(i='instagram', t='tiktok', y='youtube')[p]; tx, h = text(nr, p)
d = {"autoPublish": True, "draft": False, "descendants": [], "firstCommentText": "", "hasNotReadNotes": False, "media": [u + f'_{pl}.mp4'], "mediaAltText": [], "publicationDate": {"dateTime": wann, "timezone": "Europe/Berlin"}, "shortener": False, "text": tx}
if p == 'i': d |= {"providers": [{"network": "instagram"}], "videoThumbnailUrl": u + '_cover.jpg', "instagramData": {"type": "REEL", "showReelOnFeed": True}}
if p == 't': d |= {"providers": [{"network": "tiktok"}], "tiktokData": {"privacyOption": "PUBLIC_TO_EVERYONE", "commercialContentOwnBrand": True, "title": r['t'][0]}}
if p == 'y': d |= {"firstCommentText": K.get(nr, ''), "providers": [{"network": "youtube"}], "youtubeData": {"title": r['y'][0], "type": "short", "privacy": "public", "tags": h, "category": "GAMING", "madeForKids": False, "isAiGeneratedContent": False}}
print(wann + '+01:00'); print(json.dumps(d, ensure_ascii=False))
