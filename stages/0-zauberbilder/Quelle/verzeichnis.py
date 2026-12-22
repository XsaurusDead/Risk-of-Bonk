"""Schreibt $BAU/bau.json für doku.py aus den Ergebnissen von bauen.py (Dreiecke je Fassung, Maße)."""
import os, json, pickle
from bauen import MOD, BAU
B = {}
for n in MOD:
    z = pickle.load(open(f'{BAU}/{n}.pkl', 'rb'))[2]; v = json.load(open(f'{BAU}/{n}.voll.json')); B[n] = dict(tri=dict(voll=v['voll'], pc=z['pc'], q=z['q']), arten=['starr', 'leuchten', 'funken'], min=v['min'], max=v['max'])
json.dump(B, open(f'{BAU}/bau.json', 'w'), indent=1); print(len(B), 'Bilder', {n: b['tri'] for n, b in B.items()})
