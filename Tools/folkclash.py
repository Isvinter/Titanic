"""folkclash.py [list]: people who stick in things. Every figure of Data/folk.json as a body of 2.5 cm cells (its outermost layer may touch), against the surface of all fittings (Data/level.json) and of the ship's structure (build/mesh/st_*) near it; those who walk are tried every half metre of their way. Prints who overlaps with what, worst first; list: how many lines. Writes build/folkclash.json."""
import collections, functools, json, multiprocessing as mp, pathlib, sys; import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
R = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R/'Tools')); from meshlib import Mesh
C = .025; G = .03; MESH = R/'build/mesh'; L = json.load(open(R/'Data/level.json')); J = json.load(open(R/'Data/folk.json')) if __name__ == '__main__' else None; F = J['figures'] if J else {p.stem: json.loads(p.read_text()) for p in (R/'build/folk').glob('*.json')}
def spread(T, g=G, seed=0):                                             # points on triangles, one per g x g, at least one each
    T = np.asarray(T, float); q = np.random.default_rng(seed); a = np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1)/2; w = a/(g*g); n = np.floor(w+q.random(len(w))).astype(int); i = np.repeat(np.arange(len(T)), n); u, v = q.random((2, len(i), 1)); f = u+v > 1; u, v = np.where(f, 1-u, u), np.where(f, 1-v, v); return T[i, 0]+(T[i, 1]-T[i, 0])*u+(T[i, 2]-T[i, 0])*v
def tris(n): P = Mesh.read(MESH/f'{n}.tmesh').arrays()[0]; return P.astype(float)
@functools.lru_cache(None)
def body(n):                                                            # filled cells of the figure, the outer layer taken off
    P = spread(tris('folk_'+n), .012); lo = P.min(0)-2*C; I = ((P-lo)/C).astype(int); V = np.zeros(I.max(0)+3, bool); V[tuple(I.T)] = 1; V = nd.binary_closing(V, iterations=2); V = nd.binary_fill_holes(V)
    for k in range(V.shape[2]): V[:, :, k] = nd.binary_fill_holes(V[:, :, k])
    return lo, nd.binary_erosion(V, iterations=1)
@functools.lru_cache(None)
def prop(n):
    if not (MESH/f'{n}.tmesh').exists(): return None
    return spread(tris(n))
def turn(yaw, pitch=0, roll=0): a, b, c = np.radians([yaw, pitch, roll]); return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])@np.array([[np.cos(b), 0, -np.sin(b)], [0, 1, 0], [np.sin(b), 0, np.cos(b)]])@np.array([[1, 0, 0], [0, np.cos(c), np.sin(c)], [0, -np.sin(c), np.cos(c)]])
SKIP = ('cover_', 'dome', 'aerial', 'foremast', 'mainmast')
PR = [(n, t) for n, v in L['props'].items() if not n.startswith(SKIP) for t in v['at']]; PX = np.array([t[:3] for _, t in PR])
def inside(n, M, o, X):                                                 # area (cm2) of the points X that lies within figure n standing at o
    lo, V = body(n); Q = ((X-o)@M-lo)/C; I = np.floor(Q).astype(int); ok = ((I >= 0) & (I < V.shape)).all(1); I = I[ok]; return int(V[tuple(I.T)].sum())*(G*100)**2 if len(I) else 0
def check(job):
    k, n, x, y, z, yaw = job; M = turn(yaw); o = np.array([x, y, z]); out = []
    I = np.array(TREE.query_ball_point([x, y, z+.8], 6.), int); I = I[np.linalg.norm(PX[I]-[x, y, z+.8], axis=1) < RR[I]+1.3] if len(I) else I
    for i in I:
        m, t = PR[i]; P = prop(m)
        if P is None or not len(P): continue
        b = BOX[m]; a = np.radians(t[3]); dx, dy = x-t[0], y-t[1]; u, v = dx*np.cos(a)+dy*np.sin(a), -dx*np.sin(a)+dy*np.cos(a)
        if max(b[0][0]-u, u-b[1][0]) > REACH[n] or max(b[0][1]-v, v-b[1][1]) > REACH[n] or t[2]+b[1][2] < z-.1 or t[2]+b[0][2] > z+2.2: continue
        X = P@turn(*t[3:6]).T+PX[i]; a = inside(n, M, o, X[(abs(X[:, :2]-[x, y]) < 1.0).all(1)])
        if a: out.append((m, a))
    if ST is not None:
        i = ST.query_ball_point([x, y, z+.9], 1.3)
        if i: X = ST.data[i]; X = X[X[:, 2] > z+.06]; a = inside(n, M, o, X); a and out.append(('structure', a))
    return k, out
class Lazy(dict):
    def __init__(s, f): s.f = f
    def __missing__(s, k): s[k] = s.f(k); return s[k]
def bounds(n):
    if not (MESH/f'{n}.tmesh').exists(): return np.zeros(3), np.zeros(3)
    P = tris(n).reshape(-1, 3); return P.min(0), P.max(0)
BOX = Lazy(bounds); REACH = Lazy(lambda n: .05+float(np.linalg.norm(tris('folk_'+n).reshape(-1, 3)[:, :2], axis=1).max())); RR = np.array([float(np.linalg.norm(np.maximum(abs(BOX[n][0]), abs(BOX[n][1])))) for n, _ in PR]); TREE = cKDTree(PX); ST = None; W = None
def structure():                                                        # triangles of the ship in classes of size, each with a tree of its centres
    global W
    if W is None:
        T = np.concatenate([Mesh.read(f).arrays()[0].astype(np.float32) for f in sorted(MESH.glob('st_*.tmesh'))]); lo, hi = T.min(1), T.max(1); c = (lo+hi)/2; r = np.linalg.norm(hi-lo, axis=1)/2; W = []
        for a, b in ((0, .1), (.1, .4), (.4, 1.5), (1.5, 6), (6, 1e9)): k = (r >= a) & (r < b); W.append((T[k], lo[k], hi[k], cKDTree(c[k]) if k.any() else None, min(b, 200)))
    return W
@functools.lru_cache(3000)
def cell(i, j, k):                                                      # its surface within reach of anyone standing in a square metre of a deck
    a, b = np.array([i-.9, j-.9, k/2-.3]), np.array([i+1.9, j+1.9, k/2+2.6]); O = []
    for T, lo, hi, K, r in structure():
        if K is None: continue
        q = np.array(K.query_ball_point((a+b)/2, float(np.linalg.norm(b-a)/2+r)), int); q = q[((lo[q] < b) & (hi[q] > a)).all(1)]
        if len(q): O.append(T[q])
    X = spread(np.concatenate(O), .04) if O else np.zeros((0, 3)); return X[((X > a) & (X < b)).all(1)].astype(np.float32)
def steel(x, y, z): X = cell(int(np.floor(x)), int(np.floor(y)), int(np.floor(2*z))); return X[(X[:, 2] > z+.07) & (abs(X[:, 0]-x) < .9) & (abs(X[:, 1]-y) < .9)]
def around(n, x, y, z, yaw, seat=None):                                 # what figure n would stick in there: {thing: cm2}; seat: the chair it sits on counts no more than a skirt against its arms
    global ST
    ST = None; k, out = check((0, n, x, y, z, yaw)); D = {}
    for m, a in out: D[m] = max(0, a-4200) if m == seat else D.get(m, 0)+a
    X = steel(x, y, z); D['structure'] = inside(n, turn(yaw), np.array([x, y, z]), X)*(16/9) if len(X) else 0; return {m: a for m, a in D.items() if a >= 1}
if __name__ == '__main__':
    import re; SEATS = re.findall(r'(\w+)=\(', re.search(r'^SEATS = dict\((.*)\)$', (R/'Tools/gen_folk.py').read_text(), re.M)[1])
    JOB = []; WHO = []
    for p in J['at']:
        if not F[p[0]]['sleep']: WHO.append(('stands', p)); JOB.append((len(WHO)-1, *p[:5]))
    for w in J['walk']:
        W = np.array(w[4]).reshape(-1, 3); WHO.append(('walks', w)); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W, axis=0), axis=1))]
        for s in np.arange(0, d[-1], .5): i = min(np.searchsorted(d, s, 'right')-1, len(W)-2); f = (s-d[i])/(d[i+1]-d[i]); q = W[i]+(W[i+1]-W[i])*f; e = W[i+1]-W[i]; JOB.append((len(WHO)-1, w[0], *q, float(np.degrees(np.arctan2(e[1], e[0])))))
    near = cKDTree(np.array([[j[2], j[3], j[4]+.9] for j in JOB])); S = []
    for f in sorted(MESH.glob('st_*.tmesh')):
        T = Mesh.read(f).arrays()[0].astype(float)
        if not len(T): continue
        c = T.mean(1); r = np.linalg.norm(T-c[:, None], axis=2).max(1); d = near.query(c, distance_upper_bound=30)[0]; T = T[d < r+1.3]; X = spread(T) if len(T) else np.zeros((0, 3)); S.append(X[near.query(X, distance_upper_bound=1.3)[0] < 1.3]) if len(X) else None
    ST = cKDTree(np.concatenate(S)); [body(n) for n in {j[1] for j in JOB}]
    with mp.get_context('fork').Pool(14) as po: RES = po.map(check, JOB, 16)
    hit = {}
    for k, out in RES:
        for m, a in out: hit.setdefault(k, {}); hit[k][m] = max(hit[k].get(m, 0), a)
    # skirts lie against the arms of a chair, hands on a rail
    LIM = 90; CH = tuple(SEATS); may = lambda k, m: 4200 if F[WHO[k][1][0]]['sit'] and m in CH else 300 if m == 'structure' and WHO[k][1][0] in ('coat_e', 'poor_d') else LIM; rows = sorted(((sum(a for m, a in h.items() if a >= may(k, m)), k, {m: a for m, a in h.items() if a >= may(k, m)}) for k, h in hit.items()), key=lambda r: -r[0]); rows = [r for r in rows if r[0]]; kinds = collections.Counter((WHO[k][0], m) for _, k, h in rows for m in h)
    print(f'{len(WHO)} people, {len(JOB)} places; {len(rows)} stick in something by more than {LIM} cm2'); print('with what:', ', '.join(f'{m} ({w}) {c}' for (w, m), c in kinds.most_common(40)))
    for a, k, h in rows[:int(sys.argv[1]) if len(sys.argv) > 1 else 25]: w, p = WHO[k]; q = p[1:4] if w == 'stands' else p[4][:3]; print(f'{a:6.0f}', w, p[0], q, dict(sorted(h.items(), key=lambda t: -t[1])[:4]))
    (R/'build/folkclash.json').write_text(json.dumps([[int(a), WHO[k][0], WHO[k][1], h] for a, k, h in rows]))
