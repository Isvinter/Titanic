#!/usr/bin/env python3
"""reach.py <explore.txt> [map.png]: which rooms can be reached on foot, where one can fall. Input: Tools/shots.sh build/none.txt -explore=$PWD/build/explore.txt"""
import collections, json, sys
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parent.parent/'Data'; R = json.load(open(D/'level.json'))['rooms']; T = [l.split() for l in open(sys.argv[1])]
C = np.array([list(map(float, t[1:])) for t in T if t[0] == 'c']); F = [list(map(float, t[1:])) for t in T if t[0] == 'f']; SOLID = {'casing', 'roof', 'hatch', 'machinery_void'}
def cells(r): return ((C[:, 0] > r['x0']) & (C[:, 0] < r['x1']) & (C[:, 1] > r['y0']) & (C[:, 1] < r['y1']) & (abs(C[:, 2]-r['z']) < .9)).sum()
miss = collections.defaultdict(list); n = 0
for r in R:
    if r['type'] in SOLID: continue
    n += 1; r['n'] = int(cells(r)); a = (r['x1']-r['x0'])*(r['y1']-r['y0'])/.0225
    if r['n'] < min(25, .1*a): miss[r['deck'], r['type']].append(r)
print(f'{n-sum(map(len, miss.values()))} of {n} rooms reached on foot')
for (d, t), v in sorted(miss.items(), key=lambda k: -len(k[1])): print(f'  {d:4s} {t:24s} {len(v):3d}  ', [(r['id'], round((r['x0']+r['x1'])/2, 1), round((r['y0']+r['y1'])/2, 1), r['n']) for r in v[:7]])
print('places to fall from (deeper than 1 m):'); G = collections.Counter(); W = {}
for x, y, z, d in F:
    if d < 1: continue
    r = min((q for q in R if q['x0']-.3 <= x <= q['x1']+.3 and q['y0']-.3 <= y <= q['y1']+.3), key=lambda q: abs(q['z']-z), default=None); k = (r['deck'], r['type'], round(x/3)*3, round(y/3)*3) if r else ('?', '?', round(x/3)*3, round(y/3)*3); G[k] += 1; W[k] = max(W.get(k, 0), d)
for k, v in G.most_common(60): print('  ', *k, 'n', v, 'depth', round(W[k], 1))
if len(sys.argv) > 2:
    from PIL import Image, ImageDraw
    O = ['BOAT', 'A', 'B', 'C', 'D', 'E', 'F', 'G', 'O', 'TT']; s = 9; H = 30*s; I = Image.new('RGB', (272*s, H*len(O)), (12, 14, 20)); d = ImageDraw.Draw(I)
    for k, o in enumerate(O):
        q = [r for r in R if r['deck'] == o]; X = lambda x: (136-x)*s; Y = lambda y: H*k+(15+y)*s
        for r in q: d.rectangle([X(r['x1']), Y(r['y0']), X(r['x0']), Y(r['y1'])], fill=(60, 60, 66) if r['type'] in SOLID else (150, 40, 40))
        z = np.interp(C[:, 0], *zip(*sorted({round((r['x0']+r['x1'])/2, 1): r['z'] for r in q}.items())))
        for x, y in C[(abs(C[:, 2]-z) < .9), :2]: d.point((X(x), Y(y)), (90, 200, 120)); d.point((X(x)+1, Y(y)), (90, 200, 120))
        for r in q: d.rectangle([X(r['x1']), Y(r['y0']), X(r['x0']), Y(r['y1'])], outline=(230, 230, 230))
        for x, y, zz, dd in F:
            if dd > 1 and abs(zz-np.interp(x, *zip(*sorted({round((r['x0']+r['x1'])/2, 1): r['z'] for r in q}.items())))) < .9: d.rectangle([X(x)-2, Y(y)-2, X(x)+2, Y(y)+2], fill=(255, 200, 0))
        d.text((6, H*k+6), o, (255, 255, 0))
    I.save(sys.argv[2])
