"""Clothes for the people of folk.py: cut around the body at rest, then draped by Blender's cloth solver while the body moves into its pose. Run inside Blender:
  blender -b -P Tools/folk_sim.py -- name [name ...]      writes build/folk/<name>.npz
Garments are (points, faces) at rest in our axes; trimmings (collar, lapels, buttons, belts) are laid on the cloth at rest and carried along by it."""
import sys, pathlib, time
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(ROOT/'Tools')]
import numpy as np, bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import folk
from folk import A, norm
OUT = ROOT/'build/folk'; Z = A([0, 0, 1.])
def quad_normals(P, F): n = norm(np.cross(P[F[:, 2]]-P[F[:, 0]], P[F[:, 3]]-P[F[:, 1]])); N = np.zeros_like(P); [np.add.at(N, F[:, i], n) for i in range(4)]; return norm(N)
def smooth(P, F, n, k=.5, hold=None):                                  # Laplacian, borders kept
    E = np.concatenate([F[:, [i, (i+1) % 4]] for i in range(4)]); E = np.unique(np.sort(E, 1), axis=0); D = np.zeros(len(P)); np.add.at(D, E.ravel(), 1); P = P.copy(); H = np.zeros(len(P), bool) if hold is None else hold
    for _ in range(n):
        S = np.zeros_like(P); np.add.at(S, E[:, 0], P[E[:, 1]]); np.add.at(S, E[:, 1], P[E[:, 0]]); Q = P+(S/np.maximum(D, 1)[:, None]-P)*k; P = np.where(H[:, None], P, Q)
    return P
class Cut:                                                              # a garment being cut: bmesh round the body at rest, with the skin weights of the body under it
    def __init__(s, X, W, F): s.b = bmesh.new(); s.X, s.W = X, W; u, i = np.unique(F, return_inverse=True); v = [s.b.verts.new(X[k]) for k in u]; s.b.verts.ensure_lookup_table(); [s.b.faces.new([v[k] for k in f]) for f in i.reshape(-1, 4) if len(set(f)) == 4]; s.b.normal_update()
    def trim(s, co, no):                                                # keep the side away from no
        g = s.b.verts[:]+s.b.edges[:]+s.b.faces[:]; bmesh.ops.bisect_plane(s.b, geom=g, plane_co=co, plane_no=no, clear_outer=True); return s
    def rim(s, test):                                                   # ordered border loop whose vertices satisfy test
        E = [e for e in s.b.edges if e.is_boundary and all(test(v.co) for v in e.verts)]; N = {}
        for e in E: a, b = e.verts; N.setdefault(a, []).append(b); N.setdefault(b, []).append(a)
        if not N: return []
        a = next(iter(N)); L = [a]; p = None
        while True:
            n = [v for v in N[L[-1]] if v is not p]; p = L[-1]
            if not n or n[0] is a: return L
            L.append(n[0])
            if len(L) > 5000: return L
    def drop(s, L, rows):                                               # hang rings from the border loop L; rows: (z, centre x, half depth, half width) the shape eases into an oval
        P = A([v.co[:] for v in L]); c = P.mean(0); t = np.arctan2(P[:, 1]-c[1], P[:, 0]-c[0]); R = np.hypot(P[:, 0]-c[0], P[:, 1]-c[1]); z0 = P[:, 2].mean(); z1 = rows[-1][0]; prev = L; f0 = P[1]-P[0]; n = len(L)
        up = [None]*n
        step = .02; zs = np.linspace(z0, z1, max(2, int((z0-z1)/step)))[1:]; rz = A([z0]+[r[0] for r in rows]); g = lambda j, z, a0: np.interp(-z, -rz, [a0]+[r[j] for r in rows]); d0, w0 = np.ptp(P[:, 0])/2, np.ptp(P[:, 1])/2
        for z in zs:
            k = np.clip((z0-z)/.16, 0, 1); k = k*k*(3-2*k); cx, d, w = g(1, z, c[0]), g(2, z, d0), g(3, z, w0); r = 1/np.sqrt((np.cos(t)/d)**2+(np.sin(t)/w)**2); r0 = R*np.minimum(d/d0, w/w0); q = r0*(1-k)+r*k
            new = [s.b.verts.new((cx+q[i]*np.cos(t[i]), c[1]+q[i]*np.sin(t[i]), z)) for i in range(n)]
            for i in range(n): j = (i+1) % n; s.b.faces.new((prev[i], prev[j], new[j], new[i]))
            prev = new
        bmesh.ops.recalc_face_normals(s.b, faces=s.b.faces[:]); return s
    def done(s, ease, cuts=1, soft=6):                                  # widened by ease(points) along the normals, refined; returns points, faces, weights
        n = [f for f in s.b.faces if len(f.verts) > 4]; bmesh.ops.triangulate(s.b, faces=n) if n else 0
        s.b.verts.index_update(); P = A([v.co[:] for v in s.b.verts]); F = A([[v.index for v in f.verts]+[f.verts[-1].index]*(4-len(f.verts)) for f in s.b.faces]); rim = np.zeros(len(P), bool); rim[[v.index for v in s.b.verts if v.is_boundary]] = True
        N = quad_normals(P, F); cen = P[F].mean(1); out = ((cen-P.mean(0))*np.cross(P[F[:, 2]]-P[F[:, 0]], P[F[:, 3]]-P[F[:, 1]])).sum()
        if out < 0: F = F[:, ::-1]; N = -N
        P = smooth(P+N*ease(P)[:, None], F, soft, .5, rim); me = bpy.data.meshes.new('cut'); me.from_pydata(P.tolist(), [], [list(dict.fromkeys(f)) for f in F.tolist()]); b = bmesh.new(); b.from_mesh(me)
        for _ in range(cuts): bmesh.ops.subdivide_edges(b, edges=b.edges[:], cuts=1, use_grid_fill=True, smooth=.6)
        b.verts.index_update(); P = A([v.co[:] for v in b.verts]); F = A([[v.index for v in f.verts]+[f.verts[-1].index]*(4-len(f.verts)) for f in b.faces]); b.free(); bpy.data.meshes.remove(me)
        return P, F, near_weights(P, s.X, s.W)
def near_weights(P, X, W, k=6):
    from mathutils.kdtree import KDTree
    t = KDTree(len(X)); [t.insert(x, i) for i, x in enumerate(X)]; t.balance(); O = np.zeros((len(P), W.shape[1]), np.float32)
    for j, p in enumerate(P):
        r = t.find_n(p, k); w = A([1/(d+.004)**2 for _, _, d in r]); w /= w.sum()
        for (c, i, d), a in zip(r, w): O[j] += a*W[i]
    return O
def mesh_object(name, P, F): me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], [list(dict.fromkeys(f)) for f in F.tolist()]); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def keyed(o, frames, span):                                             # one shape key per pose step, blended over time
    o.shape_key_add(name='Basis')
    for i, P in enumerate(frames[1:], 1):
        k = o.shape_key_add(name=f'k{i}'); k.data.foreach_set('co', P.astype(np.float32).ravel()); d = span/(len(frames)-1); k.value = 0; k.keyframe_insert('value', frame=1+(i-1)*d); k.value = 1; k.keyframe_insert('value', frame=1+i*d)
        if i < len(frames)-1: k.value = 0; k.keyframe_insert('value', frame=1+(i+1)*d)
    an = o.data.shape_keys.animation_data.action
    try: curves = an.fcurves
    except AttributeError: curves = an.layers[0].strips[0].channelbag(an.slots[0]).fcurves
    for c in curves:
        for p in c.keyframe_points: p.interpolation = 'LINEAR'
def drape(P, F, W, poser, aims, body, pin, span=36, rest=30, mass=.3, stiff=15, bend=3, own=False, thick=.004, steps=12, shrink=0, quality=7, extra=(), fix={}, gap=.005):
    """Cloth P, F moves from rest to the pose while lying on the body (points, faces, weights); pin: weights 0..1 of the seams carried by the body."""
    sc = bpy.context.scene; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; sc.gravity = (0, 0, -9.81); TT = np.linspace(0, 1, steps+1); K = [poser.frames(*aims, k=t, fix=fix) for t in TT]
    bo = []
    for n, (BP, BF, BW, t) in enumerate([body, *extra]):                # BW: skin weights, or a function of how far the movement has come
        fr = [BW(k) for k in TT] if callable(BW) else [poser.skin(BP, BW, *q) for q in K]; o = mesh_object(f'body{n}', fr[0], BF); keyed(o, fr, span); m = o.modifiers.new('c', 'COLLISION'); c = o.collision; c.thickness_outer = t; c.thickness_inner = .2; c.cloth_friction = 12; c.damping = .5; c.use_culling = True; c.use_normal = True; bo.append(o)
    o = mesh_object('cloth', P, F); keyed(o, [poser.skin(P, W, *q) for q in K], span); g = o.vertex_groups.new(name='pin'); [g.add([int(i)], float(pin[i]), 'REPLACE') for i in np.where(pin > 0)[0]]
    m = o.modifiers.new('cloth', 'CLOTH'); s = m.settings; s.quality = quality; s.mass = mass; s.tension_stiffness = s.compression_stiffness = stiff; s.shear_stiffness = stiff*.4; s.bending_stiffness = bend; s.tension_damping = s.compression_damping = 10; s.shear_damping = 5; s.bending_damping = .5; s.air_damping = 1.5; s.vertex_group_mass = 'pin'; s.pin_stiffness = 1; s.shrink_min = shrink
    c = m.collision_settings; c.use_collision = True; c.distance_min = thick; c.collision_quality = 3; c.use_self_collision = own; c.self_distance_min = .004; c.self_friction = 5; m.point_cache.frame_start = 1; m.point_cache.frame_end = span+rest; sc.frame_start = 1; sc.frame_end = span+rest
    for f in range(1, span+rest+1): sc.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); Q = np.zeros(len(P)*3, np.float32); e.data.vertices.foreach_get('co', Q); return Q.reshape(-1, 3).astype(float), K[-1]
def fall(P, F, bodies, pin, frames=70, mass=.25, bend=.6):              # a loose cloth falling on things that stand still
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; sc.gravity = (0, 0, -9.81); sc.frame_start = 1; sc.frame_end = frames
    for BP, BF in bodies: o = mesh_object('b', BP, BF); o.modifiers.new('c', 'COLLISION'); c = o.collision; c.thickness_outer = .006; c.thickness_inner = .2; c.cloth_friction = 30; c.use_culling = True; c.use_normal = True
    o = mesh_object('cloth', P, F); g = o.vertex_groups.new(name='pin'); [g.add([int(i)], float(pin[i]), 'REPLACE') for i in np.where(pin > 0)[0]]; m = o.modifiers.new('cloth', 'CLOTH'); s = m.settings; s.quality = 8; s.mass = mass; s.tension_stiffness = s.compression_stiffness = 12; s.shear_stiffness = 4; s.bending_stiffness = bend; s.air_damping = 2; s.vertex_group_mass = 'pin'
    c = m.collision_settings; c.distance_min = .005; c.collision_quality = 4; c.use_self_collision = True; c.self_distance_min = .004; m.point_cache.frame_start = 1; m.point_cache.frame_end = frames
    for f in range(1, frames+1): sc.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); Q = np.zeros(len(P)*3, np.float32); e.data.vertices.foreach_get('co', Q); return Q.reshape(-1, 3).astype(float)
