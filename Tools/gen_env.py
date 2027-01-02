"""Sea sheet, sky dome, iceberg and door leaves -> build/mesh."""
import json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from meshlib import *
ROOT = pathlib.Path(__file__).resolve().parent.parent; O = ROOT/'build/mesh'
def sea():
    r = np.concatenate([[0], np.geomspace(1.5, 24000, 330)]); a = np.linspace(0, 2*np.pi, 513); G = np.stack([r[:, None]*np.cos(a), r[:, None]*np.sin(a), 0*r[:, None]*a], -1); q = np.stack([G[:-1, :-1], G[1:, :-1], G[1:, 1:], G[:-1, 1:]], 2).reshape(-1, 4, 3)
    Mesh().quads(q, 'sea', N=np.tile([0, 0, 1.], (len(q), 1))).write(O/'env_sea.tmesh', nanite=False, nocoll=True)
def sky():
    t = np.linspace(-.06, np.pi/2, 40); a = np.linspace(0, 2*np.pi, 97); R = 23000; G = np.stack([R*np.cos(t)[:, None]*np.cos(a), R*np.cos(t)[:, None]*np.sin(a), R*np.sin(t)[:, None]*np.ones_like(a)], -1); Mesh().grid(G, 'sky', flip=True).write(O/'env_sky.tmesh', nanite=False, nocoll=True)
def fbm(P, sd, o=6, f=1., ridged=False):                               # value noise via random lattice, vectorised
    from scipy.ndimage import map_coordinates
    v, a, tot = 0, 1., 0
    for i in range(o):
        L = np.random.default_rng(sd+i).random((32, 32, 32)); n = map_coordinates(L, [(P[..., k]*f*2**i) % 32 for k in range(3)], order=1, mode='grid-wrap')*2-1; v = v+a*((1-2*abs(n)) if ridged else n); tot += a; a *= .5
    return v/tot
def berg():                                                            # height field over a tapering base: dome, two peaks, ledges; ~25 m high, 90 m long, spur towards the ship below water
    n = 560; u, w = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); r = np.hypot(u, w); u, w = u*np.maximum(abs(u), abs(w))/np.maximum(r, 1e-9), w*np.maximum(abs(u), abs(w))/np.maximum(r, 1e-9); r = np.hypot(u, w); th = np.arctan2(w, u)
    P0 = np.stack([u*3, w*3, 0*u+4], -1); ed = 1+.16*fbm(np.stack([np.cos(th)*1.5, np.sin(th)*1.5, 0*th], -1)+7, 3, 4); x, y = u*52*ed, w*30*ed
    prof = np.clip(1-r, 0, 1)**.42; pk = np.exp(-((u+.28)**2/.05+(w-.05)**2/.12))+.72*np.exp(-((u-.36)**2/.035+(w+.1)**2/.08)); z = -14+prof*30+pk*13*np.clip(1.15-r, 0, 1); rg = fbm(P0*1.1, 11, 7, ridged=True); z += (rg*5.2+fbm(P0*5, 21, 5)*1.1)*np.clip((1-r)*4, 0, 1); led = 3.4; f = (z/led) % 1; z = np.where(z > -5, (np.floor(z/led)+np.clip(f*1.9-.35, 0, 1)**1.5)*led*.35+z*.65, z)
    d = fbm(np.stack([x, y, z], -1)/6., 31, 5); x += d*1.5*np.sign(u); y += d*1.5*np.sign(w)
    Mesh().grid(np.stack([x, y, z], -1), 'ice', U=np.stack([x, y-z], -1)).write(O/'env_iceberg.tmesh', nocoll=True)
def leaf(c, w, h):                                                     # hinge at origin, leaf along +x, thickness in y
    m = Mesh(); g = .006; W = w-2*g; mat = {'white': 'trim_white', 'oak': 'oak', 'steel': 'steel_white', 'wtd': 'steel_grey'}[c]; t = .021
    if c == 'wtd':
        m.box((g, -.012, .004), (w-g, .012, h-.008), mat)               # cast plate with a frame and ribs on both faces, no deeper than the bulkhead
        for s in (-1, 1):
            Y = lambda d: sorted((s*.012, s*d)); bx = lambda x0, x1, z0, z1, d=.034: m.box((x0, Y(d)[0], z0), (x1, Y(d)[1], z1), mat)
            for z0, z1 in ((.004, .060), (h-.064, h-.008)): bx(g, w-g, z0, z1)
            for x0, x1 in ((g, .060), (w-.060, w-g)): bx(x0, x1, .06, h-.064)
            for z in np.linspace(.06, h-.064, 7)[1:-1]: bx(.060, w-.060, z-.016, z+.016, .030)
            bx(w/2-.016, w/2+.016, .06, h-.064, .030)
            for z in np.linspace(.12, h-.12, 9):
                for x in (.033, w-.033): c = np.linspace(0, 2*np.pi, 9); P = [(x+.010*np.cos(t), s*.034, z+.010*np.sin(t)) for t in c]; Q = [(x+.006*np.cos(t), s*.0375, z+.006*np.sin(t)) for t in c]; k = -s; m.quads([[P[i], P[i+1], Q[i+1], Q[i]][::k] for i in range(8)], mat); m.tris([[(x, s*.0375, z), Q[i], Q[i+1]][::k] for i in range(8)], mat)
        return m
    m.box((g, -t, .012), (w-g, t, h-.014), mat)
    if c in ('white', 'oak'):
        for s in (-1, 1):
            for z0, z1 in ((.16, .78), (.98, h-.16)):
                for a, b in (((.11, z0), (W-.11, z0+.03)), ((.11, z1-.03), (W-.11, z1)), ((.11, z0), (.14, z1)), ((W-.14, z0), (W-.11, z1))): y0, y1 = sorted((s*t, s*(t+.012))); m.box((a[0], y0, a[1]), (b[0], y1, b[1]), mat)
                y0, y1 = sorted((s*t, s*(t+.006))); m.box((.19, y0, z0+.08), (W-.19, y1, z1-.08), mat)
    else:
        for z in (.3, h/2, h-.3):
            for s in (-1, 1): y0, y1 = sorted((s*t, s*(t+.03))); m.box((.05, y0, z-.03), (w-.05, y1, z+.03), mat)
    for s in (-1, 1):
        m.cyl((w-.07, s*t, 1.0), (w-.07, s*(t+.045), 1.0), .010, 'brass', 8); m.lathe([(0, -.028), (.02, -.02), (.028, 0), (.02, .02), (0, .028)], 'brass', (w-.07, s*(t+.06), 1.0), 12); y0, y1 = sorted((s*t, s*(t+.004))); m.box((w-.095, y0, .88), (w-.045, y1, 1.10), 'brass')
    for z in (.25, h-.3): m.cyl((.0, 0, z-.05), (.0, 0, z+.05), .012, 'brass', 8)
    return m
if __name__ == '__main__':
    sea(); sky(); berg(); S = json.loads((ROOT/'build/struct.json').read_text()); K = set()
    for d in S['doors']: n = 2 if d['w'] > 1.3 and d['cls'] != 'wtd' else 1; K.add((d['cls'], int(d['w']/n*1000+.5), d['h']))
    for c, w, h in K: leaf(c, w/1000, h).write(O/f'door_{c}_{w}.tmesh', convex=True)
    print('env ok,', len(K), 'door leaves')
