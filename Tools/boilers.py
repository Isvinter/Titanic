"""Scotch boilers of the stokeholds with their fires and uptakes. Boiler axis along x, origin on the tank top. The fires are meshes of their own: ATitanicShip::TickFires puts them out when the water reaches the grates."""
import numpy as np
from meshlib import *
from props import rb
from smalls import sl, UP, M1
from fittings import ringt
from topside import plate
PI = np.pi; lin = np.linspace; K, D, G = 'iron', 'steel_dark', 'steel_grey'
R = 2.34; ZC = 3.15; FUR = ((-1.25, -1.0), (0., -1.45), (1.25, -1.0)); RF = .555; TOX = roty(PI/2); ROOF = 9.321
def inside(P, poly):
    x, y = P[:, 0], P[:, 1]; c = np.zeros(len(P), bool); q = np.roll(poly, -1, 0)
    for (a, b), (d, e) in zip(poly, q): c ^= ((b > y) != (e > y)) & (x < (d-a)*(y-b)/np.where(e == b, 1e-9, e-b)+a)
    return c
def sheet(m, outer, holes, x, mat, step=.2, back=False):               # flat plate in the plane x = const with openings, outlines as (y, z)
    from scipy.spatial import Delaunay
    def fine(P): P = A(P, float); Q = np.roll(P, -1, 0); return np.concatenate([a+(b-a)*np.arange(k)[:, None]/k for a, b in zip(P, Q) for k in [max(1, int(np.ceil(np.linalg.norm(b-a)/(step*.5))))]])
    O = fine(outer); H = [fine(h) for h in holes]; lo, hi = O.min(0), O.max(0); g = np.stack(np.meshgrid(np.arange(lo[0], hi[0], step), np.arange(lo[1], hi[1], step)), -1).reshape(-1, 2); E = np.concatenate([O, *H]); ok = inside(g, O) & (np.min(np.linalg.norm(g[:, None]-E[None], axis=2), 1) > step*.35)
    for h in H: ok &= ~inside(g, h)
    P = np.concatenate([E, g[ok]]); T = Delaunay(P).simplices; c = P[T].mean(1); ok = inside(c, O)
    for h in H: ok &= ~inside(c, h)
    T = P[T[ok]]; e, f = T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]; o = e[:, 0]*f[:, 1]-e[:, 1]*f[:, 0]; T = T[abs(o) > 1e-9]; o = o[abs(o) > 1e-9]; T[o < 0] = T[o < 0][:, ::-1]; V = np.concatenate([np.full((*T.shape[:2], 1), x), T], 2); m.tris(V[:, ::-1] if back else V, mat)
def rrect(y0, z0, y1, z1, r=.05, n=5): return [(cy+r*np.cos(a), cz+r*np.sin(a)) for cy, cz, a0 in ((y1-r, z0+r, -PI/2), (y1-r, z1-r, 0), (y0+r, z1-r, PI/2), (y0+r, z0+r, PI)) for a in lin(a0, a0+PI/2, n)]
def circ(y, z, r, n=48): return [(y+r*np.cos(a), z+r*np.sin(a)) for a in lin(0, 2*PI, n+1)[:-1]]
def reveal(m, P, x0, x1, mat): P = [*P, P[0]]; m.quads([[(x1, *a), (x0, *a), (x0, *b), (x1, *b)] for a, b in zip(P, P[1:])], mat)      # inner faces of an opening
def turned(m, c, prof, mat, n=48): g = Mesh(); g.lathe(prof, mat, n=n); m.add(g, TOX, c)                                               # profile (r, x) about an axis along x
def studs(m, P, r=.018, h=.016, mat=K, n=6): [m.add(M1(lambda g: g.lathe([(r, 0), (r, h*.7), (r*.6, h), (0, h)], mat, n=n)), TOX, p) for p in P]
DOOR = rrect(-.23, .02, .23, .34, .07); ASH = rrect(-.37, -.40, .37, -.10, .10)
def door(open_=0.):                                                    # fire door on its pin at the left: ribbed plate, air register, baffle on studs, latch
    g = Mesh(); rb(g, (0, .02, -.18), (.030, .52, .18), K, .010); rb(g, (.028, .05, -.15), (.040, .49, .15), K, .008); turned(g, (.040, .29, 0), [(.085, 0), (.085, .010), (.070, .014), (.025, .014), (.025, .030), (0, .034)], K, 26); [rb(g, (.038, -.01, z-.022), (.052, .40, z+.022), K, .005) for z in (-.115, .115)]; [g.cyl((.026, 0, z-.03), (.026, 0, z+.03), .020, K, 12) for z in (-.115, .115)]
    rb(g, (.040, .44, -.02), (.062, .60, .012), 'steel', .005); g.tube([(.055, .585, -.01), (.090, .59, -.01), (.105, .60, -.05), (.105, .60, -.13)], .010, 'steel', 9); studs(g, [(.040, y, z) for y in (.08, .46) for z in (-.13, .13)], .012, .010); rb(g, (-.045, .075, -.135), (-.033, .465, .135), K, .003); [g.cyl((-.035, y, z), (.002, y, z), .009, K, 8) for y in (.11, .43) for z in (-.10, .10)]
    o = Mesh(); o.add(g, rotz(-open_)); return o
AJAR = ((0, 1.95, .55), (1.75, 0, 0)); FLAP = ((1.05, .55, 1.05), (.55, 1.05, .10))      # how far fire doors and ash-pit flaps stand open at the two ends
def end(k):                                                            # front of a boiler, plane x = 0, axis at the origin
    m = Mesh(); a = lin(0, PI/2, 7); turned(m, (0, 0, 0), [(R, -.45)]+[(R-.12+.12*np.cos(t), -.12+.12*np.sin(t)) for t in a], D, 96); MAN = ((-.64, -1.93), (.64, -1.93)); sheet(m, circ(0, 0, R-.12, 96), [circ(y, z, RF, 40) for y, z in FUR], 0, D, .22)
    [m.add(M1(lambda g: g.lathe([(.017, 0), (.014, .009), (0, .013)], D, n=7)), rotx(-t), (x, R*np.sin(t), R*np.cos(t))) for x in (-.17, -.27) for t in np.arange(80)*2*PI/80+(.039 if x < -.2 else 0)]
    P = [(y, z) for i, z in enumerate(np.arange(-2.0, -.24, .29)) for y in np.arange(-2.03+.145*(i % 2), 2.1, .29) if np.hypot(y, z) < 2.08 and all(np.hypot(y-a_, z-b_) > .70 for a_, b_ in FUR) and all(np.hypot(y-a_, z-b_) > .24 for a_, b_ in MAN)]; [turned(m, (0, y, z), [(.050, 0), (.050, .008), (.030, .008), (.030, .030), (.018, .032), (.016, .044), (0, .046)], K, 6) for y, z in P]
    for y, z in MAN: g = Mesh(); sl(g, [(.150, 0), (.150, .012), (.125, .020), (.120, .012), (0, .014)], K, n=30, k=14); m.add(g, TOX, (0, y, z)); rb(m, (.012, y-.15, z-.022), (.040, y+.15, z+.022), K, .008); studs(m, [(.040, y, z)], .024, .034)
    for i, (y, z) in enumerate(FUR):
        turned(m, (0, y, z), [(RF, 0), (RF+.075, 0), (RF+.075, .014), (RF+.055, .022), (RF+.035, .030), (RF+.012, .052), (RF-.01, .052), (RF-.03, .03)], K, 56); studs(m, [(.014, y+(RF+.062)*np.cos(t), z+(RF+.062)*np.sin(t)) for t in np.arange(18)*PI/9], .012, .012)
        x = lin(.03, -2.05, 105); rr = RF-.012+.018*np.cos(2*PI*x/.17); t = lin(0, 2*PI, 49); m.grid([[(u, y+r*np.cos(b), z+r*np.sin(b)) for b in t] for u, r in zip(x, rr)], K, closed=True)                      # corrugated flue seen from inside
        off = lambda P: [(p+y, q+z) for p, q in P]; sheet(m, circ(y, z, RF-.006, 48), [off(DOOR), off(ASH)], .032, K, .12); [reveal(m, off(P)[::-1], -.02, .032, K) for P in (DOOR, ASH)]
        for P, r in ((DOOR, .011), (ASH, .012)): m.tube([(.034, *p) for p in off(P)], r, K, 8, closed=True)
        rb(m, (-.05, y-.27, z-.045), (.13, y+.27, z-.012), K, .008); [m.tube([(.03, y+s*.24, z-.05), (.11, y+s*.24, z-.035)], .012, K, 8) for s in (-1, 1)]
        [rb(m, (-1.92, y+u-.012, z-.13), (-.02, y+u+.012, z-.055), K, .002) for u in np.arange(-.44, .45, .055)]; [rb(m, (u-.03, y-.50, z-.17), (u+.03, y+.50, z-.13), K, .003) for u in (-.06, -1.0, -1.88)]; m.add(door(AJAR[k][i]), None, (.036, y-.27, z+.18))
        f = Mesh(); rb(f, (0, -.355, -.285), (.012, .355, 0), K, .004); [rb(f, (.010, u-.10, -.21), (.018, u+.10, -.17), K, .003) for u in (-.18, .18)]; f.tube([(.012, -.06, -.245), (.040, -.05, -.25), (.040, .05, -.25), (.012, .06, -.245)], .007, 'steel', 8); [f.cyl((.004, s*.30-.05, 0), (.004, s*.30+.05, 0), .013, K, 10) for s in (-1, 1)]; m.add(f, roty(-FLAP[k][i]), (.046, y, z-.095))
    # smoke box across the tube ends: three pairs of doors, sloping top into the uptake
    y1, z0, z1, d = 1.72, -.20, 1.75, .52; yt = 1.62; quad = lambda a, b, c, e: m.quads([[a, b, c, e]], D)
    quad((d, -y1, z0), (d, y1, z0), (d, y1, z1-.35), (d, -y1, z1-.35)); quad((d, -y1, z1-.35), (d, y1, z1-.35), (d, yt, z1), (d, -yt, z1)); quad((0, -y1+.12, z0-.10), (0, y1-.12, z0-.10), (d, y1, z0), (d, -y1, z0))
    for s in (-1, 1): Q = [(d, s*y1, z0), (0, s*(y1-.12), z0-.10), (0, s*y1, z1-.35), (d, s*y1, z1-.35)]; m.quads([Q[::s]], D); Q = [(d, s*y1, z1-.35), (0, s*y1, z1-.35), (0, s*yt, z1), (d, s*yt, z1)]; m.quads([Q[::s]], D); m.tube([(d, s*y1, z0), (d, s*y1, z1-.35), (d, s*yt, z1)], .022, D, 8)
    m.tube([(d, -y1, z0), (d, y1, z0)], .022, D, 8); rb(m, (-.02, -yt-.04, z1-.03), (d+.04, yt+.04, z1+.03), D, .012); studs(m, [(d, y, z1-.10) for y in lin(-yt+.08, yt-.08, 22)]+[(d, y, z0+.055) for y in lin(-y1+.08, y1-.08, 22)], .013, .011, D)
    for y in (-1.11, 0, 1.11):
        rb(m, (d-.002, y-.525, z0+.10), (d+.022, y+.525, z1-.19), D, .008)
        for s in (-1, 1):
            a_, b_ = sorted((y+s*.008, y+s*.495)); rb(m, (d+.020, a_, z0+.13), (d+.046, b_, z1-.22), D, .012); rb(m, (d+.044, a_+.045, z0+.19), (d+.052, b_-.045, z1-.28), D, .006); o = y+s*.50
            for z in (z0+.30, (z0+z1)/2-.04, z1-.40): c_, e_ = sorted((o, y+s*.12)); rb(m, (d+.050, c_, z-.026), (d+.066, e_, z+.026), K, .004); m.cyl((d+.050, o+s*.012, z-.045), (d+.050, o+s*.012, z+.045), .019, K, 12); studs(m, [(d+.066, y+s*u, z) for u in (.18, .30, .42)], .010, .008)
        for z in (z0+.48, z1-.58): rb(m, (d+.052, y-.075, z-.020), (d+.074, y+.075, z+.020), K, .005); turned(m, (d+.074, y, z), [(.030, 0), (.030, .014), (.014, .020), (.014, .050), (0, .052)], K, 16); m.tube([(d+.115, y-.10, z-.03), (d+.115, y, z), (d+.115, y+.10, z+.03)], .010, 'steel', 9)
    for s in (-1, 1):                                                  # water gauges, test cocks, feed check valve with its pipe
        y = s*1.99; [(m.cyl((0, y, z), (.17, y, z), .022, 'brass', 12), rb(m, (.12, y-.03, z-.035), (.19, y+.03, z+.035), 'brass', .008), m.cyl((.155, y, z), (.155, y+s*.085, z), .009, 'brass', 8), m.lathe([(0, -.013), (.013, 0), (0, .013)], 'mahogany', (.155, y+s*.10, z), 10)) for z in (-.02, .52)]; m.cyl((.155, y, .01), (.155, y, .49), .010, 'glassy', 14); [m.cyl((.155+.028*np.cos(t), y+.028*np.sin(t), .01), (.155+.028*np.cos(t), y+.028*np.sin(t), .49), .003, 'brass', 6) for t in np.arange(4)*PI/2+PI/4]
        y = s*2.06; turned(m, (0, y, -.42), [(.075, 0), (.075, .02), (.045, .03), (.045, .12), (.065, .13), (.065, .20), (.04, .21), (0, .21)], 'bronze', 22); m.cyl((.16, y, -.42), (.16, y, -.24), .014, 'brass', 10); g = Mesh(); ringt(g, (0, 0, 0), .075, .009, 'enamel_red', 25, 2); [g.cyl((0, 0, 0), (.075*np.cos(t), .075*np.sin(t), 0), .006, K, 6) for t in np.arange(4)*PI/2]; m.add(g, None, (.16, y, -.24)); m.tube([(.15, y, -.44), (.17, y, -.62), (.20, y*.985, -1.3), (.20, y*.93, -2.4), (.20, y*.93, -ZC+.02)], .034, 'copper', 14)
    from details2 import dial; dial(m, (d+.024, y1-.03 if k else -y1+.03, -.02), .095); return m
def boiler(L=6.10, double=True):
    m = Mesh(); h = L/2; RL = R+.055; x0, x1 = -h+.42, h-.42; g = Mesh(); g.lathe([(R, x0-.02), (RL-.02, x0-.02), (RL, x0), (RL, x1), (RL-.02, x1+.02), (R, x1+.02)], D, n=96); [g.lathe([(RL-.002, x-.032), (RL+.006, x-.032), (RL+.006, x+.032), (RL-.002, x+.032)], D, n=96) for x in lin(x0+.05, x1-.05, 7 if double else 4)]; m.add(g, TOX, (0, 0, ZC))
    for x in lin(x0+.05, x1-.05, 7 if double else 4):                  # tightening lugs of the lagging bands
        for s in (-1, 1): t = s*1.05; c = (x, (RL+.02)*np.sin(t), ZC+(RL+.02)*np.cos(t)); q = Mesh(); [rb(q, (-.028, e*.03-.006, -.02), (.028, e*.03+.006, .045), K, .003) for e in (-1, 1)]; q.cyl((0, -.06, .022), (0, .06, .022), .008, 'steel', 8); m.add(q, rotx(-t), c)
    m.add(end(0), None, (h, 0, ZC))
    if double: m.add(end(1), rotz(PI), (-h, 0, ZC))
    else: g = Mesh(); sheet(g, circ(0, 0, R-.12, 96), [], 0, D, .3); a = lin(0, PI/2, 7); turned(g, (0, 0, 0), [(R, -.45)]+[(R-.12+.12*np.cos(t), -.12+.12*np.sin(t)) for t in a], D, 96); studs(g, [(0, y, z) for y in np.arange(-1.8, 1.9, .36) for z in np.arange(-1.8, 1.9, .36) if np.hypot(y, z) < 2.0], .030, .03); m.add(g, rotz(PI), (-h, 0, ZC))
    ys = lin(-1.80, 1.80, 25); top = lambda y: ZC-np.sqrt((R+.05)**2-y*y)
    for x in ((-h+.75, 0, h-.75) if double else (-h+.7, h-.7)):        # saddles
        for s in (-1, 1): X = x+s*.11; [m.quads([[(X+e*.012, a, 0), (X+e*.012, b, 0), (X+e*.012, b, top(b)), (X+e*.012, a, top(a))][::e] for a, b in zip(ys, ys[1:])], D) for e in (-1, 1)]; [m.quads([[(X-.012, q*1.8, 0), (X+.012, q*1.8, 0), (X+.012, q*1.8, top(1.8)), (X-.012, q*1.8, top(1.8))][::q]], D) for q in (-1, 1)]
        Q = [(y, top(y)) for y in ys]; [m.quads([[(x-.17, a[0], a[1]+dz), (x+.17, a[0], a[1]+dz), (x+.17, b[0], b[1]+dz), (x-.17, b[0], b[1]+dz)][::f] for a, b in zip(Q, Q[1:])], D) for dz, f in ((-.02, -1), (.0, 1))]; rb(m, (x-.20, -1.86, 0), (x+.20, 1.86, .03), D, .006); [rb(m, (x-.11, y-.012, .03), (x+.11, y+.012, top(abs(y))-.02), D, .002) for y in (-1.79, -1.2, -.6, 0, .6, 1.2, 1.79)]
    T = ZC+R; up = ROOF-.02; sl(m, [(.26, T-.02), (.26, T+.05), (.17, T+.08), (.15, T+.20), (.21, T+.24), (.24, T+.36), (.20, T+.48), (.25, T+.50), (.25, T+.56), (.16, T+.57)], K, n=36, k=36); m.cyl((0, 0, T+.55), (0, 0, up), .155, 'canvas', 28); [m.lathe([(.155, z), (.165, z), (.165, z+.05), (.155, z+.05)], G, n=28) for z in np.arange(T+1.0, up-.2, .9)]      # stop valve and lagged steam pipe
    m.cyl((.19, 0, T+.36), (.52, 0, T+.36), .022, 'steel', 10); g = Mesh(); ringt(g, (0, 0, 0), .17, .014, 'enamel_red', 33, 0); [g.cyl((0, 0, 0), (0, .17*np.cos(t), .17*np.sin(t)), .010, K, 7) for t in np.arange(5)*2*PI/5]; m.add(g, None, (.52, 0, T+.36))
    x = -.85; sl(m, [(.20, T-.02), (.20, T+.04), (.13, T+.07), (.13, T+.22), (.19, T+.24), (.19, T+.28), (0, T+.29)], K, (x, 0, 0), 30, 24); [(sl(m, [(.075, T+.28), (.085, T+.32), (.085, T+.62), (.05, T+.66), (.03, T+.74), (0, T+.75)], 'bronze', (x, y, 0), 22, 20), m.tube([(x, y, T+.70), (x+.34, y, T+.70)], .012, 'steel', 8)) for y in (-.10, .10)]; m.tube([(x-.12, 0, T+.16), (x-.30, 0, T+.18), (x-.38, 0, T+.30), (x-.38, 0, up)], .07, 'copper', 18)      # safety valves with their waste pipe
    m.col = []; e = lin(-1, 1, 9)
    for a, b in zip(e, e[1:]): w = float(RL*np.sqrt(1-min(abs(a), abs(b))**2*.96)); m.col.append((-h, -w, ZC+RL*a, h, w, ZC+RL*b))
    for s in ((1, -1) if double else (1,)): x_ = sorted((s*(h-.05), s*(h+.60))); m.col.append((x_[0], -1.74, ZC-.25, x_[1], 1.74, ZC+1.80))
    [m.col.append((x-.2, -1.86, 0, x+.2, 1.86, 1.3)) for x in ((-h+.75, 0, h-.75) if double else (-h+.7, h-.7))]; return m
def fires(L=6.10, double=True):                                        # glowing beds on the grates, the bright combustion chambers behind them, embers in the ash pits, light in the air registers
    m = Mesh(); h = L/2; q = np.random.default_rng(6)
    for k in range(2 if double else 1):
        g = Mesh()
        for i, (y, z) in enumerate(FUR):
            X = lin(-.16, -1.98, 34); Y = lin(-1, 1, 19); ph = q.uniform(0, 6, 4); H = lambda x, u: -.05+(.115+.05*np.sin(3*x+ph[0])+.035*np.sin(11*x+7*u+ph[1])+.030*np.sin(17*u-5*x+ph[2])+.015*np.sin(41*x+31*u))*min(1, (-.10-x)/.14)*(1-.25*u**4)
            g.grid([[(x, y+.525*u, z+H(x, u)) for u in Y] for x in X], 'coalfire', flip=True); turned(g, (-2.0, y, z), [(.53, 0), (0, 0)], 'fire', 40); g.grid([[(x, y+.40*u, z-.40+.02*np.sin(23*x+ph[3])*np.sin(9*u)) for u in Y] for x in lin(-.05, -1.9, 24)], 'embers', flip=True)
            if AJAR[k][i] < .3: [g.quads([[(.0915, y+.02+u, z+.18-.050), (.0915, y+.02+u+.012, z+.18-.050), (.0915, y+.02+u+.012, z+.18+.050), (.0915, y+.02+u, z+.18+.050)]], 'embers') for u in (-.058, -.036, .024, .046)]
        m.add(g, rotz(PI) if k else None, (-h if k else h, 0, ZC))
    return m
def uptake():                                                          # riveted breeching from the smoke box to the casing above: stiffeners, damper spindle, soot doors
    m = Mesh(); z1 = ROOF-4.4; S = [(.50, -.02, 1.10, 1.60), (1.30, -.10, 1.02, 1.42), (2.3, -.62, .90, 1.18), (z1, -.90, .90, 1.10)]; C = lambda s: [(s[1], -s[3], s[0]), (s[2], -s[3], s[0]), (s[2], s[3], s[0]), (s[1], s[3], s[0])]
    for a, b in zip(S, S[1:]):
        p, q = C(a), C(b); m.quads([[p[i], p[(i+1) % 4], q[(i+1) % 4], q[i]] for i in range(4)], D); n = max(2, int((b[0]-a[0])/.55))
        for j in range(n+1): u = j/n; r = [tuple(A(s)*(1-u)+A(t)*u) for s, t in zip(p, q)]; m.tube([*r, r[0]], .022 if j in (0, n) else .014, D, 7)
        for i in range(4): m.tube([p[i], q[i]], .020, D, 7); e = A(p[(i+1) % 4])-p[i]; nrm = norm(np.cross(e, A(q[i])-p[i])); X_ = norm(e); M = np.stack([X_, np.cross(nrm, X_), nrm], 1); [m.add(M1(lambda g: g.lathe([(.015, 0), (.012, .008), (0, .011)], D, n=6)), M, tuple((A(p[i])*(1-s)+A(p[(i+1) % 4])*s)*(1-t)+(A(q[i])*(1-s)+A(q[(i+1) % 4])*s)*t)) for s in (.05, .95) for t in lin(.08, .92, max(3, int((b[0]-a[0])/.16)))]
    for y in (-.75, .75): x = 1.07; rb(m, (x-.04, y-.27, .62), (x+.03, y+.27, 1.12), D, .012); rb(m, (x+.028, y-.22, .67), (x+.040, y+.22, 1.07), D, .008); [rb(m, (x+.038, y+q*.13-.02, .60), (x+.056, y+q*.13+.02, 1.14), K, .004) for q in (-1, 1)]; m.tube([(x+.04, y-.05, .84), (x+.08, y-.04, .84), (x+.08, y+.04, .84), (x+.04, y+.05, .84)], .009, 'steel', 8)
    m.cyl((.45, -1.45, 1.75), (.45, 1.45, 1.75), .024, 'steel', 12); m.tube([(.45, 1.43, 1.75), (.62, 1.45, 1.55), (.80, 1.46, 1.32)], .016, K, 9); return m
LIB = dict(boiler=(boiler, 0, 0, (7.3, 4.85), 1), boiler1=(lambda: boiler(3.60, False), 0, 0, (4.3, 4.85), 1), furnace_fire=(fires, 0, 0, (0, 0), 0), furnace_fire1=(lambda: fires(3.60, False), 0, 0, (0, 0), 0), uptake=(uptake, 0, 0, (1.8, 3.4), 0))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    import time
    for k, v in LIB.items(): t = time.time(); m = v[0](); T = m.arrays()[0]; assert np.isfinite(T).all(), k; print(f'{k:15s}{len(T):7d} tris lo {T.reshape(-1, 3).min(0).round(3)} hi {T.reshape(-1, 3).max(0).round(3)} foot {v[3]} {time.time()-t:.1f} s')
