"""Fourth set of fittings: leaded windows and brackets of the public rooms, table silver, hats and other belongings of the passengers. Conventions and LIB as in props.py."""
import numpy as np
from meshlib import *
from props import rb, cushion, PI
from details import Mesh, slab, gear
from details3 import ring, X_
q_ = np.random.default_rng
def light(m, y0, y1, z0, z1, col, frame='trim_white', arch=False, x=.075, t=.035):  # one leaded light of the atlas column col, optionally with a round head
    c, r, n = (y0+y1)/2, (y1-y0)/2, 13; Y = np.linspace(y0, y1, n); top = lambda y, e=0.: z1 if not arch else z1-r+np.sqrt(max(0, (r+e)**2-(y-c)**2)); S = np.linspace(0, 1, 9)
    G = [[(x, y, z0+(top(y)-z0)*s) for y in Y] for s in S]; U = [[((col+.004+(y-y0)/(y1-y0)*.992)/4, 1-(p[2]-z0)/(z1-z0)) for y, p in zip(Y, g)] for g in G]; m.grid(G, 'glasswin', U=U)
    out = [(x+.004, y0, z0), (x+.004, y0, z1-r if arch else z1)]+([(x+.004, c-r*np.cos(a), z1-r+r*np.sin(a)) for a in np.linspace(0, PI, 17)[1:-1]] if arch else [])+[(x+.004, y1, z1-r if arch else z1), (x+.004, y1, z0)]; m.tube(out, t*.55, frame, 8, closed=True)
    if arch:                                                           # spandrels between the round head and the square case
        A_ = np.linspace(0, PI, 17); Q = [[(x+.012, c-r*np.cos(a), z1-r+r*np.sin(a)), (x+.012, c-r*np.cos(b), z1-r+r*np.sin(b)), (x+.012, c-r*np.cos(b), z1+.03), (x+.012, c-r*np.cos(a), z1+.03)] for a, b in zip(A_, A_[1:])]; m.quads([k[::e] for k in Q for e in (1, -1)], frame)
def window(w=1.8, h=1.62, n=2, cols=(0,), frame='trim_white', arch=True, head=True, deep=0.):  # deep: case reaching back to the lining of the ship's side
    m = Mesh(); e = .07; deep and m.box((-deep, -w/2-.02, -.02), (.02, w/2+.02, h+.05), frame); m.box((0, -w/2, 0), (.05, w/2, h), frame); k = (w-e)/n
    for s in (-1, 1): rb(m, (0, s*w/2-.05, 0), (.13, s*w/2+.05, h), frame, .012)
    for i in range(1, n): y = -w/2+e/2+i*k; rb(m, (0, y-.035, .04), (.115, y+.035, h), frame, .012)
    for i in range(n): y = -w/2+e/2+i*k; light(m, y+.045, y+k-.045, .09, h-.04, cols[i % len(cols)], frame, arch)
    rb(m, (0, -w/2-.09, -.03), (.17, w/2+.09, .035), frame, .012); rb(m, (0, -w/2-.06, h-.005), (.145, w/2+.06, h+.055), frame, .012); head and rb(m, (0, -w/2-.10, h+.05), (.19, w/2+.10, h+.10), frame, .015); return m
def scaled(g, *k): o = Mesh(); o.add(g, np.diag(k)); return o
def apple(m, c, r, mat): t = np.linspace(0, PI, 9); m.lathe([(r*np.sin(a)*(1+.12*np.cos(a)), -r*np.cos(a)*.92) for a in t], mat, c, 12); m.tube([(c[0], c[1], c[2]+r*.75), (c[0]+.004, c[1], c[2]+r*1.25)], .0015, 'wool_brown', 4)
def fruit_stand():
    m = Mesh(); m.lathe([(0, 0), (.07, 0), (.072, .008), (.02, .03), (.012, .08), (.02, .12), (.10, .135), (.155, .165), (.152, .172), (.09, .145), (0, .14)], 'silver', n=28); r = q_(7); P = [(.085*np.cos(a), .085*np.sin(a), .185) for a in np.arange(6)*PI/3]+[(.04*np.cos(a), .04*np.sin(a), .235) for a in (0.3, 2.4, 4.5)]
    for k, p in enumerate(P): apple(m, p, .036+.004*r.random(), ('paint_red', 'enamel_green', 'gold')[k % 3])
    for k in range(34): a = r.uniform(-.5, .5); t = r.uniform(0, 1); m.lathe([(.0115*np.sin(u), -.0115*np.cos(u)) for u in np.linspace(0, PI, 6)], 'velvet_green' if 0 else 'wool_navy', (.13+.03*t+.008*r.random(), .05*a, .19-.10*t+.01*r.random()), 8)
    return m
F = lambda f, *a, **k: (lambda: f(*a, **k))
LIB = dict(win_dining=(F(window, deep=.30), 0, 0, (.20, 2.05), 0), win_smoke=(F(window, 1.5, 1.42, 2, (1, 2), 'mahogany', False), 0, 0, (.20, 1.75), 0), win_smoke2=(F(window, 1.5, 1.42, 2, (2, 1), 'mahogany', False), 0, 0, (.20, 1.75), 0),
    win_lounge=(F(window, 2.1, 1.46, 3, (3,), 'oak', True), 0, 0, (.20, 2.35), 0), win_light=(F(window, 1.5, 1.42, 2, (3,), 'oak', True), 0, 0, (.20, 1.75), 0), win_lounge2=(F(window, 2.1, 1.46, 3, (3,), 'walnut', True, deep=.30), 0, 0, (.20, 2.35), 0), fruit_stand=(fruit_stand, 2.2, .003, (.34, .32), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    for n, (f, *r) in LIB.items(): P = f().arrays()[0]; V = P.reshape(-1, 3); print(f'{n:14s} {len(P):6d} tris lo {V.min(0).round(2)} hi {V.max(0).round(2)} foot {r[2]}', '' if np.isfinite(V).all() else 'NAN')
