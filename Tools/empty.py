#!/usr/bin/env python3
"""empty.py: rooms with little in them (share of floor covered by furniture), largest first."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT/'Tools')); import props, exterior, details, details2, details3, details4, details5, details6, machines
LIB = {**props.LIB, **exterior.LIB, **details.LIB, **details2.LIB, **details3.LIB, **details4.LIB, **details5.LIB, **details6.LIB, **machines.LIB}; L = json.loads((ROOT/'Data/level.json').read_text()); SKIP = {'casing', 'roof', 'hatch', 'machinery_void', 'deck', 'well_deck', 'corr', 'firemens_tunnel', 'promenade2', 'scotland_road'}; out = []
P = [(n, *a[:3], LIB[n][3][0]*LIB[n][3][1]) for n, p in L['props'].items() if LIB[n][4] for a in p['at']]
for r in L['rooms']:
    A = (r['x1']-r['x0'])*(r['y1']-r['y0'])
    if r['type'] in SKIP or A < 12: continue
    q = [p for p in P if r['x0'] <= p[1] <= r['x1'] and r['y0'] <= p[2] <= r['y1'] and -.5 < p[3]-r['z'] < 1.5]; c = sum(p[4] for p in q)/A
    if c < .12: out.append((A, r['deck'], r['type'], r['id'] if 'id' in r else L['rooms'].index(r), round(c, 3), len(q)))
for A, *t in sorted(out, reverse=True)[:45]: print(f'{A:6.0f} m2', *t)
print(len(out), 'rooms below 12 %')
