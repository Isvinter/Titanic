"""poke.py: fittings of Data/level.json that stick out through the shell plating (all decks below A) -> list with places"""
import sys, json, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import numpy as np, catalog
from gen_mesh import half
from meshlib import rotz
ROOT = pathlib.Path(__file__).resolve().parent.parent; L = json.loads((ROOT/'Data/level.json').read_text()); R = [r for r in L['rooms'] if not (r['out'] and r['open'])]; q = np.random.default_rng(1); bad = collections.defaultdict(list); n = 0
for name, p in L['props'].items():
    if name not in catalog.LIB: continue
    at = [t for t in p['at'] if abs(t[1]) > 1.5 and t[2] < 25 and any(r['x0']-.3 <= t[0] <= r['x1']+.3 and r['y0']-.5 <= t[1] <= r['y1']+.5 and r['z']-.5 <= t[2] <= r['z']+r['h']+.3 for r in R)]
    if not at: continue
    V = catalog.LIB[name][0]().arrays()[0].reshape(-1, 3); V = np.unique(V.round(2), axis=0); ext = np.abs(V[:, :2]).max(); V = V if len(V) < 2500 else np.concatenate([V[q.choice(len(V), 2500, False)], V[[*V.argmin(0), *V.argmax(0)]]])
    for t in at:
        n += 1
        if abs(t[1])+1.5*ext < float(half(t[0], t[2])): continue
        W = V@rotz(np.radians(t[3] if len(t) > 3 else 0)).T+np.array(t[:3]); o = np.abs(W[:, 1])-half(W[:, 0], W[:, 2]); k = int(o.argmax())
        if o[k] > .01: bad[name].append((round(float(o[k]), 2), [round(float(v), 1) for v in W[k]], t[:4]))
print(n, 'fittings below A deck checked,', sum(map(len, bad.values())), 'stick out through the plating')
for k, v in sorted(bad.items(), key=lambda e: -max(b[0] for b in e[1])): v.sort(key=lambda b: -b[0]); print(f'{k:16s}{len(v):4d}  worst {v[0][0]:.2f} m at {v[0][1]}')
