"""Blankets as their sleepers left them: each lies over somebody, is taken by the upper edge and thrown back, then settles (Blender's cloth solver). Writes Data/covers.npz, which covers.py turns into fittings; only needed again when the beds change.
  blender -b -P Tools/bed_sim.py -- [name ...]"""
import sys, pathlib, time
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(ROOT/'Tools')]
import numpy as np, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import folk_sim as fs
from meshlib import Mesh
A = np.asarray; PI = np.pi; OUT = ROOT/'build/covers'
# bed, mattress top, x0, x1, y0, y1, hanging over at the sides (-y, +y), side from which one gets up
BEDS = dict(brass=('bed_brass2', .56, -.97, .965, -.465, .465, (.24, .24), 0), single=('bed_single2', .56, -.945, .94, -.365, .365, (.22, .22), 0), berth=('berth_box2', .55, -.94, .94, -.368, .35, (.06, .05), -1), bunk=('bunk3', .46, -.92, .92, -.33, .33, (.05, .16), 1))
VARIANTS = [(k, i) for k, n in (('brass', 4), ('single', 2), ('berth', 4), ('bunk', 4)) for i in range(n)]
def solve(kind, i):
    bed, zt, x0, x1, y0, y1, drop, side = BEDS[kind]; q = np.random.default_rng(100*i+len(kind)); s = side or (1 if i % 2 else -1); c = .022; W = y1-y0; cy = (y0+y1)/2; xb = x0+.48
    T = Mesh.read(ROOT/f'build/mesh/{bed}.tmesh').arrays()[0]; T = T[(T[..., 2].min(1) < zt+.45) & (T[..., 2].max(1) > zt-.30)]; U, I = np.unique(T.reshape(-1, 3).round(4), axis=0, return_inverse=True); I = I.reshape(-1, 3); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 2] != I[:, 0])]
    nx, ny = int((x1-.005-xb)/c), int((W+sum(drop))/c); X, Y = np.meshgrid(np.linspace(xb, x1-.005, nx), np.linspace(y0-drop[0], y1+drop[1], ny), indexing='ij'); z0 = zt+.30; P = np.stack([X, Y, np.full(X.shape, z0)], -1).reshape(-1, 3); J = np.arange(nx*ny).reshape(nx, ny); F = np.stack([J[:-1, :-1], J[1:, :-1], J[1:, 1:], J[:-1, 1:]], -1).reshape(-1, 4)
    hand = A([xb, cy+s*W/2*q.uniform(.35, .8), z0]); patch = np.linalg.norm(P-hand, axis=1) < .085; foot = np.zeros((nx, ny), bool); foot[-2:] = True; foot = foot.ravel() & (P[:, 1] > y0) & (P[:, 1] < y1); pin = (patch | foot).astype(float)
    go = A([q.uniform(.45, .95), -s*q.uniform(.0, .42)*W, 0]); turn = np.radians(q.uniform(150, 185)); up = q.uniform(.25, .42); yaw = -s*q.uniform(.0, .6); a, b, end, rest = 22, 58, 62, 108; frames = []
    for f in range(0, 64, 2):                                           # what the pinned points do
        Q = P.copy(); k = np.clip(f/14, 0, 1); Q[foot, 2] = z0+(zt+.004-z0)*k; t = np.clip((f-a)/(b-a), 0, 1); t = t*t*(3-2*t); d = P[patch]-hand; r = turn*t; d = np.stack([d[:, 0]*np.cos(r), d[:, 1], -d[:, 0]*np.sin(r)], 1); w = yaw*t; d = np.stack([d[:, 0]*np.cos(w)-d[:, 1]*np.sin(w), d[:, 0]*np.sin(w)+d[:, 1]*np.cos(w), d[:, 2]], 1)
        Q[patch] = hand+d+go*t+[0, 0, up*np.sin(PI*t)+(zt+.075-z0)*t]; frames.append(Q)
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; sc.gravity = (0, 0, -9.81); sc.frame_start = 1; sc.frame_end = rest
    u, v = np.linspace(0, 2*PI, 33)[:-1], np.linspace(-PI/2, PI/2, 17); E = A([[(x0+1.16+.80*np.sin(b_), cy-s*.03+.19*np.cos(b_)*np.cos(a_), zt+.06+.13*np.cos(b_)*np.sin(a_)) for a_ in u] for b_ in v]); k = np.arange(17*32).reshape(17, 32); G = np.stack([k[:-1], np.roll(k, -1, 1)[:-1], np.roll(k, -1, 1)[1:], k[1:]], -1).reshape(-1, 4); E = E.reshape(-1, 3); G = G[:, ::-1]
    for n, BP, BF in (('bed', U, I), ('body', E, G)):
        o = fs.mesh_object(n, BP, BF); o.modifiers.new('c', 'COLLISION'); c_ = o.collision; c_.thickness_outer = .006; c_.thickness_inner = .2; c_.cloth_friction = 22; c_.use_culling = n == 'bed'; c_.use_normal = n == 'bed'
        if n == 'body': [(setattr(o, 'location', l), o.keyframe_insert('location', frame=f)) for f, l in ((1, (0, 0, 0)), (26, (0, 0, 0)), (54, (0, s*.10, -.55)))]
    o = fs.mesh_object('cloth', P, F); fs.keyed(o, frames, 62); g = o.vertex_groups.new(name='pin'); [g.add([int(j)], 1., 'REPLACE') for j in np.where(pin > 0)[0]]; m = o.modifiers.new('cloth', 'CLOTH'); e = m.settings; e.quality = 9; e.mass = .35; e.tension_stiffness = e.compression_stiffness = 14; e.shear_stiffness = 4; e.bending_stiffness = 1.6; e.air_damping = 1.5; e.vertex_group_mass = 'pin'
    e.pin_stiffness = 1; e.keyframe_insert('pin_stiffness', frame=end); e.pin_stiffness = 0; e.keyframe_insert('pin_stiffness', frame=end+3)
    l = m.collision_settings; l.distance_min = .006; l.collision_quality = 5; l.use_self_collision = True; l.self_distance_min = .009; l.self_friction = 8; m.point_cache.frame_start = 1; m.point_cache.frame_end = rest
    for f in range(1, rest+1): sc.frame_set(f)
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); Q = np.zeros(len(P)*3, np.float32); ev.data.vertices.foreach_get('co', Q); Q = fs.smooth(Q.reshape(-1, 3).astype(float), F, 1)
    tr = BVHTree.FromPolygons(U.tolist(), I.tolist())
    for j, p in enumerate(Q):
        h = tr.ray_cast(Vector((float(p[0]), float(p[1]), float(p[2])+.05)), Vector((0, 0, -1)))
        if h[0] is not None and h[0][2]+.012 > p[2]: Q[j, 2] = h[0][2]+.012
    return (Q-[0, 0, zt]).reshape(nx, ny, 3)
if __name__ == '__main__' and '--' in sys.argv:
    OUT.mkdir(parents=True, exist_ok=True); want = sys.argv[sys.argv.index('--')+1:]
    for k, i in VARIANTS:
        if f'{k}{i}' in want: t = time.time(); Q = solve(k, i); np.save(OUT/f'{k}{i}.npy', Q.astype(np.float16)); print(f'COVER {k}{i} {Q.shape} {time.time()-t:.0f} s, top {Q[..., 2].max():.2f} m', flush=True)
