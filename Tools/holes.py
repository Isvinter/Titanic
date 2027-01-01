"""holes.py <explore.txt> [rays]: looks for missing faces. Rays go out at eye height from every place that can be reached on foot; where the first thing they meet is the back of a face, a player sees through the ship.
Needs Blender's ray tree: blender -b --python-exit-code 1 --python Tools/holes.py -- build/explore.txt 400000"""
import sys, struct, pathlib, collections, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A_ = sys.argv[sys.argv.index('--')+1:]; R = pathlib.Path(__file__).resolve().parent.parent; N = int(A_[1]) if len(A_) > 1 else 400000
def read(p):
    b = p.read_bytes(); o = 12; n = struct.unpack_from('<i', b, 8)[0]; mats = []
    for _ in range(n): l = struct.unpack_from('<i', b, o)[0]; mats.append(b[o+4:o+4+l].decode()); o += 4+l
    k = struct.unpack_from('<i', b, o)[0]; V = np.frombuffer(b, '<f4', 3*k, o+4).reshape(-1, 3); o += 4+12*k; k = struct.unpack_from('<i', b, o)[0]; T = np.frombuffer(b, '<i4', 3*k, o+4).reshape(-1, 3); o += 4+12*k+36*k+24*k; M = np.frombuffer(b, '<i4', k, o); return V/100, T[:, ::-1], M, mats
Vs, Ts, Nm, off = [], [], [], 0
for p in sorted((R/'build/mesh').glob('st_*.tmesh')):
    if p.stem.endswith(('_ramp', '_pipe')) or 'torn' in p.stem: continue
    V, T, M, mats = read(p); Vs.append(V); Ts.append(T+off); off += len(V); Nm += [(p.stem, mats[i]) for i in M]
V, T = np.concatenate(Vs), np.concatenate(Ts); print(len(T), 'triangles'); G = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-12); B = BVHTree.FromPolygons(V.tolist(), T.tolist(), all_triangles=True)
C = np.array([list(map(float, l.split()[1:4])) for l in open(A_[0]) if l.startswith('c ')]); q = np.random.default_rng(3); O = C[q.integers(len(C), size=N)]+[0, 0, 1.6]; a = q.uniform(0, 2*np.pi, N); e = np.arcsin(q.uniform(-.85, .85, N)); D = np.stack([np.cos(a)*np.cos(e), np.sin(a)*np.cos(e), np.sin(e)], 1)
bad = collections.defaultdict(list); hit = 0
for o, d in zip(O, D):
    v, n, i, l = B.ray_cast(Vector(o), Vector(d), 300)
    if i is None: continue
    hit += 1
    if G[i]@d < .03: continue
    near = False; s = Vector(o)+Vector(d)*max(0, l-.03)                   # a sheet drawn from both sides is no hole
    for _ in range(8):
        v2, n2, j, l2 = B.ray_cast(s, Vector(d), .08)
        if j is None: break
        if G[j]@d < 0: near = True; break
        s = v2+Vector(d)*.0004
    if not near: bad[Nm[i]].append((tuple(np.round(v, 1)), tuple(np.round(o, 1)), l))
print(hit, 'hits,', sum(map(len, bad.values())), 'on the back of a face')
for (m, mt), L in sorted(bad.items(), key=lambda e: -len(e[1])):
    K = collections.Counter(tuple(int(c//2)*2 for c in p) for p, *_ in L); print(f'{len(L):6d} {m:22s} {mt:14s}', *[f'{k}:{c}' for k, c in K.most_common(4)], ' seen from', *[f'({o[0]},{o[1]},{o[2]})>({h[0]},{h[1]},{h[2]})' for h, o, l in sorted(L, key=lambda t: t[2])[len(L)//4::max(1, len(L)//3)][:2]])
