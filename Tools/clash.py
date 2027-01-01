"""clash.py [min share]: fittings of Data/level.json that stand inside one another -> pairs of kinds with count and worst place. Surfaces are sampled and compared in 4 cm cells; the share is that of the smaller piece.
The lowest 6 cm of a piece do not count, as it rests there on something; flat things only count against one another."""
import sys, json, pathlib, collections, multiprocessing as mp, concurrent.futures as cf, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import catalog
D = json.load(open(pathlib.Path(__file__).resolve().parent.parent/'Data/level.json')); MIN = float(sys.argv[1]) if len(sys.argv) > 1 else .12; C = .04; P = D['props']
PARTS = [{'boiler', 'furnace_fire', 'uptake', 'boiler1', 'furnace_fire1'}, {'shaft', 'shaft_rot'}, {'pool', 'pool_water'}, {'courtfloor', 'courtlines'}]      # several meshes making up one thing
def sample(n):                                                         # points spread over the surface, two or more per cell
    T = catalog.LIB[n][0]().arrays()[0]; a = np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1)/2; q = np.random.default_rng(1); k = int(min(60000, max(200, a.sum()/(C*C)*3))); i = q.choice(len(T), k, p=a/a.sum()); u, v = q.random((2, k)); f = u+v > 1; u[f], v[f] = 1-u[f], 1-v[f]
    return n, (T[i, 0]+(T[i, 1]-T[i, 0])*u[:, None]+(T[i, 2]-T[i, 0])*v[:, None]).astype(np.float32)
def flat(n): z = PTS[n][:, 2]; return float(z.max()-z.min()) < .085
def room(j):                                                           # all pieces of one block of the ship
    I = [x for x in GROUP[j]]; cells = {}; key = collections.defaultdict(list); N = len(I)
    for m, (n, t) in enumerate(I):
        r = np.radians(t[3] if len(t) > 3 else 0); S = PTS[n]; S = S if flat(n) else S[S[:, 2] > S[:, 2].min()+.06]; X = np.stack([S[:, 0]*np.cos(r)-S[:, 1]*np.sin(r)+t[0], S[:, 0]*np.sin(r)+S[:, 1]*np.cos(r)+t[1], S[:, 2]+t[2]], 1); V = np.unique(np.floor(X/C).astype(np.int64)@np.array([1, 1 << 20, 1 << 40])); cells[m] = V
    if N < 2: return []
    A = np.concatenate([cells[m] for m in range(N)]); W = np.concatenate([np.full(len(cells[m]), m) for m in range(N)]); o = np.argsort(A, kind='stable'); A, W = A[o], W[o]; cnt = collections.Counter(); s = np.flatnonzero(np.r_[True, A[1:] != A[:-1], True])
    for a, b in zip(s[:-1], s[1:]):
        if 1 < b-a < 12: w = W[a:b]; [cnt.update([(int(w[x]), int(w[y]))]) for x in range(len(w)) for y in range(x+1, len(w))]
    out = []
    for (a, b), c in cnt.items():
        na, nb = I[a][0], I[b][0]; k = min(len(cells[a]), len(cells[b]))
        if c/k >= MIN and c > 6 and flat(na) == flat(nb) and not any(na in g and nb in g for g in PARTS): out.append((tuple(sorted((na, nb))), c/k, [round(float(x), 1) for x in I[a][1][:3]]))
    return out
GROUP = collections.defaultdict(list)
for n, v in P.items():
    if n not in catalog.LIB or n in ('aerial', 'foremast', 'mainmast', 'funnel', 'funnel2', 'funnel3', 'funnel4', 'panel_floor'): continue
    for t in v['at']: GROUP[int(t[0]//12), int(t[1]//10), int(t[2]//2.75)].append((n, t))
with cf.ProcessPoolExecutor(16, mp_context=mp.get_context('fork')) as X: PTS = dict(X.map(sample, sorted({n for g in GROUP.values() for n, _ in g}), chunksize=4))
with cf.ProcessPoolExecutor(16, mp_context=mp.get_context('fork')) as X: R = [r for l in X.map(room, list(GROUP), chunksize=4) for r in l]
K = collections.defaultdict(list); [K[p].append((s, at)) for p, s, at in R]
print(len(R), 'pairs share more than', MIN, 'of the smaller piece,', len(K), 'kinds of pairs')
for p, l in sorted(K.items(), key=lambda e: -len(e[1])*np.mean([s for s, _ in e[1]])): print(f'{len(l):5d}  {np.mean([s for s, _ in l]):.2f}  {p[0]:16s} {p[1]:16s} worst {max(l)[0]:.2f} at {max(l)[1]}')
