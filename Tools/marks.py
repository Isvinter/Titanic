"""What is cut, painted and hung on the outside of the shell: name on both bows, name and port of registry round the counter, scales of feet at stem and stern post, the two bower anchors in their hawse pipes.
Names 18 in, port of registry 12 in, cut into the plates and painted yellow: rigging plans as quoted in forum posts at Encyclopedia Titanica (not seen myself). Place along the side, width of the letters and figures instead of Roman numerals: assumed."""
import numpy as np
from meshlib import *
from props import rb
PI = np.pi; lin = np.linspace; W = .17
def ring(cu, cv, ru, rv, a, b, w, n=14): t = np.radians(lin(a, b, n)); o = np.stack([cu+ru*np.cos(t), cv+rv*np.sin(t)], 1); i = np.stack([cu+(ru-w)*np.cos(t), cv+(rv-w)*np.sin(t)], 1); return [[o[k], o[k+1], i[k+1], i[k]] for k in range(n-1)]
def bar(u0, v0, u1, v1): return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
def slant(u0, v0, u1, v1, w): return [(u0-w/2, v0), (u0+w/2, v0), (u1+w/2, v1), (u1-w/2, v1)]
def glyph(c, w=W):                                                      # -> width, quads in units of the letter height
    q = w; d = w*1.12
    if c == 'T': return .74, [bar(0, 1-q, .74, 1), bar(.37-q/2, 0, .37+q/2, 1-q)]
    if c == 'I': return q, [bar(0, 0, q, 1)]
    if c == 'A': return .84, [slant(d/2, 0, .42-.02, 1, d), slant(.84-d/2, 0, .42+.02, 1, d), bar(.20, .22, .64, .22+q*.9)]
    if c == 'V': return .84, [slant(.42-.02, 0, d/2, 1, d), slant(.42+.02, 0, .84-d/2, 1, d)]
    if c == 'N': return .76, [bar(0, 0, q, 1), bar(.76-q, 0, .76, 1), slant(.76-q*.62, 0, q*.62, 1, d*1.1)]
    if c == 'C': return .76, ring(.39, .5, .39, .5, 48, 312, q, 20)
    if c == 'O': return .80, ring(.40, .5, .40, .5, 0, 360, q, 29)
    if c == 'L': return .60, [bar(0, 0, q, 1), bar(q, 0, .60, q)]
    if c == 'E': return .64, [bar(0, 0, q, 1), bar(q, 0, .64, q), bar(q, 1-q, .64, 1), bar(q, .5-q*.42, .56, .5+q*.5)]
    if c in 'PR':
        h = .29; cv = 1-h; L = [bar(0, 0, q, 1), bar(q, 1-q, .38, 1), bar(q, 1-2*h, .38, 1-2*h+q), *ring(.38, cv, h, h, -90, 90, q, 11)]; return .68, L+([slant(.68-d/2, 0, .36, 1-2*h+.01, d)] if c == 'R' else [])
    r = .29; lo = .28; up = .25
    return .58, {'0': ring(r, .5, r, .5, 0, 360, q, 25), '1': [bar(.24, 0, .24+q, 1), [(.06, .74), (.24, .84), (.24, 1), (.06, .88)]], '2': ring(r, .71, r, .29, -25, 170, q, 13)+[slant(.13, q, .46, .62, d*1.1), bar(0, 0, .58, q)], '3': ring(.27, 1-up, .27, up, -90, 165, q, 13)+ring(r, lo, r, lo, -165, 90, q, 13),
        '4': [bar(.34, 0, .34+q, 1), bar(0, .22, .58, .22+q), slant(.07, .22+q, .36, 1, d)], '5': [bar(.06, 1-q, .54, 1), bar(.06, .48, .06+q, 1-q)]+ring(r, .32, r, .32, -160, 135, q, 16), '6': ring(r, .31, r, .31, 0, 360, q, 21)+ring(.42, .46, .42, .54, 100, 180, q, 9), '7': [bar(0, 1-q, .58, 1), slant(.20, 0, .50, 1-q, d)], '8': ring(r, lo, r, lo, 0, 360, q, 21)+ring(r, 1-up, .26, up, 0, 360, q, 21), '9': ring(r, .69, r, .31, 0, 360, q, 21)+ring(.16, .54, .42, .54, -80, 0, q, 9)}[c]
def text(s, gap):                                                      # quads of a line, centred on u = 0
    L, u = [], 0.
    for c in s: w, q = glyph(c); L += [[(a+u, b) for a, b in k] for k in q]; u += w+gap
    return [np.array([(a-(u-gap)/2, b) for a, b in k]) for k in L]
class Skin:                                                            # first plate met from outside
    def __init__(s, P): s.a = P[:, 0]; s.e1 = P[:, 1]-s.a; s.e2 = P[:, 2]-s.a; s.lo = P.min(1); s.hi = P.max(1); s.box = {}
    def near(s, O, D):                                                  # plates of the square metre a level ray goes through, kept for the next one
        i = 0 if abs(D[1]) > .5 else 1; key = (i, int(np.floor(O[i])), int(np.floor(O[2])))
        if key not in s.box: k = (s.lo[:, i] <= key[1]+1.01) & (s.hi[:, i] >= key[1]-.01) & (s.lo[:, 2] <= key[2]+1.01) & (s.hi[:, 2] >= key[2]-.01); s.box[key] = (s.a[k], s.e1[k], s.e2[k])
        return s.box[key]
    def hit(s, O, D):                                                  # O far outside, D towards the ship, along x or y
        a, e1, e2 = s.near(O, D); h = np.cross(D, e2); g = (e1*h).sum(1); ok = abs(g) > 1e-10; f = 1/np.where(ok, g, 1); t_ = O-a; u = f*(t_*h).sum(1); q = np.cross(t_, e1); v = f*(q @ D); t = f*(e2*q).sum(1); ok &= (u >= -1e-6) & (v >= -1e-6) & (u+v <= 1+1e-6) & (t > 0)
        return O+D*t[ok].min() if ok.any() else None
def paint(m, quads, place, mat, lift=.005, step=.06):                  # lay flat quads on the plating: place(u, v) -> point and outward normal
    n = 0
    for q in quads:
        q = np.asarray(q, float); a = max(1, int(np.ceil(max(np.linalg.norm(q[1]-q[0]), np.linalg.norm(q[2]-q[3]))/step))); b = max(1, int(np.ceil(max(np.linalg.norm(q[3]-q[0]), np.linalg.norm(q[2]-q[1]))/step))); G = []
        for j in range(b+1):
            row = []
            for i in range(a+1): s, t = i/a, j/b; p = (q[0]*(1-s)+q[1]*s)*(1-t)+(q[3]*(1-s)+q[2]*s)*t; c, nn = place(*p); row.append((c+nn*lift, nn))
            G.append(row)
        for j in range(b):
            for i in range(a): K = [G[j][i], G[j][i+1], G[j+1][i+1], G[j+1][i]]; P = np.array([k[0] for k in K]); nn = K[0][1]; P = P if np.dot(np.cross(P[2]-P[0], P[3]-P[1]), nn) > 0 else P[::-1]; m.quads([P], mat); n += 1
    return n
def build(G):
    FT, zf, ch, shell = G['FT'], G['zf'], G['ch'], G['CH']['shell']; P = shell.arrays()[0]; P = P.reshape(-1, 3, 3); S = Skin(P); nq = 0
    def side(x, z, sg): return S.hit(np.array([x, sg*30., z]), np.array([0, -sg*1., 0]))
    def flat(x, z, sg, e=.08):                                         # point on the side with its normal
        p = side(x, z, sg); a, b, c, d = side(x-e, z, sg), side(x+e, z, sg), side(x, z-e, sg), side(x, z+e, sg); n = norm(np.cross((b-a) if a is not None and b is not None else [1, 0, 0], (d-c) if c is not None and d is not None else [0, 0, 1])); return p, n*(1 if n[1]*sg > 0 else -1)
    H = 18*.0254; h = 12*.0254
    for sg in (-1, 1):                                                 # both bows, abaft the anchors; the line follows the sheer, a hand below the yellow band
        xc = 118.6; z0 = lambda x: float(zf('C', x))-.42-.16-H
        nq += paint(ch(xc, 'C', '_tread'), text('TITANIC', .30), lambda u, v: flat(xc+sg*u*H, z0(xc+sg*u*H)+v*H, sg), 'gold', step=.12)
    zc = float(zf('C', -137.))
    def astern(y, z, e=.06):                                           # laid on from right astern; the centre line is a soft knuckle
        g = lambda y, z: S.hit(np.array([-175., y, z]), np.array([1., 0, 0])); n = norm(np.cross(g(y, z+e)-g(y, z-e), g(y+e, z)-g(y-e, z))); return g(y, z), n*(1 if n[0] < 0 else -1)
    for t, hh, z in (('TITANIC', H, zc-.42-.20-H), ('LIVERPOOL', h, zc-.42-.20-H-.26-h)): nq += paint(ch(-136., 'C', '_tread'), text(t, .34), lambda u, v: astern(u*hh, z+v*hh), 'gold', step=.10)      # seen from astern port is on the left
    f6 = 6*.0254
    for sg in (-1, 1):                                                 # the lower edge of a figure is the line of its draught
        for xs, rng, s_ in ((lin(131.5, 118, 541), range(12, 45), -1), (lin(-137.5, -112, 1021), range(8, 45), 1)):
            for ft in rng:
                z = ft*FT; x0 = next((x for x in xs if (p := side(x, z+.07, sg)) is not None and abs(p[1]) > .05), None)
                if x0 is None: continue
                T_ = text(str(ft), .16); w = max(q[:, 0].max() for q in T_)*f6; xc = x0+s_*((.22 if s_ < 0 else .48)+w)      # clear of the pintles
                if all(side(xc+e, z+c, sg) is not None for e in (-w-.1, w+.1) for c in (-.08, f6+.08)): nq += paint(ch(xc, 'C', '_tread'), T_, lambda u, v: flat(xc+sg*u*f6, z+v*f6, sg, .05), 'paint_white', step=.08)
    import gangway                                                     # seams and rivets of the gangway doors
    for d, x in gangway.PLACES:
        r = next(r for r in G['R'] if r['deck'] == d and r['x0'] < x < r['x1'] and r['hullS']); X = gangway.spot(r, x, G['ports']); w, hh, z = gangway.WD/2, gangway.HT, float(zf(d, X)); q = .011
        for sg in (-1, 1): paint(ch(X, d, '_tread'), [np.array(bar(*b)) for b in ((-w-q, 0, -w+q, hh), (w-q, 0, w+q, hh), (-w, -q, w, q), (-w, hh-q, w, hh+q), (-q, 0, q, hh))], lambda u, v: flat(X+u, z+v, sg), 'black', .004, .15); paint(ch(X, d, '_tread'), [np.array(bar(u-.012, v-.012, u+.012, v+.012)) for v in np.arange(.06, hh, .11) for u in (-w-.05, -w+.05, w-.05, w+.05)], lambda u, v: flat(X+u, z+v, sg), 'hull_side', .012, .05)
    for sg in (-1, 1):
        p, n = flat(124.6, 21.35, sg, .5); up = norm(np.array([0, 0, 1.])-n*n[2]); g = bower()
        ch(124.6, 'C', '_tread').add(g, np.stack([n, np.cross(up, n), up], 1), p)
    return nq
def bower():                                                           # stockless anchor hove right home: shank in the pipe, head under its lip, flukes flat against the side. x away from the plating, z up
    m = Mesh(); K = 'iron'; t = lin(0, 2*PI, 49)
    sec = [(-.25, 1.24), (.06, 1.22), (.10, 1.16), (.12, 1.07), (.20, 1.0), (.23, .92), (.20, .84), (.09, .80), (.066, .80)]; m.grid([[(x, .54*k*np.cos(a), .68*k*np.sin(a)) for a in t] for x, k in sec], K, flip=True, closed=True); m.tris([[(.068, 0, 0), (.068, .44*np.cos(a), .55*np.sin(a)), (.068, .44*np.cos(b), .55*np.sin(b))] for a, b in zip(t, t[1:])], 'black')
    A_ = [(-.12, .10, .15, .17), (.20, -.22, .16, .18), (.40, -.95, .19, .20)]; R = [[(x-c*.75, y_*w, z-c*.5) for c, y_ in ((-h, -.7), (-h, .7), (-h*.6, 1), (h*.6, 1), (h, .7), (h, -.7), (h*.6, -1), (-h*.6, -1), (-h, -.7))] for x, z, h, w in A_]; m.grid(R, K, flip=True)
    rb(m, (.10, -1.12, -1.34), (.66, 1.12, -.90), K, .10); m.cyl((.40, -1.22, -1.10), (.40, 1.22, -1.10), .15, K, 24); rb(m, (.14, -.34, -1.48), (.62, .34, -1.28), K, .07)
    for s in (-1, 1):
        L = [(-1.02, .42, 1.06, .34, .20), (-.55, .50, 1.05, .32, .17), (.05, .58, .98, .26, .125), (.55, .66, .88, .20, .075), (.80, .74, .80, .17, .03)]; G = [[(x+h*v, s*(y0+(y1-y0)*u), z) for u, v in ((0, 0), (.12, .8), (.5, 1), (.88, .8), (1, 0), (.88, -.8), (.5, -1), (.12, -.8), (0, 0))] for z, y0, y1, x, h in L]; m.grid(G, K, flip=s > 0)
        m.tris([[G[-1][0], G[-1][i], G[-1][i+1]][::-1 if s < 0 else 1] for i in range(1, 8)], K)
    return m
