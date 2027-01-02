"""Dresses and poses the people of folk_cast.py and writes them as build/mesh/folk_<name>.tmesh. Inside Blender: blender -b -P Tools/folk_wear.py -- name ...   The draped cloth is kept in build/folk and only solved again if its recipe changes."""
import sys, pathlib, hashlib, json, time
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(ROOT/'Tools')]
import numpy as np, bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import folk, folk_sim as fs
from folk import A, norm
from meshlib import Mesh, rotz, roty, rotx, planar
OUT = ROOT/'build/folk'; PI = np.pi
def refine(P, F, n=1):                                                  # Catmull-Clark
    o = fs.mesh_object('r', P, F); m = o.modifiers.new('s', 'SUBSURF'); m.levels = n; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; Q = np.zeros(len(e.vertices)*3); e.vertices.foreach_get('co', Q); G = np.zeros(len(e.loops), int); e.loops.foreach_get('vertex_index', G); d = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d); return Q.reshape(-1, 3), G.reshape(-1, 4)
def finer(P, F, U):                                                     # the same with texture places: hair without corners in its outline
    o = fs.mesh_object('h', P, F); me = o.data; ul = me.uv_layers.new(); ul.data.foreach_set('uv', np.concatenate([u[[list(f).index(x) for x in dict.fromkeys(f)]] for f, u in zip(F.tolist(), U)]).ravel()); m = o.modifiers.new('s', 'SUBSURF'); m.levels = 1; m.boundary_smooth = 'PRESERVE_CORNERS'
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; Q = np.zeros(len(e.vertices)*3); e.vertices.foreach_get('co', Q); G = np.zeros(len(e.loops), int); e.loops.foreach_get('vertex_index', G); W = np.zeros(len(e.loops)*2); e.uv_layers[0].data.foreach_get('uv', W); m.subdivision_type = 'SIMPLE'; o.update_tag(); bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; S = np.zeros(len(e.vertices)*3); e.vertices.foreach_get('co', S); bpy.data.objects.remove(o); Q, S, G = Q.reshape(-1, 3), S.reshape(-1, 3), G.reshape(-1, 4)
    E = np.sort(np.concatenate([G[:, [i, (i+1) % 4]] for i in range(4)]), 1); k, c = np.unique(E, axis=0, return_counts=True); rim = np.unique(k[c == 1]); Q = .65*Q+.35*S; Q[rim] = S[rim]; Q = Q+fs.quad_normals(Q, G)*.0012; return Q, G, W.reshape(-1, 4, 2)      # the strips keep their borders, or the scalp would show between them
class Cloth:                                                            # a draped garment: rest and posed points of the same mesh
    def __init__(s, P0, P1, F, sub=1):
        s.P0, s.F = refine(P0, F, sub) if sub else (P0, F); s.P1 = refine(P1, F, sub)[0] if sub else P1; s.N0, s.N1 = fs.quad_normals(s.P0, s.F), fs.quad_normals(s.P1, s.F); s.T = np.concatenate([s.F[:, [0, 1, 2]], s.F[:, [0, 2, 3]]]); s.tree = BVHTree.FromPolygons(s.P0.tolist(), s.T.tolist())
    def shoot(s, O, D):                                                 # rest points where rays hit the cloth (nan if they miss) and normals there
        R = np.full((len(O), 3), np.nan); N = np.zeros((len(O), 3))
        for i, (o, d) in enumerate(zip(O, D)):
            h = s.tree.ray_cast(Vector(o), Vector(d))
            if h[0] is not None: R[i] = h[0]; N[i] = s.normal0(h[0], h[2])
        return R, N
    def bary(s, p, t): a, b, c = s.P0[s.T[t]]; v0, v1, v2 = b-a, c-a, p-a; d00, d01, d11, d20, d21 = v0@v0, v0@v1, v1@v1, v2@v0, v2@v1; q = max(d00*d11-d01*d01, 1e-18); v = (d11*d20-d01*d21)/q; w = (d00*d21-d01*d20)/q; return A([1-v-w, v, w])
    def normal0(s, p, t): return norm(s.bary(A(p), t)@s.N0[s.T[t]])
    def carry(s, X):                                                    # rest points near the cloth -> posed
        X = A(X, float); Y = np.zeros_like(X.reshape(-1, 3))
        for i, p in enumerate(X.reshape(-1, 3)): q, n, t, d = s.tree.find_nearest(Vector(p)); b = s.bary(A(q), t); n0 = norm(b@s.N0[s.T[t]]); h = (p-A(q))@n0; Y[i] = b@s.P1[s.T[t]]+norm(b@s.N1[s.T[t]])*h
        return Y.reshape(X.shape)
    def frame(s, p, up=(0, 0, 1)):                                      # posed place and axes (out, along, up) for a button or badge at rest point p
        q, n, t, d = s.tree.find_nearest(Vector(p)); b = s.bary(A(q), t); n0 = norm(b@s.N0[s.T[t]]); n1 = norm(b@s.N1[s.T[t]]); e0 = s.P0[s.T[t]]; e1 = s.P1[s.T[t]]; B0 = np.stack([e0[1]-e0[0], e0[2]-e0[0], n0], 1); B1 = np.stack([e1[1]-e1[0], e1[2]-e1[0], n1], 1); u = B1@np.linalg.solve(B0, A(up, float)); u = norm(u-n1*(u@n1)); return b@s.P1[s.T[t]]+n1*((A(p)-A(q))@n0), np.stack([n1, np.cross(u, n1), u], 1)
    def put(s, m, mat, keep=None, lining=None, thick=.0028):            # the cloth itself, with the inside where it can be seen near the hems
        F = s.F if keep is None else s.F[keep]; U = planar(s.P0[F], norm(np.cross(s.P0[F[:, 2]]-s.P0[F[:, 0]], s.P0[F[:, 3]]-s.P0[F[:, 1]]))); m.quads(s.P1[F], mat, s.N1[F], U); E = np.sort(np.concatenate([F[:, [i, (i+1) % 4]] for i in range(4)]), 1); D = np.concatenate([F[:, [i, (i+1) % 4]] for i in range(4)]); u, inv, c = np.unique(E, axis=0, return_inverse=True, return_counts=True); rim = D[c[inv.ravel()] == 1]
        if not len(rim): return
        from mathutils.kdtree import KDTree
        R = np.unique(rim); k = KDTree(len(R)); [k.insert(s.P0[v], j) for j, v in enumerate(R)]; k.balance(); c = s.P0[F].mean(1); near = A([k.find(x)[2] < .11 for x in c]); G = F[near][:, ::-1]; I = s.P1-s.N1*thick; m.quads(I[G], lining or mat, -s.N1[G], U[near][:, ::-1]); q = np.stack([s.P1[rim[:, 1]], s.P1[rim[:, 0]], I[rim[:, 0]], I[rim[:, 1]]], 1); m.quads(q, mat)
def sheet(m, c, X, mat, n0=None, thick=.002, U=None, flip=False, carry=True):   # X (rows, columns, 3) rest points of a trimming lying on the cloth c -> posed patch with a thin edge
    Y = c.carry(X) if carry else A(X, float); r, k = Y.shape[:2]; du, dv = np.gradient(Y, axis=1), np.gradient(Y, axis=0); N = norm(np.cross(du, dv)); ref = c.N1[[c.tree.find_nearest(Vector(p))[2] and c.T[c.tree.find_nearest(Vector(p))[2]][0] for p in X[r//2, k//2:k//2+1]]][0] if carry else None
    if (ref is not None and N[r//2, k//2]@ref < 0) or flip: Y, X, N = Y[:, ::-1], A(X)[:, ::-1], -N[:, ::-1]
    L = lambda a: np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]); U = np.stack(np.meshgrid(L(A(X)[r//2]), L(A(X)[:, k//2])), -1); m.grid(Y, mat, U); b = np.concatenate([Y[0], Y[1:, -1], Y[-1, -2::-1], Y[-2:0:-1, 0]]); n = np.concatenate([N[0], N[1:, -1], N[-1, -2::-1], N[-2:0:-1, 0]]); j = np.roll(np.arange(len(b)), -1); q = np.stack([b, b-n*thick, b[j]-n[j]*thick, b[j]], 1); m.quads(q, mat); return Y
class Person:
    lay = None
    def __init__(s, name, sp):
        s.name, s.sp = name, sp; s.V = folk.body(sp['sex'], sp['age'], sp.get('weight', 0), sp.get('height', 0), sp.get('seed', 0), sp.get('face', ())); s.p = p = folk.Poser(s.V); s.X = p.V; B = folk.base(); s.q = np.random.default_rng(sp.get('seed', 0)+900); s.T = B[2][B[4] == 'helper-tights'][:, ::-1]; u = np.unique(s.T); Y = s.X[u]
        s.crotch = Y[abs(Y[:, 1]) < .008][:, 2].min(); s.foot = Y[:, 2].min(); s.k = (s.X[:13380, 2].max()-s.foot)/1.75; s.waist = p.H['spine04'][2]+.02; s.neck = p.H['neck01']; s.pose = sp['pose'](p) if callable(sp['pose']) else sp['pose']; s.Q = s.pose.at(1); s.m = Mesh(); m = s.skin(s.X); s.X1 = m
        s.floor = min(m[u][:, 2].min()-.012, 9); s.male = sp['sex'] == 'male'; s.soft_body()
    def skin(s, X, W=None, k=None): return s.p.skin(X, s.p.W if W is None else W, *(s.Q if k is None else s.pose.at(k)))
    def soft_body(s):                                                   # what the clothes lie on: smoothed, hollows of the trunk bridged over
        u, i = np.unique(s.T, return_inverse=True); F = i.reshape(-1, 4); P = s.X[u]; P = fs.smooth(P, F, 3 if s.male else 6); z = P[:, 2]; arm = abs(P[:, 1]) > .17*s.k+.02; lo, hi = s.crotch-.03, s.neck[2]-.10; i = np.where((z > lo) & (z < hi) & ~arm)[0]; a = np.linspace(0, 2*PI, 49)[:-1]; D = np.stack([np.cos(a), np.sin(a)], 1)
        for j in i:
            b = P[i][abs(z[i]-z[j]) < .016][:, :2]; c = A([b[:, 0].min()+b[:, 0].max(), 0])/2; h = ((b-c)@D.T).max(0); v = P[j, :2]-c; r = np.linalg.norm(v); d = v/max(r, 1e-6); e = D@d; R = (h[e > .2]/e[e > .2]).min(); P[j, :2] = c+d*max(r, min(R, r+.03))
        P = fs.smooth(P, F, 2); s.B = (P, F, s.p.W[u]); w = np.clip((s.crotch+.10-P[:, 2])/.12, 0, 1); s.B2 = (P+fs.quad_normals(P, F)*(.020*w)[:, None], F, s.p.W[u])
    def solve(s, key, P, F, W, pin, body=None, **k):
        B = body or s.B
        r = lambda x: [round(float(v), 2) for v in (np.mean(x), np.std(x), np.abs(x).max())]; h = hashlib.sha256(repr((len(P), len(F), r(P[:, 0]), r(P[:, 1]), r(P[:, 2]), r(pin), r(B[0]), [[round(float(v), 2) for v in s.Q[1][x]] for x in ('wrist.L', 'wrist.R', 'head', 'foot.L', 'foot.R')], sorted((a, str(b)) for a, b in k.items() if a != 'extra'), [round(float(A(x[0]).sum()), 1) for x in k.get('extra', ())], s.sp.get('again', 0))).encode()); f = OUT/f'{s.name}_{key}.npz'
        if f.exists():
            d = np.load(f)
            if str(d['h']) == h.hexdigest() and 'P' in d: return d['P'].astype(float), d['Q'].astype(float), d['F'].astype(int)      # with its own points: their order differs from run to run
        t = time.time(); Q, _ = fs.drape(P, F, W, s.p, (s.pose.aim, s.pose.turn, np.eye(3)), (*B, k.pop('gap', .005)), pin, fix=s.pose.fix, **k); OUT.mkdir(parents=True, exist_ok=True); np.savez_compressed(f, P=P.astype(np.float32), Q=Q.astype(np.float32), F=F.astype(np.int32), h=h.hexdigest()); print(f'   {s.name} {key}: {len(P)} points, {time.time()-t:.0f} s', flush=True); return P, Q, F
    # ---- garments
    def coat(s, hem, flare=1., ease=.016, sleeve=.015, waist=None, stand=.0, bend=4., long_sleeve=.030, key='coat', gap=.005, own=None, cuts=1):   # hem: height of the lower edge above the floor, metres
        X, W = s.X, s.p.W; c = fs.Cut(X, W, s.T); zc = s.crotch+.07; c.trim((0, 0, zc), (0, 0, -1)); L = c.rim(lambda v: abs(v.z-zc) < .002); z1 = s.foot+hem; k = s.k; hipw = np.ptp(A([v.co[:] for v in L])[:, 1])/2; hipd = np.ptp(A([v.co[:] for v in L])[:, 0])/2; f = (zc-z1); cx = A([v.co[:] for v in L])[:, 0].mean(); rows = [(zc-min(.10, f*.5), cx, hipd+.018+.02*flare, hipw+.014+.016*flare)]
        if f > .12: rows.append((z1, cx, hipd+.03+.13*f*flare, hipw+.02+.13*f*flare))
        else: rows = [(z1, cx, hipd+.018, hipw+.014)]
        c.drop(L, rows)
        for a, y in (('R', 1), ('L', -1)):                              # sleeves down over the wrist
            w = s.p.H['wrist.'+a]; d = norm(w-s.p.H['lowerarm01.'+a]); L = c.rim(lambda v: v.y*y > .3*k and (v-Vector(w)).length < .09)
            if len(L) < 5: continue
            P = A([v.co[:] for v in L]); prev = L; cc = P.mean(0)
            for j in range(1, 4): t = long_sleeve*j/3; new = [c.b.verts.new(cc+(q-cc)*(1+.03*j)+d*t) for q in P]; [c.b.faces.new((prev[i], prev[(i+1) % len(L)], new[(i+1) % len(L)], new[i])) for i in range(len(L))]; prev = new
        bmesh.ops.recalc_face_normals(c.b, faces=c.b.faces[:]); wz = s.waist if waist is None else waist[0]; wk = 0 if waist is None else waist[1]
        def es(P): arm = np.clip((abs(P[:, 1])-.17*k)/.05, 0, 1); return ease*(1-arm)+sleeve*arm-wk*np.exp(-((P[:, 2]-wz)/.06)**2)*(1-arm)
        P, F, W = c.done(es, cuts); nz = s.neck[2]; near = np.hypot(P[:, 0]-s.neck[0], P[:, 1]); pin = np.where((P[:, 2] > nz-.005) & (near < .11), 1., 0.)
        for a in 'RL': w = s.p.H['wrist.'+a]; d = norm(w-s.p.H['lowerarm01.'+a]); pin[((P-w)@d > long_sleeve-.012) & (np.linalg.norm(P-w, axis=1) < .12)] = .95      # the cuffs stay at the wrists
        if waist is not None and len(waist) > 2: pin = np.maximum(pin, waist[2]*(abs(P[:, 2]-wz) < .014)*(near < .25))
        s.hemz = z1; P, Q, F = s.solve(key, P, F, W, pin, bend=bend, own=s.sp.get('own', s.pose.sit) if own is None else own, gap=gap, body=s.B2, extra=s.seat()); return Cloth(P, Q, F)
    def low(s, k): T = s.pose.at(k)[1]; return min(T['foot.'+c][2] for c in 'RL')
    def seat(s):                                                        # the chair and the floor come up under somebody sitting down; for trousers only when the shins are past its front edge
        if not s.pose.sit: return ()
        low = s.low                                                      # the floor stays just under the feet while they come up
        u = np.unique(s.T); z = s.X1[u][:, 2]; fl = z.min()-.01; hip = s.X1[u][abs(s.X1[u][:, 0]) < .2][:, 2].min()-.022; g = lambda x0, x1, w, t: (A([(x0, -w, t), (x1, -w, t), (x1, w, t), (x0, w, t)], float), A([[0, 1, 2, 3]]))
        P, F = g(-.30, min(.34, min(s.pose.T['lowerleg01.'+a][0] for a in 'RL')-.15*s.k), .30, hip); G, H = g(-1, 1.4, 1, fl); up = lambda P, d: (lambda k: P-A([0, 0, d])*(1-np.clip((k-.25)/.7, 0, 1))); s.seat_z = hip-fl; s.seat_fl = fl; chair = up(P, .55) if not s.male else lambda k: P-A([0, 0, 1.6*(1-np.clip((k-.60)/.36, 0, 1))**2]); return ((P, F, chair, .003), (G, H, lambda k: G-A([0, 0, max(0, low(1)-low(k))+.05*(1-k)]), .003))
    def trousers(s, mat, ease=.012, hem=.030, high=None, key='trousers', seen=None):   # seen: covered by a coat above this height at rest
        X, W = s.X, s.p.W; c = fs.Cut(X, W, s.T); zt = high or s.waist; c.trim((0, 0, zt), (0, 0, 1)); za = s.foot+.115*s.k; c.trim((0, 0, za), (0, 0, -1))
        for y in (1, -1): L = c.rim(lambda v: abs(v.z-za) < .002 and v.y*y > 0); P = A([v.co[:] for v in L]); c.drop(L, [(s.foot+.07, P[:, 0].mean()+.014, .080*s.k, .064*s.k), (s.foot+hem, P[:, 0].mean()+.018, .090*s.k, .066*s.k)])
        zk = s.p.H['lowerleg01.R'][2]; es = lambda P: np.interp(P[:, 2], [s.foot, s.foot+.10, zk, s.crotch-.06, s.crotch+.08, zt], [.0, .012, .026, .020, ease, .004]); P, F, W = c.done(es, 1); pin = np.where(P[:, 2] > zt-.03, 1., 0.); pin[P[:, 2] < s.foot+hem+.012] = .5 if s.pose.sit else 0; P, Q, F = s.solve(key, P, F, W, pin, bend=2.5, gap=.004, extra=s.seat(), shrink=-.09 if s.pose.sit else 0);      # slack, or the knee bursts through a leg held at both ends
        t = Cloth(P, Q, F); t.put(s.m, mat, None if seen is None else t.P0[t.F][:, :, 2].mean(1) < s.foot+seen); return t
    # ---- trimmings
    def chest(s, c, y, z): y, z = np.broadcast_arrays(A(y, float), A(z, float)); O = np.stack([np.full(y.size, 1.), y.ravel(), z.ravel()], 1); R, N = c.shoot(O, np.tile([-1., 0, 0], (y.size, 1))); return R.reshape(*y.shape, 3), N.reshape(*y.shape, 3)
    def patch(s, c, left, right, mat, off=.003, n=9, thick=.002, puff=0): # between two lines of (y, z) points on the front
        a, b = A(left, float), A(right, float); t = np.linspace(0, 1, n)[None, :, None]; G = a[:, None]*(1-t)+b[:, None]*t; R, N = s.chest(c, G[..., 0], G[..., 1]); o = off+puff*np.sin(np.linspace(0, PI, n))[None, :, None]; X = R+N*o
        if np.isnan(X).any():
            bad = np.isnan(X).any(-1); good = np.argwhere(~bad)
            for i, j in np.argwhere(bad): g = good[((good-(i, j))**2).sum(1).argmin()]; X[i, j] = X[tuple(g)]
        return sheet(s.m, c, X, mat, thick=thick)
    def line(s, c, P, mat, r=.0016, off=.001): P = A(P, float); R, N = s.chest(c, P[:, 0], P[:, 1]); s.m.tube(c.carry(R+N*off), r, mat, 5)
    def button(s, c, y, z, r=.009, mat='black', off=.0):
        R, N = s.chest(c, [y], [z])
        if np.isnan(R).any(): return
        o, M = c.frame(R[0]+N[0]*off); g = Mesh(); g.lathe([(r, 0), (r*1.0, r*.25), (r*.8, r*.45), (0, r*(.62 if mat == 'brass' else .36))], mat, n=14); s.m.add(g, M@A([[0, 0, 1.], [0, 1, 0], [-1, 0, 0]])@np.diag([1, 1, 1]), o)
    def neck_ring(s, z, a, most=.066):                                             # radius of the neck at height z in direction a
        i = folk.base()[2][folk.skin_faces()[0]]; i = np.unique(i); P = s.X[i]; P = P[(abs(P[:, 1]) < .09*s.k) & (abs(P[:, 2]-z) < .012)]; c = A([s.neck[0]+(z-s.neck[2])*.25, 0]); v = P[:, :2]-c; t = np.arctan2(v[:, 1], v[:, 0]); r = np.hypot(*v.T); o = np.zeros(len(a))
        for k, b in enumerate(a): w = np.exp(-((np.angle(np.exp(1j*(t-b))))/.28)**2)+1e-9; o[k] = (w*r).sum()/w.sum()
        return c, np.minimum(o, most*s.k)
    def collar(s, mat='linen', h=.045, kind='stand', low=.0):           # shirt collar round the neck, moving with it
        a = np.linspace(.07, 2*PI-.07, 41); z0 = s.neck[2]-.022+low
        def at(z, off, back=.018): c, r = s.neck_ring(z, a); dz = back*(1-np.cos(a))/2; return np.stack([c[0]+(r+off)*np.cos(a), c[1]+(r+off)*np.sin(a), z+dz-.01], 1)
        R = [at(z0, .007), at(z0+h*.5, .007), at(z0+h, .008)]
        if kind == 'fold': R = [at(z0, .006), at(z0+h*.5, .006), at(z0+h, .007), at(z0+h+.002, .010), at(z0+h*.55, .013), at(z0-.004, .019)]; c = .012*np.exp(-((np.minimum(a, 2*PI-a)-.25)/.22)**2); R[-1][:, 2] -= c; R[-1][:, 0] += c*.3
        Y = s.follow(A(R)); s.m.grid(Y, mat); s.m.grid(Y-.0008*0, mat, flip=True)
        if kind == 'wing':
            for y in (-1, 1): p = s.follow(A([[(s.neck[0]+.066*s.k, y*.006, z0+h-.006)]*2, [(s.neck[0]+.070*s.k, y*.034, z0+h-.004), (s.neck[0]+.084*s.k, y*.020, z0+h-.030)]])); s.m.grid(p, mat); s.m.grid(p, mat, flip=True)
        return a, z0
    def follow(s, X, bones=None):                                       # rest points near the body, moved with the skin under them
        X = A(X, float); q = X.reshape(-1, 3); i = np.unique(folk.base()[2][folk.base()[4] == 'body']); W = fs.near_weights(q, s.X[i], s.p.W[i], 12); return s.skin(q, W).reshape(X.shape)
    def bow(s, mat='linen', z=None, w=.052):
        z = z or s.neck[2]+.018; g = Mesh()
        for y in (-1, 1): g.grid([[(.006*np.cos(t)*(1 if u > .2 else .4), y*(.004+w*u), (.006+.013*min(1, u*1.3))*np.sin(t)) for t in np.linspace(0, 2*PI, 13)] for u in np.linspace(0, 1, 7)], mat, flip=y < 0, closed=True)
        g.lathe([(0, -.008), (.007, -.006), (.008, 0), (.007, .006), (0, .008)], mat); c, r = s.neck_ring(z, A([0.])); o = s.follow([[c[0]+r[0]+.013, 0, z]])[0]; M = s.Q[0]['neck01']; s.m.add(g, M, o)
    def tie(s, c, mat, z1, w=.034, off=.006): z0 = s.neck[2]+.010; zs = np.linspace(z0, z1, 14); W = np.interp(zs, [z1, z1+.035, z1+.06, z0-.035, z0-.012, z0], [.002, w, w*.95, .012, .016, .010]); s.patch(c, np.stack([-W, zs], 1), np.stack([W, zs], 1), mat, off, 7, puff=.003)
    def front(s, c, open_z, shirt='linen', lapel=None, tie=None, width=.050, step=True, dress=False, collar_h=.030, top=None):
        """The V of a coat: shirt front down to open_z, tie, lapels with their notch, collar falling round the neck."""
        k = s.k; zn = s.neck[2]-.005; zs = np.linspace(zn, open_z, 16); t = np.linspace(0, 1, 16); V = .058*k*(1-t**1.25)+.001
        if shirt: s.patch(c, np.stack([-V-.012, zs], 1), np.stack([V+.012, zs], 1), shirt, .0022, 11)
        if tie: s.tie(c, tie, open_z-.01)
        if lapel:
            for y in (-1, 1): a = np.stack([y*V, zs], 1); wd = np.interp(t, [0, .22, .30, .33, .45, 1], [.030, width*.90, width*1.10, width*1.16, width, .004]); b = np.stack([y*(V+wd*k), zs+np.interp(t, [0, .3, 1], [-.012, .008, 0])], 1); s.patch(c, a, b, lapel, .0062, 8, .003, puff=.002)
            s.fall(c, lapel, .036*k, collar_h)
    def fall(s, c, mat, w=.04, h=.03, gap=.60, off=.007, end=None):     # coat collar: stands at the neck, falls over on the shoulders
        a = np.linspace(gap, 2*PI-gap, 37); z0 = s.neck[2]+.004; b = (1-np.cos(a))/2; cc, r = s.neck_ring(z0+.02, a); u = np.stack([np.cos(a), np.sin(a)], 1); g = lambda off, z: np.concatenate([cc+u*(r+off)[:, None], np.broadcast_to(z, a.shape)[:, None]], 1); top = z0-.010+h*b*1.5; I, O = g(.013, top-.02), g(.015, top); K = g(.022, top+.001); rows = [s.follow(I), s.follow(O), s.follow(K)]; fa = []
        pr, st = None, w*.24
        for j in np.linspace(.35, 1, 4):
            q = g(.024+w*j, top+.06); R, N = c.shoot(q+A([0, 0, .25]), np.tile([0, 0, -1.], (len(a), 1)))
            for i in range(len(a)):
                lost = np.isnan(R[i]).any()
                if pr is None:
                    if lost or q[i, 2]-R[i, 2] > .12: R[i] = q[i]-A([0, 0, .07]); lost = True
                elif lost or np.linalg.norm(R[i]-pr[i]) > 1.7*st: R[i] = pr[i]+A([0, 0, -st*1.1])+A([*u[i], 0])*.004; lost = True
                if lost: h = c.tree.find_nearest(Vector(R[i])); R[i] = h[0]; N[i] = c.normal0(h[0], h[2])
            pr = R; fa.append(c.carry(R+N*off))
        Y = A(rows+fa); s.m.grid(Y, mat); N = norm(np.cross(np.gradient(Y, axis=1), np.gradient(Y, axis=0))); s.m.grid(Y-N*.003, mat, flip=True); return Y
    def cuffs(s, c, mat='linen', out=.012, r0=.0):                       # shirt cuffs showing below the sleeves
        for a in 'RL': w = s.p.H['wrist.'+a]; d = norm(w-s.p.H['lowerarm01.'+a]); R = s.ring_at(w+d*.012, d, .006); R2 = s.ring_at(w+d*(.030+out), d, .007); Y = s.follow(A([R, R2])); s.m.grid(Y, mat); s.m.grid(Y, mat, flip=True)
    def ring_at(s, o, d, off, n=17): i = np.unique(folk.base()[2][folk.base()[4] == 'body']); P = s.X[i]; h = (P-o)@d; k = (abs(h) < .012) & (np.linalg.norm(P-o, axis=1) < .07); q = P[k]-o; u = norm(np.cross(d, [1, 0, 0])); v = np.cross(d, u); R = np.hypot(q@u, q@v); R = np.quantile(R, .8)+off; t = np.linspace(0, 2*PI, n); return o+R*(np.cos(t)[:, None]*u+np.sin(t)[:, None]*v)
    def beads(s, c, P, r=.0042, mat='porcelain'):
        P = A(P, float); R, N = s.chest(c, P[:, 0], P[:, 1]); Y = c.carry(R+N*r)
        for o in Y[~np.isnan(R).any(1)]: s.m.lathe([(0, -r), (r*.75, -r*.66), (r, 0), (r*.75, r*.66), (0, r)], mat, o, 8)
    def rings(s, c, mat, n, w=.006, up=.03):                            # braid round the sleeves
        for a in 'RL':
            e = s.p.H['lowerarm01.'+a]; wr = s.p.H['wrist.'+a]; d = norm(wr-e); u = norm(np.cross(d, [1, 0, 0])); v = np.cross(d, u); t = np.linspace(0, 2*PI, 33)
            for j in range(n):
                G = []
                for q in (0, 1): o = wr-d*(up+j*w*2.1+q*w)+d*.028; D = np.cos(t)[:, None]*u+np.sin(t)[:, None]*v; R, N = c.shoot(o+D*.20, -D); bad = np.isnan(R).any(1); R[bad] = (o+D*.045)[bad]; N[bad] = D[bad]; G.append(c.carry(R+N*.0016))
                s.m.grid(A(G), mat); s.m.grid(A(G), mat, flip=True)
    def belt(s, c, mat, z, h=.05, off=.003, slope=0):
        a = np.linspace(0, 2*PI, 61); G = []
        for q in np.linspace(0, 1, 4): zz = z-h/2+h*q+slope*np.cos(a); D = np.stack([np.cos(a), np.sin(a), 0*a], 1); o = np.stack([np.full(len(a), s.p.H['spine04'][0]+.01), 0*a, zz], 1); R, N = c.shoot(o, D); bad = np.isnan(R).any(1) | (abs(R[:, 1]) > .24*s.k); R[bad] = (o+D*.15)[bad]; G.append(c.carry(R+norm(D)*off))
        s.m.grid(A(G), mat, closed=True); return A(G)
    # ---- head
    def head(s):
        sp = s.sp; F, reg = folk.skin_faces(); V, T, BF, FT, _ = folk.base(); hide = sp.get('gloves') or sp.get('nohands'); k = reg != 'hand' if hide else np.ones(len(F), bool); F, reg = F[k], reg[k]; N = fs.quad_normals(s.X1, BF[folk.base()[4] == 'body'][:, ::-1]); m = Mesh(); m.quads(s.X1[BF[F]][:, ::-1], 'skin_'+sp['skin'], N[BF[F]][:, ::-1], folk.atlas_uv(T[FT[F]], reg)[:, ::-1])
        if sp.get('gloves'): i = folk.shown()[1]; G = BF[i]; m.quads((s.X1+N*.0015)[G][:, ::-1], sp['gloves'], N[G][:, ::-1])
        s.m.add(m); D = ROOT/'Assets/mhs'; s.part(D/'eyes/high-poly/high-poly.mhclo', 'eye_'+sp.get('eye', 'blue'), alpha=iris); s.part(D/f'eyelashes/eyelashes0{1 if s.male else 2}/eyelashes0{1 if s.male else 2}.mhclo', 'lash'); b = sp.get('brow', '010' if s.male else '006'); s.part(D/f'eyebrows/eyebrow{b}/eyebrow{b}.mhclo', f'brow_{b}_{sp.get("haircol", "brown")}')
        i = np.unique(BF[F[reg == 'head']]); H = s.X[i]; e = s.X[np.unique(BF[F[reg == 'ear']])]; s.ear = e[:, 2].max(); s.zh = s.ear+.012*s.k; b = H[abs(H[:, 2]-s.zh) < .012]; s.hx = (b[:, 0].min()+b[:, 0].max())/2; s.ha, s.hb = np.ptp(b[:, 0])/2, np.ptp(b[:, 1])/2; s.top = H[:, 2].max(); s.hc = A([s.hx, 0, s.zh])
    def part(s, path, mat, edit=None, both=False, alpha=None):
        P, T, F, FT, I, K = folk.clo(path, s.V); X = P@folk.TO.T; W = np.einsum('ij,ijk->ik', K, s.p.W[I]); W /= np.maximum(W.sum(1, keepdims=True), 1e-6)
        keep = np.ones(len(F), bool)
        if edit: X, keep = edit(X, F)
        Y = s.skin(X, W); N = fs.quad_normals(Y, F[:, ::-1]); F, FT = F[keep], FT[keep]; k = np.ones(len(F), bool) if alpha is None else alpha(T[FT].mean(1)); F, FT = F[k], FT[k]; U = T[FT].copy(); U[..., 1] = 1-U[..., 1];
        if mat[:5] == 'hair_':
            Y, F, U = finer(Y, F, U); bf = folk.base()[2][folk.base()[4] == 'body'][:, ::-1]; u, i = np.unique(bf, return_inverse=True); tr = BVHTree.FromPolygons(s.X1[u].tolist(), i.reshape(-1, 4).tolist())
            for j, p in enumerate(Y):                                   # nowhere under the scalp
                q, n, _, d = tr.find_nearest(Vector(p), .08)
                if q is not None and (Vector(p)-q).dot(n) < .0016: Y[j] = A(q)+A(n)*.0016
                if q is not None and mat[5:10] == 'short' and d > .018: Y[j] = A(q)+(A(p)-A(q))*(.018+(d-.018)*.4)/d      # combed down with pomade, as men wore it
            N = fs.quad_normals(Y, F[:, ::-1])
        s.m.quads(Y[F][:, ::-1], mat, N[F][:, ::-1], U[:, ::-1])
        if both: s.m.quads(Y[F], mat, -N[F], U)
        return Y
    def hair(s, hat=False):
        kind = s.sp.get('hair')
        if not kind: return
        D = ROOT/f'Assets/mhs/hair/{kind}'; mat = f'hair_{kind}_{s.sp.get("haircol", "brown")}'
        def edit(X, F):
            X = X.copy(); keep = np.ones(len(F), bool); c = X[F].mean(1)
            if kind == 'ponytail01': back = s.hx-s.ha; tail = (X[:, 0] < back-.022) | ((X[:, 2] < s.zh-.10*s.k) & (X[:, 0] < back+.02)); keep = ~tail[F].any(1)
            if hat: r = np.hypot((X[:, 0]-s.hx)/(s.ha+.0015), X[:, 1]/(s.hb+.0015)); h = np.clip((X[:, 2]-s.zh+.022)/.016, 0, 1); q = np.where(r > 1, 1+(1/np.maximum(r, 1)-1)*h, 1); X[:, 0] = s.hx+(X[:, 0]-s.hx)*q; X[:, 1] *= q; X[:, 2] = np.where(X[:, 2] > s.top-.004, s.top-.004, X[:, 2]); keep &= X[F][:, :, 2].max(1) < s.top-.012
            return X, keep
        s.part(D/f'{kind}.mhclo', mat, edit)
        if kind == 'ponytail01' and s.sp['wear'] != 'sleep' and s.sp.get('hat') != 'shawl': s.bun(mat)      # a shawl hides it
    def bun(s, mat):                                                    # the long hair coiled at the back of the head: a rope of strands wound into a knot
        o = A([s.hx-s.ha-.012, 0, s.zh+.004]); t = np.linspace(0, 1, 90); a = t*2*PI*2.6; r = .040*(1-t)**.8+.006; x = -.012-.026*t**1.5; P = np.stack([o[0]+x, o[1]+r*np.cos(a), o[2]+r*np.sin(a)], 1); R = np.interp(t, [0, .06, .8, 1], [.006, .0165, .015, .006]); q = norm(np.gradient(P, axis=0)); u = norm(np.cross(q, [1, 0, 0])); v = np.cross(q, u); b = np.linspace(0, 2*PI, 15); G = [[P[i]+R[i]*(1+.10*np.sin(5*w+i*.45))*(np.cos(w+i*.10)*u[i]+np.sin(w+i*.10)*v[i]) for w in b] for i in range(len(P))]
        U = np.stack(np.meshgrid(np.linspace(.12, .30, len(b)), np.linspace(.75, .25, len(P))), -1); Y = s.rigid(A(G)); s.m.grid(Y, 'hairknot_'+s.sp.get('haircol', 'brown'), np.stack(np.meshgrid(np.linspace(0, .10, len(b)), np.linspace(0, 1.1, len(P))), -1), closed=True)
    def lifebelt(s, c):                                                 # canvas waistcoat with cork blocks, tied at the sides
        k = s.k; z0 = s.neck[2]-.135*k; M = s.Q[0]['spine02']; n = 13; w, h, d = .066, .056, .031; sup = lambda v, p: np.sign(v)*abs(v)**p
        for sd in (1, -1):
            for i in range(3):
                for y in (-1, 1):
                    z = z0-i*.122*k; O = A([[sd, y*.078*k, z]]); R, N = c.shoot(O, A([[-sd, 0, 0.]]))
                    if np.isnan(R).any(): continue
                    nn = norm(N[0]*.6+A([sd, 0, 0])); o = s.rigid(R[0]+nn*(d*.95+.004), 'spine02'); u = norm(np.cross([0, 0, 1], nn)); v = np.cross(nn, u); B = M@np.stack([nn, u, v], 1); t, f = np.linspace(-PI, PI, 25), np.linspace(-PI/2, PI/2, 13); G = [[o+B@A([sup(np.sin(b), .6)*d, sup(np.cos(b), .35)*sup(np.cos(a), .35)*w*k, sup(np.cos(b), .35)*sup(np.sin(a), .35)*h*k]) for a in t] for b in f]; s.m.grid(G, 'canvas', closed=True)
        for y in (-1, 1):                                               # shoulder straps and the tapes round the waist
            G = []
            for e in (-.024, 0, .024):
                row = []
                for t in np.linspace(.15, PI-.15, 17): D = norm(A([np.cos(t), y*.25*np.sin(t), np.sin(t)])); q = A([s.neck[0]-.01, y*(.105*k+e), s.neck[2]-.13*k]); R, N = c.shoot([q+D*.35], [-D]); row.append(c.carry(R+N*.006)[0] if not np.isnan(R).any() else row[-1] if row else c.carry([q+D*.1])[0])
                G.append(row)
            s.m.grid(A(G), 'canvas', flip=y > 0); s.m.grid(A(G), 'canvas', flip=y < 0)
        s.belt(c, 'canvas', z0-.20*k, .022, .006)
    def shawl(s, mat, size=1.05, col=()):                               # a square cloth laid over head and shoulders, its front edge at the forehead
        n = 54; H = s.rigid(s.hc); top = s.rigid([[s.hx, 0, s.top]])[0]; x1 = H[0]+s.ha*.72; g = np.linspace(0, 1, n); P = np.stack(np.meshgrid(x1-size*g, size*(g-.5), indexing='ij'), -1).reshape(-1, 2); P = np.concatenate([P, np.full((len(P), 1), top[2]+.016)], 1); I = np.arange(n*n).reshape(n, n); F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); F = F if quad_up(P, F) else F[:, ::-1]
        V, T, BF, FT, _ = folk.base(); bf = BF[folk.base()[4] == 'body'][:, ::-1]; u, i = np.unique(bf, return_inverse=True); hp = np.clip((s.X1[u][:, 2]-H[2]+.10)/.05, 0, 1); B = s.X1[u]+fs.quad_normals(s.X1[u], i.reshape(-1, 4))*(.012*hp)[:, None]; pin = np.zeros(len(P)); tr = BVHTree.FromPolygons(B.tolist(), i.reshape(-1, 4).tolist())
        for j in range(-4, 5):
            a = I[0, n//2+j]; h = tr.ray_cast(Vector((P[a, 0], P[a, 1], top[2]+.3)), Vector((0, 0, -1))); pin[a] = 1
            if h[0] is not None: P[a, 2] = h[0][2]+.007
        for r in range(1, 8): w = 1-r/8; P[I[r], 2] = P[I[r], 2]*(1-w)+P[I[0, n//2], 2]*w
        f = OUT/f'{s.name}_shawl.npz'; h = repr((len(P), [round(float(v), 2) for v in (*H, *top, size, s.X1.mean(), *[c.P1.mean() for c in col])], s.sp.get('again', 0), .012))
        if f.exists() and str(np.load(f)['h']) == h: Q = np.load(f)['Q'].astype(float)
        else: Q = fs.fall(P, F, [(B, i.reshape(-1, 4))]+[(c.P1, c.F) for c in col], pin); np.savez_compressed(f, Q=Q.astype(np.float32), h=h)
        c = Cloth(P, Q, F); c.put(s.m, mat, thick=.002); return c
    def rigid(s, X, bone='head'): X = A(X, float); return ((X.reshape(-1, 3)-s.p.H[bone])@s.Q[0][bone].T+s.Q[1][bone]).reshape(X.shape)
    def hat(s, g, band, tilt=0, drop=.0, fit=.006, z0=0., cx=0.):      # g: hat as modelled standing on a table, brim down; band: half length and half width of its crown
        a, w = band; fx, fy = (s.ha+fit)/a, (s.hb+fit)/w; zt = g.arrays()[0][..., 2].max(); fz = max((fx+fy)/2, (s.top+.012-(s.zh+.006-drop))/max(zt-.004, .01)) if zt < .09 else (fx+fy)/2; M = s.Q[0]['head']@roty(np.radians(tilt))@np.diag([fx, fy, fz]); o = s.rigid([[s.hx, 0, s.zh+.006-drop]])[0]; s.m.add(g, M, o-M@A([cx, 0, z0]))
    def strands(s, test, n, length, flow, mat, droop=.3, w=.00018, seed=0, lift=.15):   # single hairs rooted in the skin: moustaches, beards, whiskers
        V, T, BF, FT, _ = folk.base(); F, reg = folk.skin_faces(); F = F[reg == 'head']; X = s.X; q = np.random.default_rng(seed); c = X[BF[F]].mean(1); d = s.density(c, test); Q = BF[F][d > 0][:, ::-1]; d = d[d > 0]; a = np.linalg.norm(np.cross(X[Q[:, 2]]-X[Q[:, 0]], X[Q[:, 3]]-X[Q[:, 1]]), axis=1)*d; i = q.choice(len(Q), n, p=a/a.sum()); u, v = q.random((2, n, 1)); P = X[Q[i]]; r = P[:, 0]*(1-u)*(1-v)+P[:, 1]*u*(1-v)+P[:, 2]*u*v+P[:, 3]*(1-u)*v; N = fs.quad_normals(X, BF[folk.base()[4] == 'body'][:, ::-1]); nn = norm(N[Q[i]].mean(1)); f = flow(r, nn); f = norm(f+q.normal(0, .16, f.shape)); L = length*q.uniform(.6, 1.1, (n, 1)); pts = [r-nn*.001]; dr = norm(f*(1-lift)+nn*lift); pos = r
        for j in range(5): pos = pos+dr*L/5; dr = norm(dr+f*.25+A([0, 0, -droop*.25])+q.normal(0, .07, f.shape)); pts.append(pos)
        K = s.rigid(A(pts)); K = K.transpose(1, 0, 2); t = norm(np.gradient(K, axis=1)); side = norm(np.cross(t, s.Q[0]['head']@A([.3, .2, .9]))); up = np.cross(t, side); R = w*q.uniform(.7, 1.2, (n, 1, 1))*np.linspace(1, .25, 6)[None, :, None]; C = [K+R*(np.cos(g)*side+np.sin(g)*up) for g in (0, 2.094, 4.189)]; D = [np.cos(g)*side+np.sin(g)*up for g in (0, 2.094, 4.189)]
        for g in range(3): e = (g+1) % 3; qd = np.stack([C[g][:, :-1], C[e][:, :-1], C[e][:, 1:], C[g][:, 1:]], 2).reshape(-1, 4, 3); nd = np.stack([D[g][:, :-1], D[e][:, :-1], D[e][:, 1:], D[g][:, 1:]], 2).reshape(-1, 4, 3); cr = np.cross(qd[:, 2]-qd[:, 0], qd[:, 3]-qd[:, 1]); fl = (cr*nd.mean(1)).sum(1) < 0; qd[fl], nd[fl] = qd[fl][:, ::-1], nd[fl][:, ::-1]; s.m.quads(qd, mat, nd)
    def density(s, c, test): return A([test(p) for p in c], float)
    def moustache(s, kind='full', col='brown', seed=0):
        mo = s.p.H['oris05'] if 'oris05' in s.p.H else s.p.H['jaw']; V, T, BF, FT, _ = folk.base(); u = T[FT].mean(1); F, reg = folk.skin_faces(); H = s.X[np.unique(BF[F[reg == 'head']])]; fx = H[abs(H[:, 1]) < .012*s.k]; f0 = fx[(fx[:, 2] < s.zh-.03)]; nose = f0[f0[:, 0].argmax()]; lip = s.p.H['oris01'][2] if 'oris01' in s.p.H else nose[2]-.03; s.nose = nose; s.lipz = min(lip, nose[2]-.018); k = s.k; zl, zn = s.lipz+.006, nose[2]-.007
        test = lambda p: 1. if zl < p[2] < zn+.002 and abs(p[1]) < .026*k and p[0] > nose[0]-.040*k else 0.
        L = dict(full=(1700, .012, .5), thin=(1100, .007, .3), long=(2200, .017, .3), waxed=(1600, .016, -.25))[kind]; flow = lambda r, n: norm(n*.55*(1-np.clip(abs(r[:, 1:2])/.010, 0, 1))+np.stack([-.25*np.clip(abs(r[:, 1])/.010, 0, 1), np.clip(r[:, 1]/.007, -1, 1), -.55+.0*r[:, 0]-(L[2]-.5)*.4], 1)); s.strands(test, L[0], L[1], flow, 'whisker_'+col, L[2], seed=seed)
    def beard(s, col='grey', n=11000, length=.026, seed=1):
        s.moustache('full', col, seed); no = s.nose; z = s.lipz; k = s.k; jaw = s.p.H['jaw'][0]
        def test(p):
            y = abs(p[1])/k; side = p[2] < z+.005+.055*k*np.clip((y-.030)/.035, 0, 1); lip = y < .024 and z-.012*k < p[2]
            return 1. if side and not lip and p[2] > z-.070*k and p[0] > s.hx+.002 and p[2] < s.ear-.01 else 0.
        s.strands(test, n, length, lambda r, n: norm(n*.35+A([.10, 0, -1.])), 'whisker_'+col, .35, seed=seed+5, lift=.25)
    def shoes(s, kind='shoes03', mat=None): Y = s.part(ROOT/f'Assets/mhs/clothes/{kind}/{kind}.mhclo', mat or 'shoe_'+kind[-2:]); s.floor = Y[:, 2].min()
    def sleep(s, bed, z, x0, x1, y0, y1, drop, mat, roll=0.):           # lying in a bed of the ship, the blanket up to the chin; z: top of the mattress, the head towards -x
        B = Mesh.read(ROOT/f'build/mesh/{bed}.tmesh'); T = B.arrays()[0]; T = T[(T[..., 2].min(1) < z+.42) & (T[..., 2].max(1) > z-.25)]; U, I = np.unique(T.reshape(-1, 3).round(4), axis=0, return_inverse=True); I = I.reshape(-1, 3); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 2] != I[:, 0])]; tr = BVHTree.FromPolygons(U.tolist(), I.tolist())
        V, _, BF, _, _ = folk.base(); bf = BF[folk.base()[4] == 'body'][:, ::-1]; u, i = np.unique(bf, return_inverse=True); i = i.reshape(-1, 4); X = s.X1[u]; hd = s.X[u][:, 2] > s.neck[2]+.075*s.k; c = X[hd].mean(0); cy = (y0+y1)/2; a = np.radians(roll); R0 = A([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])@A([[0, 0, -1.], [0, 1, 0], [1, 0, 0]])
        def under(P): return A([(lambda h: h[0][2] if h[0] is not None else z)(tr.ray_cast(Vector((float(np.clip(p[0], x0+.02, x1-.02)), float(np.clip(p[1], y0+.02, y1-.02)), z+.42)), Vector((0, 0, -1)))) for p in P])
        def lie(t):                                                     # the head sinks into the pillow, the trunk comes down to the mattress
            M = A([[np.cos(t), 0, np.sin(t)], [0, 1, 0], [-np.sin(t), 0, np.cos(t)]])@R0; Y = (X-c)@M.T; Y[:, 0] += x0+.225; Y[:, 1] += cy; k = np.where(hd)[0][::7]; dz = (under(Y[k])-Y[k][:, 2]).max()-.022; Y[:, 2] += dz; j = np.where(~hd & (Y[:, 0] > x0+.62))[0][::23]; return M, A([x0+.225, cy, dz])-M@c, Y, (Y[j][:, 2]-under(Y[j])).min()
        lo, hi = -.05, .5
        for _ in range(9): t = (lo+hi)/2; lo, hi = (t, hi) if lie(t)[3] > -.012 else (lo, t)
        M, o, Y, _ = lie(t); nk = M@s.rigid([s.neck])[0]+o; xt = nk[0]-.030; nx, ny = int((x1-.01-xt)/.018), int((y1-y0+2*drop)/.018); G = np.stack(np.meshgrid(np.linspace(xt, x1-.01, nx), np.linspace(y0-drop, y1+drop, ny), indexing='ij'), -1).reshape(-1, 2); G = np.concatenate([G, np.full((len(G), 1), max(Y[~hd][:, 2].max(), z+.10)+.03)], 1)
        J = np.arange(nx*ny).reshape(nx, ny); F = np.stack([J[:-1, :-1], J[1:, :-1], J[1:, 1:], J[:-1, 1:]], -1).reshape(-1, 4); F = F if quad_up(G, F) else F[:, ::-1]; f = OUT/f'{s.name}_blanket.npz'; h = repr(('bare', nx, ny, bed, z, drop, [round(float(v), 2) for v in (*o, *M.ravel(), Y.mean())], s.sp.get('again', 0)))
        if f.exists() and str(np.load(f)['h']) == h: Q = np.load(f)['Q'].astype(float)
        else: Q = fs.fall(G, F, [(Y, i), (U, I)], np.zeros(len(G)), frames=75, mass=.45, bend=1.2); OUT.mkdir(parents=True, exist_ok=True); np.savez_compressed(f, Q=Q.astype(np.float32), h=h)
        Q = fs.smooth(Q, F, 2); up = np.zeros(len(Q))                                                           # what the bed still shows through is pushed under again
        for a_, p_ in enumerate(Q): h_ = tr.ray_cast(Vector((float(p_[0]), float(p_[1]), float(p_[2])+.07)), Vector((0, 0, -1))); up[a_] = max(0, h_[0][2]+.014-p_[2]) if h_[0] is not None else 0
        up = up.reshape(nx, ny); e_ = np.pad(up, 1, mode='edge'); up = np.maximum.reduce([e_[1+i_:nx+1+i_, 1+j_:ny+1+j_] for i_ in (-1, 0, 1) for j_ in (-1, 0, 1)]); Q = Q.reshape(nx, ny, 3); Q[..., 2] += up; m = Mesh(); uv = np.stack(np.meshgrid(np.arange(ny)*.018, np.arange(nx)*.018), -1); m.grid(Q, mat, uv, flip=not grid_up(Q)); m.grid(Q-[0, 0, .006], mat, uv, flip=grid_up(Q)); [m.tube(e, .005, mat, 6) for e in (Q[:, 0], Q[:, -1], Q[-1])]
        du, dv = np.gradient(Q, axis=0), np.gradient(Q, axis=1); N = norm(np.cross(du, dv)); N = N if np.median(N[..., 2]) > 0 else -N; w = int(.17/.018); S = Q[:w]+N[:w]*np.linspace(.011, .008, w)[:, None, None]; S = np.concatenate([Q[:1]-N[:1]*.004+[-.008, 0, 0], Q[:1]+N[:1]*.004+[-.012, 0, 0], S]); m.grid(S, 'linen', uv[:len(S)], flip=not grid_up(S[3:])); m.tube(S[-1], .0035, 'linen', 6)     # the sheet turned down over it
        bp, bf_, bw = s.B; yb = s.skin(bp+fs.quad_normals(bp, bf_)*.006, bw); zc_ = bp[bf_][..., 2]; kb = (zc_.max(1) < s.neck[2]+.045*s.k) & (zc_.min(1) > s.neck[2]-.17*s.k); nb = fs.quad_normals(yb, bf_); s.m.quads(yb[bf_[kb]], 'linen', nb[bf_[kb]])       # a nightshirt
        s.collar(kind='fold', mat='linen')
        s.lay = (M, o, m, float(np.median(Q[int(.28/.018), ny//2-4:ny//2+5, 2])))
    def write(s):                                                       # seated: the floor lies where the seat is as high as a chair, short legs dangle
        own = ('skin_', 'hair', 'brow_', 'lash', 'eye_', 'whisker_', 'shoe_'); s.m.mats = [k if k.startswith(own) else 'folk_'+k for k in s.m.mats]; P = s.m.arrays()[0].reshape(-1, 3)
        if s.lay:
            M, o, b, zc = s.lay; b.mats = ['folk_'+k for k in b.mats]; m = Mesh(); m.add(s.m, M, o); m.add(b); n = m.write(ROOT/f'build/mesh/folk_{s.name}.tmesh', nocoll=True); p = m.arrays()[0].reshape(-1, 3); info = dict(neck=[0, 0, round(zc+.26, 3)], head=[0, 0, 1], lo=[round(float(x), 3) for x in p.min(0)], hi=[round(float(x), 3) for x in p.max(0)], sit=False, sleep=True, bed=s.sp['bed'][0], seat=0, tris=int(n), mats=m.mats); (OUT/f'{s.name}.json').write_text(json.dumps(info)); return info
        z = min(s.floor, s.seat_fl+s.seat_z-folk.SEAT) if s.pose.sit else s.floor; O = A([0, 0, z]); s.seat_z = s.seat_fl+s.seat_z-z if s.pose.sit else 0; m = Mesh(); m.add(s.m, None, -O); H = s.rigid([s.p.H['head']])[0]-O; n = m.write(ROOT/f'build/mesh/folk_{s.name}.tmesh', nocoll=True); lo, hi = m.arrays()[0].reshape(-1, 3).min(0), m.arrays()[0].reshape(-1, 3).max(0)
        info = dict(neck=[round(float(x), 4) for x in H], head=[round(float(x), 4) for x in s.Q[0]['head'][:, 0]], lo=[round(float(x), 3) for x in lo], hi=[round(float(x), 3) for x in hi], sit=bool(s.pose.sit), seat=round(float(getattr(s, 'seat_z', 0)), 3), tris=int(n), mats=m.mats, hands={a: [round(float(x), 4) for x in s.Q[1]['wrist.'+a]-O] for a in 'RL'}); (OUT/f'{s.name}.json').write_text(json.dumps(info)); return info
@__import__('functools').lru_cache(None)
def clear():                                                            # the see-through cornea of the eyes: where the eye texture is transparent
    im = bpy.data.images.load(str(ROOT/'Assets/mhs/eyes/materials/blue_eye.png')); w, h = im.size; a = np.zeros(w*h*4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[..., 3]
def iris(c): a = clear(); return a[np.clip((c[:, 1]*len(a)).astype(int), 0, len(a)-1), np.clip((c[:, 0]*len(a)).astype(int), 0, len(a)-1)] > .5
def quad_up(P, F): return np.cross(P[F[0, 2]]-P[F[0, 0]], P[F[0, 3]]-P[F[0, 1]])[2] > 0
def grid_up(G): a, b = len(G)//2, G.shape[1]//2; return np.cross(G[min(a+1, len(G)-1), b]-G[a-1, b], G[a, b+1]-G[a, b-1])[2] < 0
def u3(u): return np.concatenate([u, 0*u[:, :1]], 1)
if __name__ == '__main__' and '--' in sys.argv:
    import folk_cast
    for n in sys.argv[sys.argv.index('--')+1:]:
        t = time.time(); p = Person(n, folk_cast.CAST[n]); folk_cast.dress(p); i = p.write(); print(f'FOLK {n}: {i["tris"]} triangles, {i["hi"][2]:.2f} m high, {time.time()-t:.0f} s', flush=True)
