"""Triangle mesh builder. Metres; x forward, y starboard, z up. Triangles are counter-clockwise seen from outside in a
right-handed sense of (x, y, z) cross products; write() converts to Unreal (cm, clockwise)."""
import struct
import numpy as np
A = np.asarray
def norm(v): v = A(v, float); return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
class Mesh:
    def __init__(s): s.P, s.N, s.U, s.M, s.mats = [], [], [], [], []
    def mat(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def tris(s, P, m, N=None, U=None):                                  # P (n,3,3)
        P = A(P, float).reshape(-1, 3, 3)
        if not len(P): return s
        G = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); keep = np.linalg.norm(G, axis=1) > 1e-9; g = norm(G)
        N = np.repeat(g[:, None], 3, 1) if N is None else A(N, float).reshape(-1, 3, 3)
        U = planar(P, g) if U is None else A(U, float).reshape(-1, 3, 2)
        s.P.append(P[keep]); s.N.append(N[keep]); s.U.append(U[keep]); s.M.append(np.full(keep.sum(), s.mat(m))); return s
    def quads(s, Q, m, N=None, U=None):                                 # Q (n,4,3)
        Q = A(Q, float).reshape(-1, 4, 3); i = [0, 1, 2, 0, 2, 3]
        N = None if N is None else np.repeat(A(N, float).reshape(-1, 1, 3), 4, 1)[:, i] if A(N).size == 3*len(Q) else A(N, float).reshape(-1, 4, 3)[:, i]
        if U is None:
            g = norm(np.cross(Q[:, 2]-Q[:, 0], Q[:, 3]-Q[:, 1])); U = planar(Q, g)
        return s.tris(Q[:, i].reshape(-1, 3, 3), m, N, A(U).reshape(-1, 4, 2)[:, i])
    def quad(s, a, b, c, d, m, **k): return s.quads([[a, b, c, d]], m, **k)
    def box(s, lo, hi, m, skip=''):
        (a, b, c), (d, e, f) = lo, hi
        F = {'-z': [(a,b,c),(a,e,c),(d,e,c),(d,b,c)], '+z': [(a,b,f),(d,b,f),(d,e,f),(a,e,f)], '-y': [(a,b,c),(d,b,c),(d,b,f),(a,b,f)], '+y': [(a,e,c),(a,e,f),(d,e,f),(d,e,c)], '-x': [(a,b,c),(a,b,f),(a,e,f),(a,e,c)], '+x': [(d,b,c),(d,e,c),(d,e,f),(d,b,f)]}
        return s.quads([q for k, q in F.items() if k not in skip], m)
    def boxes(s, B, m):                                                 # B (n,6) lo+hi, vectorised
        B = A(B, float).reshape(-1, 6)
        if not len(B): return s
        a, b, c, d, e, f = B.T; q = lambda *v: np.stack([np.stack(t, -1) for t in v], 1)
        return s.quads(np.concatenate([q((a,b,c),(a,e,c),(d,e,c),(d,b,c)), q((a,b,f),(d,b,f),(d,e,f),(a,e,f)), q((a,b,c),(d,b,c),(d,b,f),(a,b,f)), q((a,e,c),(a,e,f),(d,e,f),(d,e,c)), q((a,b,c),(a,b,f),(a,e,f),(a,e,c)), q((d,b,c),(d,e,c),(d,e,f),(d,b,f))]), m)
    def grid(s, G, m, U=None, flip=False, closed=False):                # G (r,c,3), smooth normals
        G = A(G, float); du = np.gradient(G, axis=1); dv = np.gradient(G, axis=0)
        if closed: du[:, 0] = du[:, -1] = (G[:, 1]-G[:, -2])/2
        for ax, d in ((1, du), (0, dv)):                                # repair collapsed rows (poles)
            z = np.linalg.norm(d, axis=-1) < 1e-9
            if z.any(): d[z] = 0
        N = np.cross(du, dv); bad = np.linalg.norm(N, axis=-1) < 1e-10
        if bad.any():
            for r in range(len(N)):
                if bad[r].all(): o = r+1 if r+1 < len(N) and not bad[r+1].all() else r-1; N[r] = N[o]
        N = norm(N)*(-1 if flip else 1)
        if U is None:
            lu = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G[len(G)//2], axis=0), axis=1))]); lv = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G[:, 0], axis=0), axis=1))]); U = np.stack(np.meshgrid(lu, lv), -1)
        q = lambda T: np.stack([T[:-1, :-1], T[:-1, 1:], T[1:, 1:], T[1:, :-1]], 2).reshape(-1, 4, T.shape[-1])
        Q, NN, UU = q(G), q(N), q(A(U, float))
        if flip: Q, NN, UU = Q[:, ::-1], NN[:, ::-1], UU[:, ::-1]
        return s.quads(Q, m, NN, UU)
    def tube(s, path, r, m, n=8, closed=False, caps=True):
        p = A(path, float)
        if closed and np.linalg.norm(p[0]-p[-1]) > 1e-6: p = np.vstack([p, p[:1]]); r = r if np.ndim(r) == 0 else np.append(r, r[0])   # a ring given without its last point
        r = np.broadcast_to(A(r, float), len(p)); t = norm(np.gradient(p, axis=0) if len(p) > 2 else np.repeat((p[1]-p[0])[None], len(p), 0))
        if closed: t[0] = t[-1] = norm(p[1]-p[-2])
        ref = A([0, 0, 1.]) if abs(t[0][2]) < .9 else A([1., 0, 0]); u = norm(np.cross(t[0], ref)); R = []
        for i in range(len(p)):
            u = norm(u-t[i]*np.dot(u, t[i])); v = np.cross(t[i], u); a = np.linspace(0, 2*np.pi, n+1); R.append(p[i]+r[i]*(np.cos(a)[:, None]*u+np.sin(a)[:, None]*v))
        s.grid(R, m, closed=True)
        if caps and not closed:
            for i, f in ((0, 1), (-1, 0)):
                if r[i] > 1e-6: c = R[i]; T = [[p[i], c[k+1], c[k]] if f else [p[i], c[k], c[k+1]] for k in range(n)]; s.tris(T, m)
        return s
    def cyl(s, a, b, r, m, n=16, r2=None, caps=True): return s.tube([a, b], [r, r if r2 is None else r2], m, n, caps=caps)
    def lathe(s, prof, m, c=(0, 0, 0), n=24, arc=(0, 2*np.pi)):         # prof [(r, z)], from bottom to top = outside
        a = np.linspace(*arc, n+1); G = [[(c[0]+r*np.cos(t), c[1]+r*np.sin(t), c[2]+z) for t in a] for r, z in prof]; return s.grid(G, m, closed=abs(arc[1]-arc[0]-2*np.pi) < 1e-6)
    def disc(s, c, r, m, n=24, up=1, axis=2):
        a = np.linspace(0, 2*np.pi, n+1); e = np.eye(3); u, v = e[(axis+1) % 3], e[(axis+2) % 3]; R = A(c)+r*(np.cos(a)[:, None]*u+np.sin(a)[:, None]*v)
        return s.tris([[c, R[k], R[k+1]] if up > 0 else [c, R[k+1], R[k]] for k in range(n)], m)
    def add(s, o, M=None, t=(0, 0, 0)):                                 # append another mesh, transformed
        M = np.eye(3) if M is None else A(M, float); f = np.linalg.det(M) < 0; W = np.linalg.inv(M).T
        for P, N, U, K in zip(o.P, o.N, o.U, o.M):
            for k in np.unique(K):
                i = K == k; p, q, u = P[i]@M.T+A(t, float), norm(N[i]@W.T), U[i]
                if f: p, q, u = p[:, ::-1], q[:, ::-1], u[:, ::-1]
                s.tris(p, o.mats[k], q, u)
        return s
    def arrays(s):
        if not s.P: return [np.zeros((0, 3, 3))]*2+[np.zeros((0, 3, 2)), np.zeros(0, int)]
        return [np.concatenate(x) for x in (s.P, s.N, s.U, s.M)]
    @classmethod
    def of(c, mats, P, N, U, M): m = c(); m.mats = list(mats); m.P, m.N, m.U, m.M = [P], [N], [U], [M]; return m
    @classmethod
    def read(c, path):                                                  # a mesh written before, back to metres
        import pathlib
        b = pathlib.Path(path).read_bytes(); n = struct.unpack_from('<i', b, 8)[0]; o = 12; mats = []
        for _ in range(n): k = struct.unpack_from('<i', b, o)[0]; mats.append(b[o+4:o+4+k].decode()); o += 4+k
        nv = struct.unpack_from('<i', b, o)[0]; V = np.frombuffer(b, '<f4', nv*3, o+4).reshape(-1, 3)/100.; o += 4+nv*12; nt = struct.unpack_from('<i', b, o)[0]; o += 4; T = np.frombuffer(b, '<i4', nt*3, o).reshape(-1, 3); o += nt*12
        N = np.frombuffer(b, '<f4', nt*9, o).reshape(-1, 3, 3); o += nt*36; U = np.frombuffer(b, '<f4', nt*6, o).reshape(-1, 3, 2); o += nt*24; M = np.frombuffer(b, '<i4', nt, o); return c.of(mats, V[T][:, ::-1].astype(float), N[:, ::-1].astype(float), U[:, ::-1].astype(float), M.astype(int))
    def ntri(s): return sum(map(len, s.P))
    def clip(s, g):                                                     # keep the part with g(points) >= 0
        P, N, U, M = s.arrays(); d = g(P.reshape(-1, 3)).reshape(-1, 3); inn = (d >= 0).sum(1); full = inn == 3; O = [[P[full]], [N[full]], [U[full]], [M[full]]]
        for cnt in (1, 2):
            i = np.where(inn == cnt)[0]
            if not len(i): continue
            lone = np.argmax((d[i] >= 0) == (cnt == 1), axis=1); r = np.stack([(lone+k) % 3 for k in range(3)], 1); X = [np.take_along_axis(T[i], r[..., None], 1) for T in (P, N, U)]; e = np.take_along_axis(d[i], r, 1)
            t1, t2 = (e[:, 0]/(e[:, 0]-e[:, 1]))[:, None], (e[:, 0]/(e[:, 0]-e[:, 2]))[:, None]; L = [(T[:, 0]+(T[:, 1]-T[:, 0])*t1, T[:, 0]+(T[:, 2]-T[:, 0])*t2) for T in X]
            for j, T in enumerate(X):
                if cnt == 1: O[j].append(np.stack([T[:, 0], L[j][0], L[j][1]], 1))
                else: O[j].append(np.stack([L[j][0], T[:, 1], T[:, 2]], 1)); O[j].append(np.stack([L[j][0], T[:, 2], L[j][1]], 1))
            O[3] += [M[i]]*(1 if cnt == 1 else 2)
        return Mesh.of(s.mats, *[np.concatenate(o) for o in O])
    def write(s, path, nanite=True, convex=False, nocoll=False):
        P, N, U, M = s.arrays(); V, idx = np.unique(np.round(P.reshape(-1, 3)*100, 3), axis=0, return_inverse=True); T = idx.reshape(-1, 3)
        ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); T, N, U, M = T[ok][:, ::-1], N[ok][:, ::-1], U[ok][:, ::-1], M[ok]
        with open(path, 'wb') as f:
            H = hull_points(V) if convex else np.zeros((0, 3)); C = getattr(s, 'col', None)          # simple collision: given boxes, else a rounded hull
            f.write(b'TMSH'+struct.pack('<ii', nanite+2*convex+4*nocoll+8*bool(convex or C), len(s.mats)))
            for m in s.mats: f.write(struct.pack('<i', len(m))+m.encode())
            f.write(struct.pack('<i', len(V))+V.astype('<f4').tobytes()+struct.pack('<i', len(T))+T.astype('<i4').tobytes()+N.astype('<f4').tobytes()+U.astype('<f4').tobytes()+M.astype('<i4').tobytes())
            if convex or C: B = A(C if C else [], float).reshape(-1, 6)*100; H = H if not C else H[:0]; f.write(struct.pack('<ii', len(B), len(H))+B.astype('<f4').tobytes()+H.astype('<f4').tobytes())
        return len(T)
def step_boxes(m, n=8, most=9, force=False):                                        # loose furniture with a seat: boxes under its upper surface, so that things can lie on it; None if a hull does as well
    P = m.arrays()[0]; e1, e2 = P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]; ar = np.linalg.norm(np.cross(e1, e2), axis=1); q = np.random.default_rng(1); i = q.choice(len(P), 24000, p=ar/ar.sum()); u, v = q.random((2, 24000)); f = u+v > 1; u[f], v[f] = 1-u[f], 1-v[f]; S = P[i, 0]+u[:, None]*e1[i]+v[:, None]*e2[i]
    lo, hi = S.min(0), S.max(0); c = (hi-lo)[:2]/n; ij = np.minimum(((S[:, :2]-lo[:2])/c).astype(int), n-1); H = np.zeros((n, n))
    for a in range(n):
        for b in range(n): z = S[(ij == (a, b)).all(1), 2]; H[a, b] = np.quantile(z, .97) if len(z) > 5 else 0
    from scipy.spatial import ConvexHull
    if not force and H.sum()*c[0]*c[1] > .80*ConvexHull(S[::6]).volume: return None
    out = []; left = H > .02; K = H.copy()
    while left.any() and len(out) < most:                              # largest nearly level rectangle first
        best = None
        for a0 in range(n):
            for b0 in range(n):
                for a1 in range(a0+1, n+1):
                    for b1 in range(b0+1, n+1):
                        w = K[a0:a1, b0:b1]
                        if not left[a0:a1, b0:b1].all() or np.ptp(w) > .07: break
                        g = w.sum()
                        if best is None or g > best[0]: best = (g, a0, b0, a1, b1, w.mean())
        if best is None: break
        _, a0, b0, a1, b1, h = best; left[a0:a1, b0:b1] = False; out.append((lo[0]+a0*c[0], lo[1]+b0*c[1], lo[2], lo[0]+a1*c[0], lo[1]+b1*c[1], h))
    return out
def hull_points(V):                                                    # support points in 26 directions, and the faces it stands on and carries things with, so that it stands flat and still rolls where it is round
    D = [A(d, float)-1 for d in np.ndindex(3, 3, 3) if d != (1, 1, 1)]; t = V@A([.3, .2, .1])*1e-6; P = [V[int(np.argmax(V@d+t))] for d in D if d[0] or d[1]]; lo, hi = V[:, 2].min(), V[:, 2].max(); h = hi-lo
    for z, n, w in ((lo, 14, min(.4, .1*h)), (hi, 8, min(.15, .1*h))):
        F = V[abs(V[:, 2]-z) <= w]; a = np.arange(n)*2*np.pi/n+.1
        for b in a: q = F[int(np.argmax(F[:, 0]*np.cos(b)+F[:, 1]*np.sin(b)))]; P.append([q[0], q[1], z])
    return np.unique(np.round(A(P), 3), axis=0)
def planar(P, g):                                                       # box projection in metres, v = up on walls
    ax = np.argmax(np.abs(g)-A([0, 0, .15])*0, axis=1); U = np.empty(P.shape[:-1]+(2,))
    for k, (u, v) in enumerate(((1, 2), (0, 2), (0, 1))):
        i = ax == k; U[i, :, 0] = P[i][..., u]; U[i, :, 1] = -P[i][..., v] if k < 2 else P[i][..., v]
    return U
def placed(P, t):                                                      # points of a fitting at its place [x, y, z, yaw(, pitch, roll, scale)], turned as Unreal does
    y, p, r = np.radians([t[i] if len(t) > i else 0 for i in (3, 4, 5)]); cy, sy, cp, sp, cr, sr = np.cos(y), np.sin(y), np.cos(p), np.sin(p), np.cos(r), np.sin(r)
    return np.asarray(P)*(t[6] if len(t) > 6 else 1)@np.array([[cp*cy, cp*sy, sp], [sr*sp*cy-cr*sy, sr*sp*sy+cr*cy, -sr*cp], [-(cr*sp*cy+sr*sy), cy*sr-cr*sp*sy, cr*cp]])+np.asarray(t[:3], float)
def rotz(a): c, s = np.cos(a), np.sin(a); return A([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def rotx(a): c, s = np.cos(a), np.sin(a); return A([[1., 0, 0], [0, c, -s], [0, s, c]])
def roty(a): c, s = np.cos(a), np.sin(a); return A([[c, 0, s], [0, 1., 0], [-s, 0, c]])
def rect_minus(r, holes):                                               # rectangles (x0,y0,x1,y1)
    out = [r]
    for h in holes:
        nxt = []
        for a, b, c, d in out:
            x0, y0, x1, y1 = max(a, h[0]), max(b, h[1]), min(c, h[2]), min(d, h[3])
            if x1-x0 < 1e-4 or y1-y0 < 1e-4: nxt.append((a, b, c, d)); continue
            for q in ((a, b, x0, d), (x1, b, c, d), (x0, b, x1, y0), (x0, y1, x1, d)):
                if q[2]-q[0] > 1e-3 and q[3]-q[1] > 1e-3: nxt.append(q)
        out = nxt
    return out
def holes_grid(us, vs, holes, fmap, mesh, m, flip=False, seg=16, uv=None):
    """Surface over us x vs. holes: (u, v, ru, rv, round) each strictly inside one cell. fmap(u, v) -> xyz arrays."""
    us, vs = np.unique(np.round(us, 5)), np.unique(np.round(vs, 5)); H = {}
    for h in holes: H[(np.searchsorted(us, h[0])-1, np.searchsorted(vs, h[1])-1)] = h
    Q, C = [], []                                                       # C: the cell whose straight edges the outer points of a ring lie on
    for j in range(len(vs)-1):
        for i in range(len(us)-1):
            u0, u1, v0, v1 = us[i], us[i+1], vs[j], vs[j+1]; h = H.get((i, j))
            if h is None: Q.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]); C.append((u0, u1, v0, v1, 0)); continue
            cu, cv, ru, rv, rd = h; n = seg if rd else 4; k = np.arange(n+1)
            if rd:
                a = k/n*2*np.pi-3*np.pi/4; c, s = np.cos(a), np.sin(a); f = 1/np.maximum(abs(c), abs(s)); I = np.stack([cu+ru*c, cv+rv*s], 1)
                O = np.stack([np.where(c > 0, cu+(u1-cu)*np.clip(c*f, 0, 1), cu+(cu-u0)*np.clip(c*f, -1, 0)), np.where(s > 0, cv+(v1-cv)*np.clip(s*f, 0, 1), cv+(cv-v0)*np.clip(s*f, -1, 0))], 1)
            else: q = A([(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]); I = np.stack([cu+ru*q[:, 0], cv+rv*q[:, 1]], 1); O = A([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)])
            for t in range(n): Q.append([O[t], O[t+1], I[t+1], I[t]]); C.append((u0, u1, v0, v1, 1))
    Q = A(Q, float)
    if not len(Q): return
    e = 1e-3; f = lambda u, v: np.stack(fmap(u, v), -1); u, v = Q[..., 0], Q[..., 1]; P = f(u, v); C = A(C, float); k = np.where(C[:, 4] > 0)[0]
    if len(k):                                                          # no cracks towards the neighbouring cells
        a, b, c, d = (C[k, i][:, None] for i in range(4)); o = np.ones((len(k), 2)); s, t = ((u[k, :2]-a)/(b-a))[..., None], ((v[k, :2]-c)/(d-c))[..., None]; P[k, :2] = (f(a*o, c*o)*(1-s)+f(b*o, c*o)*s)*(1-t)+(f(a*o, d*o)*(1-s)+f(b*o, d*o)*s)*t
    N = norm(np.cross(f(u+e, v)-f(u-e, v), f(u, v+e)-f(u, v-e)))
    U = np.stack([u, -v], -1) if uv is None else uv(u, v)
    if flip: o = [0, 3, 2, 1]; P, N, U = P[:, o], -N[:, o], U[:, o]           # keeps the diagonal, so that mirrored halves meet on the centre line
    mesh.quads(P, m, N, U)
