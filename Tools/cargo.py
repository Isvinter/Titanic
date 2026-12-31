"""Luggage, cargo and the gear of holds and stokeholds. Origin on the floor, back towards -x."""
import numpy as np
from meshlib import *
from props import rb
from smalls import sl, UP, M1
from fittings import ringt
from stores import board
from topside import plate, bolts
from deckgear import rope
import labels as LB
PI = np.pi; lin = np.linspace; r_ = np.random.default_rng; F = lambda f, *a, **k: (lambda: f(*a, **k))
SIDE = {(1, 0): roty(PI/2), (-1, 0): roty(-PI/2), (0, 1): rotx(-PI/2), (0, -1): rotx(PI/2), None: None}
def heads(m, P, side, mat, r=.0035, n=6):                              # row of nail heads on a face
    for p in P: m.add(M1(lambda g: g.lathe([(r, 0), (r*.75, r*.45), (0, r*.6)], mat, n=n)), SIDE[side], p)
# ---- luggage
def trunk(kind=0, sticks=()):                                          # 0 canvas and slats, 1 hide, 2 domed with embossed tin, 3 black with initials
    m = Mesh(); X, Y, Hh = .268, .478, .555; seam = .375 if kind != 2 else .345; cover = ('canvas', 'hide_dark', 'leather_green', 'leather_black')[kind]; W = 'oak' if kind != 3 else 'mahogany'; B = 'brass' if kind != 2 else 'iron'; e = .004
    rb(m, (-X, -Y, .008), (X, Y, seam-.002), cover, .010); rb(m, (-X+.006, -Y+.006, seam-.004), (X-.006, Y-.006, seam+.004), 'black', .002)
    if kind != 2: rb(m, (-X, -Y, seam+.002), (X, Y, Hh), cover, .010); top = lambda x: Hh
    else:                                                              # domed lid
        t = lin(0, PI, 25); zc = seam+.055; hz = Hh+.02-zc; top = lambda x: zc+hz*np.sqrt(max(0, 1-(x/X)**2)); prof = [(X, seam+.002)]+[(X*np.cos(a), zc+hz*np.sin(a)) for a in t]+[(-X, seam+.002)]; m.grid([[(x, y, z) for x, z in prof] for y in (-Y, Y)], cover, flip=True)
        for s in (-1, 1): c = (0, s*Y, seam+.002); m.tris([[c, (a[0], s*Y, a[1]), (b[0], s*Y, b[1])][::s] for a, b in zip(prof, prof[1:])], cover)
    # slats and metal bands
    ys = (-.452, -.155, .155, .452)
    for y in ys:
        for x in (-1, 1): board(m, (min(x*X, x*(X+.012)), y-.024, .012), (max(x*X, x*(X+.012)), y+.024, seam-.012), W, 2); board(m, (min(x*X, x*(X+.012)), y-.024, seam+.012), (max(x*X, x*(X+.012)), y+.024, Hh-.006 if kind != 2 else seam+.05), W, 2)
        if kind != 2: board(m, (-X+.004, y-.024, Hh), (X-.004, y+.024, Hh+.012), W, 0); heads(m, [(x, y+d, Hh+.012) for x in lin(-X+.03, X-.03, 6) for d in (-.012, .012)], None, B)
        else: q = [(X*np.cos(a), zc+hz*np.sin(a)) for a in lin(.05, PI-.05, 25)]; o = [(x*1.045, zc+(z-zc)*1.06) for x, z in q]; m.grid([[(x, y-.022, z) for x, z in o], [(x, y+.022, z) for x, z in o]], W, flip=True); [m.grid([[(x, y+s*.022, z) for x, z in q], [(x, y+s*.022, z) for x, z in o]][::s], W, flip=True) for s in (-1, 1)]
        heads(m, [(X+.012, y, z) for z in (.04, .14, .24, .33)], (1, 0), B)
    for z in (.012, seam-.012, seam+.012)+(() if kind == 2 else (Hh-.006,)):
        for s in (-1, 1): rb(m, (min(s*X, s*(X+.0025)), -Y-.002, z-.011), (max(s*X, s*(X+.0025)), Y+.002, z+.011), B, .001); rb(m, (-X-.002, min(s*Y, s*(Y+.0025)), z-.011), (X+.002, max(s*Y, s*(Y+.0025)), z+.011), B, .001)
        heads(m, [(X+.0025, y, z) for y in np.arange(-Y+.03, Y, .058)], (1, 0), B, .0026); [heads(m, [(x, s*(Y+.0025), z) for x in np.arange(-X+.03, X-.01, .058)], (0, s), B, .0026) for s in (-1, 1)]
    for s in (-1, 1):
        for q in (-1, 1):
            for z0, z1 in ((0, .062),)+(() if kind == 2 else ((Hh-.050, Hh+.012),)): a, b = sorted((s*(X-.052), s*(X+.007))); c, d = sorted((q*(Y-.052), q*(Y+.007))); rb(m, (a, c, z0), (b, d, z1), B, .014); heads(m, [(s*(X+.007), q*(Y-.032), (z0+z1)/2)], (s, 0), B, .004); heads(m, [(s*(X-.032), q*(Y+.007), (z0+z1)/2)], (0, q), B, .004)
            rb(m, *[tuple(min(u, v) if k == 0 else max(u, v) for u, v in zip((s*(X-.010), q*(Y-.010), .06), (s*(X+.004), q*(Y+.004), (Hh-.05) if kind != 2 else seam+.04))) for k in (0, 1)], B, .003)
    rb(m, (X, -.055, seam-.085), (X+.006, .055, seam+.012), B, .003); rb(m, (X+.005, -.020, seam-.060), (X+.014, .020, seam+.030), B, .004); m.add(M1(lambda g: g.lathe([(.009, 0), (.009, .003), (.003, .003), (.003, .001), (0, .001)], B, n=16)), roty(PI/2), (X+.0135, 0, seam-.038)); heads(m, [(X+.006, s*.045, z) for s in (-1, 1) for z in (seam-.075, seam-.012)], (1, 0), B)
    for s in (-1, 1): y = s*.30; rb(m, (X, y-.022, seam-.060), (X+.005, y+.022, seam-.018), B, .002); rb(m, (X+.002, y-.014, seam-.050), (X+.012, y+.014, seam+.036), B, .003); rb(m, (X, y-.022, seam+.014), (X+.005, y+.022, seam+.050), B, .002); rb(m, (-X-.006, y-.03, seam-.045), (-X-.001, y+.03, seam+.045), B, .002); m.cyl((-X-.006, y-.03, seam), (-X-.006, y+.03, seam), .006, B, 10)
    for s in (-1, 1):                                                  # leather handles at the ends
        y = s*(Y+.012); u = lin(-1, 1, 13); G = [[(.115*a, y+s*(.018*(1-a**4))+s*w[0], .262+.012*(1-a*a)+w[1]) for a in u] for w in ((0, -.014), (.007, -.012), (.010, 0), (.007, .012), (0, .014), (-.004, 0), (0, -.014))]; m.grid(G, 'leather_brown', flip=s > 0)
        for x in (-.118, .118): rb(m, (x-.020, min(s*Y, s*(Y+.016)), .238), (x+.020, max(s*Y, s*(Y+.016)), .292), B, .005); heads(m, [(x+d, s*(Y+.016), .265) for d in (-.011, .011)], (0, s), B)
    for n, y, z, w, t in sticks: LB.stick(m, (X+.0015, y, z), (1, 0, 0), w, n, t); LB.stick(m, (-X-.0015, -y, z), (-1, 0, 0), w, n, -t)
    if kind != 2: LB.stick(m, (0, .305, Hh+.001), (0, 0, 1), .22, 'hotel2', .3)
    m.col = [(-X, -Y, 0, X, Y, Hh)]; return m
def planks_(a, b, r, w=(.09, .15), gap=(.003, .010)):                  # uneven board widths filling a..b
    O = []; p = a
    while p < b-.035:
        q = p+r.uniform(*w); q = b if b-q < .05 else q; O.append((p, q)); p = q+r.uniform(*gap)
    return O
def crate(sx=.80, sy=.80, h=.64, marks=(), sd=1, band=False, wood='pine', brace=False, beckets=False):      # nailed deal case: uneven boards, corner battens, skids, stencilled marks
    m = Mesh(); r = r_(sd); X, Y = sx/2-.018, sy/2-.018; t = .018; z0 = .045; rb(m, (-X+t+.006, -Y+t+.006, z0+t), (X-t-.006, Y-t-.006, h-t-.006), 'black', .002)
    for x in (-X+.07, 0, X-.07): board(m, (x-.04, -Y, 0), (x+.04, Y, z0), wood, 1)
    for a, b in planks_(-X, X, r): board(m, (a, -Y, z0), (b, Y, z0+t), wood, 1); dz = r.uniform(-.002, .001); board(m, (a, -Y-.016, h-t+dz), (b, Y+.016, h+dz), wood, 1); heads(m, [((a+b)/2+u, s*(Y-.008), h+dz) for s in (-1, 1) for u in (-(b-a)*.28, (b-a)*.28)], None, 'iron')
    for a, b in planks_(z0, h-t-.002, r):
        for s in (-1, 1):
            j, k = r.uniform(-.002, .002, 2); board(m, (min(s*X, s*(X-t)), -Y+j, a), (max(s*X, s*(X-t)), Y+k, b), wood, 1); board(m, (-X+t+.001+j*.3, min(s*Y, s*(Y-t)), a), (X-t-.001, max(s*Y, s*(Y-t)), b), wood, 0)
            heads(m, [(s*(X+.018), q*(Y-.045)+u, (a+b)/2+v) for q in (-1, 1) for u, v in ((-.018, -.02), (.018, .02))], (s, 0), 'iron'); heads(m, [(q*(X-.045)+u, s*(Y+.018), (a+b)/2+v) for q in (-1, 1) for u, v in ((-.018, .02), (.018, -.02))], (0, s), 'iron')
    for s in (-1, 1):
        for q in (-1, 1): board(m, (min(s*X, s*(X+.018)), q*(Y-.045)-.045, z0*.4), (max(s*X, s*(X+.018)), q*(Y-.045)+.045, h-t-.002), wood, 2); board(m, (q*(X-.045)-.045, min(s*Y, s*(Y+.018)), z0*.4), (q*(X-.045)+.045, max(s*Y, s*(Y+.018)), h-t-.002), wood, 2)
        if brace:
            for ax in (0, 1):
                A0, B0 = (Y, X) if ax == 0 else (X, Y); d = A([2*(A0-.09), h-t-.12]); l = np.hypot(*d); g = Mesh(); board(g, (0, -l/2, -.045), (.018, l/2, .045), wood, 1); M = SIDE_[(ax, s)]; m.add(g, M@rotx(np.arctan2(d[1], d[0])*(1 if s > 0 else -1)), ((s*B0, 0, (h+.05)/2) if ax == 0 else (0, s*B0, (h+.05)/2)))
        if beckets: P = [(-.10, .0, .0), (-.10, .012, -.05), (-.05, .020, -.10), (.05, .020, -.10), (.10, .012, -.05), (.10, .0, .0)]; rope(m, [(x, s*(Y+.004+y), h*.72+z) for x, y, z in P], .009); [m.add(M1(lambda g: sl(g, [(0, -.018), (.016, -.010), (.018, .004), (.010, .016), (0, .018)], 'rope', n=12, k=12)), None, (x, s*(Y+.012), h*.72+.004)) for x in (-.10, .10)]
    if band:
        for y in (-Y*.5, Y*.5): [rb(m, (min(s*(X-.001), s*(X+.0015)), y-.014, z0), (max(s*(X-.001), s*(X+.0015)), y+.014, h), 'iron', .0006) for s in (-1, 1)]; rb(m, (-X, y-.014, h-.001), (X, y+.014, h+.0025), 'iron', .0006); heads(m, [(s*(X+.0015), y, z) for s in (1,) for z in lin(z0+.05, h-.05, 4)], (1, 0), 'iron'); heads(m, [(x, y, h+.0025) for x in lin(-X+.05, X-.05, 5)], None, 'iron')
    for i, n in enumerate(((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))):
        if marks: LB.stick(m, (n[0]*(X+.0012), n[1]*(Y+.0012), h*.52), n, min(.54, 2*min(X, Y)-.19), marks[i % 2])
    m.col = [(-X-.015, -Y-.015, 0, X+.015, Y+.015, h)]; return m
SIDE_ = {(0, 1): np.eye(3), (0, -1): rotz(PI), (1, 1): rotz(PI/2), (1, -1): rotz(-PI/2)}
# ---- stokehold
def lump(sd=1, s=.1):                                                  # coal: a rounded body cleft by plane faces
    from scipy.spatial import ConvexHull; r = r_(sd); cut = r.normal(size=(13, 3)); cut /= np.linalg.norm(cut, axis=1, keepdims=True); far = r.uniform(.56, .90, 13); n = 420; i = np.arange(n)+.5; b = np.arccos(1-2*i/n); a = PI*(1+5**.5)*i; Q = np.stack([np.cos(a)*np.sin(b), np.sin(a)*np.sin(b), np.cos(b)], 1); q = Q@cut.T
    P = Q*np.minimum(np.min(np.where(q > .05, far/np.maximum(q, .05), 9), 1), 1)[:, None]*A([1, .8, .72])*s; P -= [0, 0, P[:, 2].min()]; T = P[ConvexHull(P).simplices]; o = (np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])*(T.mean(1)-P.mean(0))).sum(1) < 0; T[o] = T[o][:, ::-1]; m = Mesh(); m.tris(T, 'coal'); return m
def barrow():                                                          # trimmer's barrow: riveted plate body, one spoked iron wheel, bent bar handles and legs
    m = Mesh(); K = 'iron'; b = [(-.30, -.24, .33), (.46, -.19, .30), (.46, .19, .30), (-.30, .24, .33)]; t = [(-.52, -.36, .72), (.72, -.32, .72), (.72, .32, .72), (-.52, .36, .72)]; c = A([.05, 0, .5]); plate(m, b, .005, K)
    for i in range(4):
        Q = [b[i], b[(i+1) % 4], t[(i+1) % 4], t[i]]; plate(m, Q, .005, K); a, e = A(b[i]), A(t[i]); m.tube([a, e], .008, K, 8); n = norm(np.cross(A(Q[1])-Q[0], A(Q[3])-Q[0])); n = n if n@(A(Q).mean(0)-c) > 0 else -n; z = n; x = norm(np.cross([0, 0, 1.], z)); M = np.stack([x, np.cross(z, x), z], 1)
        for u in (.035, .965): [m.add(M1(lambda g: g.lathe([(.009, 0), (.007, .005), (0, .007)], K, n=8)), M, tuple((A(Q[0])*(1-u)+A(Q[1])*u)*(1-v)+(A(Q[3])*(1-u)+A(Q[2])*u)*v+n*.0025)) for v in lin(.10, .90, 7)]
    m.tube([*t, t[0]], .012, K, 10)
    for s in (-1, 1): m.tube([(-1.16, s*.27, .60), (-1.02, s*.27, .60), (-.70, s*.26, .46), (-.32, s*.235, .312), (.46, s*.12, .262), (.62, s*.075, .235), (.80, s*.070, .200)], .017, K, 12); m.add(M1(lambda g: sl(g, [(0, 0), (.020, .004), (.024, .03), (.021, .08), (.024, .125), (.018, .135)], 'oak', n=16, k=18)), roty(PI/2), (-1.165, s*.27, .60)); m.tube([(-.36, s*.235, .32), (-.40, s*.25, .05), (-.38, s*.25, .012), (-.26, s*.25, .012), (-.20, s*.23, .12), (-.10, s*.215, .305)], .014, K, 10)
    w = Mesh(); R = .195; w.lathe([(R-.012, -.028), (R, -.028), (R+.003, 0), (R, .028), (R-.012, .028), (R-.012, -.028)], K, n=44); w.lathe([(.016, -.055), (.034, -.055), (.038, 0), (.034, .055), (.016, .055)], K, n=22); [w.cyl((.03*np.cos(a), .03*np.sin(a), .012*(-1)**k), ((R-.008)*np.cos(a), (R-.008)*np.sin(a), 0), .008, K, 8) for k, a in enumerate(np.arange(8)*PI/4)]; m.add(w, rotx(PI/2), (.66, 0, .198)); m.cyl((.66, -.085, .198), (.66, .085, .198), .014, 'steel', 12)
    [m.add(lump(20+k, .06+.03*(k % 3)/2), rotz(k), ((k*.37) % .72-.28, ((k*.53) % .40)-.2, .318)) for k in range(11)]; m.col = [(-.42, -.32, .30, .62, .32, .72), (-.44, -.27, 0, -.10, .27, .30), (.46, -.09, 0, .86, .09, .40), (-1.16, -.30, .44, -.42, .30, .64)]; return m
def fire_irons():                                                      # rack of the stokers' irons: slices, rakes, pricker bars and a shovel, each hooked by its eye
    m = Mesh(); K = 'iron'; rb(m, (0, -.50, 1.92), (.016, .50, 1.985), K, .003); [m.tube([(.012, y, 1.952), (.060, y, 1.945), (.075, y, 1.985)], .007, K, 8) for y in lin(-.42, .42, 7)]; rb(m, (0, -.50, .10), (.012, .50, .14), K, .003); [heads(m, [(.016, y, 1.952)], (1, 0), K, .009, 8) for y in (-.47, .47)]; r = r_(4)
    for i, y in enumerate(lin(-.42, .42, 7)):
        e = lambda z: (.058+.05*(1.95-z)/1.95, y+.006*np.sin(3*z+i), z); z1 = .10 if i % 3 != 2 else .06; ringt(m, (.058, y, 1.925), .030, .0075, K, 21, 0); m.tube([e(z) for z in lin(1.895, z1+.02, 14)], .0105, K, 10); x, _, _ = e(z1)
        if i % 3 == 0: plate(m, [(x, y-.05, .02), (x, y+.05, .02), (x, y+.045, .17), (x, y+.012, .24), (x, y-.012, .24), (x, y-.045, .17)], .010, K)
        elif i % 3 == 1: rb(m, (x-.006, y-.085, .045), (x+.012, y+.085, .115), K, .004); [m.cyl((x+.01, y+d, .08), (x+.075, y+d, .065), .008, K, 8, r2=.004) for d in (-.07, -.023, .023, .07)]
        else: m.cyl((x, y, .10), (x+.002, y, .012), .0125, K, 10, r2=.003)
    return m
def toolbox():                                                         # joiner's open box: dovetailed deal, turned bar, saw, hammer, chisels, brace, spanner
    m = Mesh(); W = 'pine'; board(m, (-.13, -.27, 0), (.13, .27, .014), W, 1); [board(m, (min(s*.13, s*.117), -.27, .012), (max(s*.13, s*.117), .27, .155), W, 1) for s in (-1, 1)]; board(m, (-.006, -.252, .012), (.006, .252, .13), W, 1)
    for s in (-1, 1): y0, y1 = sorted((s*.27, s*.254)); P = [(-.128, .012), (.128, .012), (.128, .155), (.045, .295), (-.045, .295), (-.128, .155)]; plate(m, [(x, (y0+y1)/2, z) for x, z in P], .015, W); [rb(m, (min(q*.1305, q*.112), s*.2705-.004, z), (max(q*.1305, q*.112), s*.2705+.004, z+.016), 'oak', .001) for q in (-1, 1) for z in np.arange(.02, .14, .034)]; m.add(M1(lambda g: g.lathe([(.022, 0), (.020, .006), (0, .008)], 'oak', n=16)), SIDE[(0, s)], (0, s*.270, .262))
    m.cyl((0, -.262, .262), (0, .262, .262), .0145, 'oak', 16); S = 'steel'
    plate(m, [(.040, -.20, .06), (.040, .16, .10), (.040, .16, .20), (.040, -.20, .125)], .0012, S); m.tube([(.040, .15, .12), (.040, .19, .10), (.040, .235, .115), (.040, .240, .16), (.040, .215, .195), (.040, .16, .185), (.040, .15, .12)], .010, 'mahogany', 10)      # saw
    m.tube([(.09, -.21, .035), (.09, .05, .10), (.09, .12, .118)], [.013, .010, .012], 'oak', 12); rb(m, (.055, .105, .10), (.125, .135, .135), 'steel_dark', .006); m.cyl((.055, .12, .118), (.036, .12, .118), .017, 'steel_dark', 14)                                    # hammer
    for k, x in enumerate((-.10, -.072, -.044)): a, b = A([x, -.19+.03*k, .03]), A([x+.004, .15+.02*k, .11+.02*k]); q = lambda u: a+(b-a)*u; m.tube([q(0), q(.02), q(.58)], [.002, .006, .0055], S, 8); m.tube([q(.57), q(.60), q(.75), q(.95), q(1)], [.008, .012, .014, .012, .006], ('oak', 'mahogany', 'oak')[k], 12)
    m.tube([(-.02, -.18, .10), (-.02, -.05, .125), (-.055, .0, .15), (-.055, .08, .165), (-.02, .13, .155), (-.02, .20, .17)], .0065, S, 9); m.add(M1(lambda g: sl(g, [(0, 0), (.022, .006), (.024, .016), (.010, .026)], 'mahogany', n=18, k=12)), rotx(PI/2), (-.02, .222, .174)); m.col = [(-.13, -.27, 0, .13, .27, .155), (-.03, -.27, .15, .03, .27, .29)]; return m
def stretcher():                                                       # ash poles with leather grips, laced canvas, folding iron spreaders, straps; hangs on two brackets
    m = Mesh(); L = 1.05; P = [(.05, 0.), (.05, .50)]; [m.cyl((x, -L, z), (x, L, z), .0175, 'oak', 16) for x, z in P]; [m.cyl((x, s*(L-.15), z), (x, s*(L-.01), z), .0205, 'leather_brown', 16) for x, z in P for s in (-1, 1)]
    Y = lin(-.86, .86, 45); Z_ = lin(.012, .488, 9); X = lambda y, z: .052+.018*np.sin(PI*(z-.012)/.476)+.002*np.sin(y*17+z*8); G = [[(X(y, z), y, z) for y in Y] for z in Z_]; m.grid(G, 'canvas'); m.grid(G, 'canvas', flip=True); [m.tube([(x, -.86, z), (x, .86, z)], .0205, 'canvas', 16) for x, z in P]
    [m.tube([(.072, y, z), (.066, y+.03, z+np.sign(.25-z)*.03)], .002, 'rope', 5) for z in (0, .5) for y in np.arange(-.84, .84, .06)]
    for y in (-.74, .74): m.tube([(.030, y, .015), (.022, y, .25), (.030, y, .485)], .008, 'iron', 9); [ringt(m, (.05, y, z), .021, .004, 'iron', 21, 1) for z in (0, .5)]; m.cyl((.016, y, .25), (.030, y, .25), .012, 'iron', 12)
    for y in (-.35, .35): Q = [(.078+.018*np.sin(PI*u), y+.004*np.sin(9*u), .5*u) for u in lin(-.03, 1.03, 15)]; [m.grid([[(a+dx, b-.02, c) for a, b, c in Q], [(a+dx, b+.02, c) for a, b, c in Q]], 'leather_brown', flip=f) for dx, f in ((.002, True), (0, False))]; ringt(m, (.100, y, .27), .020, .003, 'brass', 17, 0)
    for y in (-.62, .62): [(rb(m, (0, y-.022, z-.06), (.006, y+.022, z+.05), 'brass', .002), m.tube([(.004, y, z-.024), (.05, y, z-.026), (.076, y, z-.018), (.080, y, z+.012)], .007, 'brass', 9)) for z in (0, .5)]
    return m
# ---- holds and offices
def pillar(h=2.3):                                                     # wrought-iron deck pillar: foot and head flanges with bolts, moulded collars
    m = Mesh(); W = 'steel_white'; sl(m, [(.130, 0), (.130, .016), (.098, .024), (.084, .050), (.0705, .058), (.0705, .10), (.076, .108), (.076, .126), (.070, .134)], W, n=32, k=30); m.cyl((0, 0, .13), (0, 0, h-.13), .070, W, 32, caps=False); sl(m, [(.070, h-.134), (.077, h-.126), (.077, h-.108), (.0705, h-.10), (.0705, h-.062), (.090, h-.046), (.112, h-.024), (.130, h-.016), (.130, h)], W, n=32, k=30)
    bolts(m, (0, 0, .018), .112, 6, .011, 0, W); [m.lathe([(0, -.010), (.011, -.008), (.011, 0)], W, (.120*np.cos(a), .120*np.sin(a), h-.014), 6) for a in np.arange(6)*PI/3]; m.col = [(-.08, -.08, 0, .08, .08, h), (-.13, -.13, 0, .13, .13, .02)]; return m
def coldpipes(w=2.):                                                   # brine grid of the cold rooms, thick with frost: return bends, clips, valve and drip gutter
    m = Mesh(); W = 'paint_white'; r = r_(2); Z_ = np.arange(.32, 2.06, .112); y0 = w/2-.09
    for k, z in enumerate(Z_):
        u = lin(-y0, y0, 41); m.tube([(0, y, z) for y in u], .024+.0045*np.abs(np.sin(u*9+k*1.7))+.003*r.random(41), W, 14, caps=False)
        if k+1 < len(Z_): s = 1 if k % 2 else -1; m.tube([(0, s*(y0+.056*np.cos(a)), z+.056+.056*np.sin(a)) for a in lin(-PI/2, PI/2, 11)], .026, W, 14, caps=False)
    for y in (-w/2+.16, 0, w/2-.16): rb(m, (-.038, y-.02, .24), (-.028, y+.02, 2.10), W, .002); [m.tube([(-.030, y, z-.034), (.006, y, z-.036), (.034, y, z), (.006, y, z+.036), (-.030, y, z+.034)], .0055, 'iron', 7) for z in Z_[::3]]
    rb(m, (-.05, -w/2, .16), (.07, w/2, .175), 'steel_grey', .002); [rb(m, (min(a, b), -w/2, .16), (max(a, b), w/2, .20), 'steel_grey', .002) for a, b in ((.064, .070), (-.050, -.044))]
    for k in range(26): y = r.uniform(-y0, y0); z = Z_[r.integers(len(Z_))]; l = r.uniform(.02, .055); m.cyl((r.uniform(-.004, .010), y, z-.020), (0, y, z-.024-l), .005, W, 6, r2=.0008)      # icicles
    return m
def post_rack(w=2.):                                                   # pigeon-holes of the mail clerks with name strips, letters, sorting ledge and drawers
    m = Mesh(); W = 'pine'; X0, X1 = -.20, .13; z0, z1 = .74, 2.0; nx, nz = 12, 7; ys = lin(-w/2, w/2, nx+1); zs = lin(z0, z1, nz+1); r = r_(7); board(m, (X0, -w/2, z0), (X0+.010, w/2, z1), W, 1); [board(m, (X0, y-.006, z0), (X1, y+.006, z1), W, 2) for y in ys]; [board(m, (X0, -w/2, z-.006), (X1+.002, w/2, z+.006), W, 1) for z in zs]; rb(m, (X0-.0, -w/2-.02, z1), (X1+.035, w/2+.02, z1+.03), 'oak', .008)
    for i in range(nx):
        for j in range(nz):
            y, z = (ys[i]+ys[i+1])/2, zs[j]+.006; rb(m, (X1+.002, y-.045, z-.013), (X1+.004, y+.045, z+.001), 'paper', .0005); k = r.integers(0, 9)
            if k: g = Mesh(); [rb(g, (-.115+r.uniform(-.01, .02), -.062+r.uniform(-.006, .006), .0042*q), (.10+r.uniform(-.01, .02), .058, .0042*q+.0036), ('paper', 'linen', 'kraft')[r.integers(3)], .0006) for q in range(k)]; m.add(g, None, (-.045, y, z))
    board(m, (X0, -w/2, .66), (.40, w/2, .70), 'oak', 1); rb(m, (.392, -w/2, .645), (.408, w/2, .712), 'oak', .004)
    for i, y in enumerate((-.66, 0, .66)): rb(m, (X0+.02, y-.31, .50), (.375, y+.31, .655), W, .003); rb(m, (.372, y-.29, .515), (.386, y+.29, .645), 'oak', .003); m.tube([(.386, y-.05, .59), (.405, y-.045, .582), (.405, y+.045, .582), (.386, y+.05, .59)], .005, 'brass', 8)
    for x in (X0+.03, .345): [(rb(m, (x-.025, y-.028, 0), (x+.025, y+.028, .66), 'oak', .004)) for y in (-w/2+.05, 0, w/2-.05)]
    [board(m, (X0+.02, y-.018, .10), (.36, y+.018, .16), 'oak', 0) for y in (-w/2+.05, w/2-.05)]; board(m, (X0+.0, -w/2+.05, .105), (X0+.03, w/2-.05, .155), 'oak', 1); m.col = [(X0, -w/2, .66, .40, w/2, .71), (X0, -w/2, .7, X1, w/2, z1+.03), (X0, -w/2, 0, .37, -w/2+.08, .66), (X0, w/2-.08, 0, .37, w/2, .66), (X0, -w/2, .5, .38, w/2, .66)]; return m
def wallbars(w=.95, h=2.15):                                           # gymnasium wall bars: tapered cheeks, oval rungs, the top one standing forward
    m = Mesh(); W = 'oak'
    for y in (-w/2, 0, w/2): plate(m, [(0, y, 0), (.095, y, 0), (.095, y, h-.22), (.125, y, h-.08), (.125, y, h), (0, y, h)], .034 if y else .026, W); [m.add(M1(lambda g: g.lathe([(.010, 0), (.009, .003), (0, .004)], 'brass', n=12)), roty(PI/2), (.095, y, z)) for z in (.05, .9, 1.7)]
    for z in np.arange(.14, h-.18, .145): g = Mesh(); g.cyl((0, -w/2, 0), (0, w/2, 0), .0175, W, 14, caps=False); m.add(g, np.diag([.80, 1, 1.12]), (.064, 0, z))
    m.cyl((.103, -w/2, h-.055), (.103, w/2, h-.055), .019, W, 16, caps=False); m.col = [(0, -w/2-.02, 0, .10, w/2+.02, h)]; return m
def urinal():                                                          # fireclay stall between marble slabs, brass flush pipe and sparge ring, cistern with chain, grating
    m = Mesh(); P = 'porcelain'; a = lin(-PI/2, PI/2, 25); Z_ = [.07, .12, .30, .70, 1.05, 1.14, 1.20]; D = [.150, .205, .215, .215, .205, .170, .120]; back = .285; I = [[(back-d*1.05*np.cos(t), d*np.sin(t)*.98, z) for t in a] for z, d in zip(Z_, D)]; m.grid(I, P); m.grid(I, P, flip=True)
    for s in (-1, 1): rb(m, (0, min(s*.235, s*.31), 0), (.42, max(s*.235, s*.31), 1.30), 'marble', .010); y0, y1 = sorted((s*.200, s*.236)); rb(m, (.262, y0, .06), (.300, y1, 1.21), P, .012)
    rb(m, (0, -.236, 1.18), (.300, .236, 1.30), P, .018); rb(m, (0, -.31, 0), (.44, .31, .045), 'marble', .008); rb(m, (.10, -.17, .044), (.42, .17, .050), 'brass', .002); [m.box((.115+.028*k, -.16, .0495), (.127+.028*k, .16, .0512), 'black') for k in range(11)]
    m.tube([(.05, 0, 1.30), (.05, 0, 1.62)], .0125, 'brass', 14); [sl(m, [(.013, -.012), (.021, -.008), (.021, .008), (.013, .012)], 'brass', (.05, 0, z), 18, 12) for z in (1.315, 1.45, 1.605)]; m.tube([(.05, 0, 1.17), (.07, 0, 1.13), (.10, 0, 1.11)], .010, 'brass', 10); [m.tube([(.10, 0, 1.11), (.13, s*.08, 1.11), (.19, s*.15, 1.11)], .007, 'brass', 9) for s in (-1, 1)]
    rb(m, (0, -.18, 1.62), (.15, .18, 1.82), P, .014); rb(m, (0, -.19, 1.815), (.16, .19, 1.838), 'mahogany', .006); m.tube([(.075, .10, 1.835), (.10, .10, 1.862), (.20, .10, 1.845)], .005, 'brass', 8); [ringt(m, (.20, .10, z), .008, .0018, 'brass', 11, k % 2) for k, z in enumerate(np.arange(1.40, 1.835, .013))]; sl(m, [(0, 1.335), (.012, 1.342), (.014, 1.365), (.008, 1.385), (0, 1.392)], P, (.20, .10, 0), 16, 16)
    m.col = [(0, .235, 0, .42, .31, 1.3), (0, -.31, 0, .42, -.235, 1.3), (0, -.24, 0, .16, .24, 1.84), (0, -.31, 0, .44, .31, .05)]; return m
def weigh_scale():                                                     # platform scale for persons: cast base, fluted column, engraved beam with sliding poise, weights on their hanger
    m = Mesh(); K, G, B = 'iron', 'enamel_green', 'brass'; rb(m, (-.12, -.25, .012), (.33, .25, .085), G, .018); rb(m, (-.08, -.22, .083), (.31, .22, .100), K, .006); [rb(m, (-.065+.034*k, -.20, .099), (-.053+.034*k, .20, .104), K, .0015) for k in range(11)]; [m.lathe([(0, 0), (.026, 0), (.030, .008), (.020, .014)], K, (x, y, 0), 14) for x in (-.09, .30) for y in (-.21, .21)]
    c = (-.22, 0, 0); rb(m, (-.33, -.12, 0), (-.10, .12, .10), G, .018); sl(m, [(.095, .10), (.095, .115), (.070, .130), (.058, .17), (.052, .25), (.044, .70), (.040, 1.16), (.048, 1.20), (.062, 1.225), (.062, 1.24), (.050, 1.255)], G, c, 48, 40, ribs=(12, .035)); [ringt(m, (*c[:2], z), r, .006, B, 41, 2) for z, r in ((.135, .072), (1.195, .050))]
    rb(m, (-.245, -.33, 1.25), (-.195, .33, 1.275), G, .006); [rb(m, (-.235, y-.012, 1.27), (-.205, y+.012, 1.45), G, .005) for y in (-.30, .10)]; rb(m, (-.224, -.33, 1.405), (-.216, .33, 1.432), B, .0015); [rb(m, (-.2161, -.27+.0125*k, 1.408), (-.2154, -.2688+.0125*k, 1.408+(.013 if k % 4 else .021)), 'black', .0002) for k in range(30)]; rb(m, (-.232, -.095, 1.395), (-.208, -.055, 1.446), B, .004); m.lathe([(0, 0), (.007, .003), (.008, .012), (0, .016)], B, (-.22, -.075, 1.446), 12); m.add(M1(lambda g: sl(g, [(.018, -.02), (.018, .02)], B, n=18, k=4)), rotx(PI/2), (-.22, -.345, 1.418))
    m.tube([(-.22, .315, 1.405), (-.22, .315, 1.14)], .0035, 'steel', 8); sl(m, [(0, 1.118), (.042, 1.120), (.046, 1.126), (.044, 1.132), (0, 1.134)], B, (-.22, .315, 0), 28, 14); [sl(m, [(.006, z), (r, z), (r+.001, z+.004), (r+.001, z+.013), (r, z+.017), (.006, z+.017)], B, (-.22, .315, 0), 28, 12) for z, r in ((1.135, .038), (1.153, .038), (1.171, .032))]
    m.tube([(-.24, -.28, .88), (-.24, -.28, 1.25)], .009, B, 9); m.tube([(-.24, -.28, .90), (-.24, 0, .88), (-.24, .28, .90)], .009, B, 9); m.tube([(-.24, .28, .88), (-.24, .28, 1.25)], .009, B, 9); m.tube([(-.22, -.28, .895), (-.05, -.27, .90), (.02, -.24, .90)], .012, 'mahogany', 10); m.tube([(-.22, .28, .895), (-.05, .27, .90), (.02, .24, .90)], .012, 'mahogany', 10); m.col = [(-.12, -.25, 0, .33, .25, .10), (-.33, -.12, 0, -.10, .12, 1.25), (-.25, -.34, .86, -.18, .34, 1.46)]; return m
S1 = (('cabin', -.305, .24, .20, .03), ('hotel1', .305, .16, .19, -.1), ('wanted', .305, .455, .16, .06)); S2 = (('initials3', 0, .16, .24, 0), ('notwanted', -.305, .28, .20, -.05), ('hotel2', .305, .27, .19, .09)); S3 = (('hotel3', -.305, .20, .20, .08), ('wanted', .305, .24, .20, -.04)); S4 = (('initials2', 0, .16, .24, 0), ('cabin', .305, .27, .19, .05))
LIB = {k: (F(trunk, i, s), 45, .28, (.58, 1.0), 1) for k, i, s in (('trunk', 2, S3), ('trunk2', 0, S1), ('trunk3', 1, S2), ('trunk4', 3, S4))}
LIB.update({k: (F(crate, .80, .84, .64, mk, sd, band, 'pine', False, bk), 60, .40, (.85, .85), 1) for k, mk, sd, band, bk in (('crate', (), 1, False, True), ('crate2', ('southampton', 'number'), 2, True, False), ('crate3', ('fragile', 'sideup'), 3, False, True), ('crate4', ('machinery', 'newyork'), 4, True, False), ('crate5', ('wine', 'fragile'), 5, False, False))})
LIB.update(crate_big=(F(crate, 1.30, 1.34, 1.04, ('newyork', 'number'), 8, True, 'pine', True), 220, 1.7, (1.4, 1.4), 1), barrow=(barrow, 38, .006, (1.9, .8), 1), toolbox=(toolbox, 9, .012, (.28, .56), 1), stretcher=(stretcher, 0, 0, (.10, 2.12), 0), fire_irons=(fire_irons, 0, 0, (.18, 1.0), 0),
    coal1=(F(lump, 1, .10), 2.6, .002, (.2, .2), 1), coal2=(F(lump, 2, .075), 1.2, .0009, (.16, .16), 1), coal3=(F(lump, 3, .13), 5, .0038, (.3, .3), 1), pillar=(pillar, 0, 0, (.26, .26), 1), coldpipes=(coldpipes, 0, 0, (.1, 2.0), 0), post_rack=(post_rack, 0, 0, (.65, 2.05), 1), wallbars=(wallbars, 0, 0, (.14, 1.02), 1), urinal=(urinal, 0, 0, (.46, .63), 1), weigh_scale=(weigh_scale, 0, 0, (.70, .72), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    import time
    for k, v in LIB.items(): t = time.time(); m = v[0](); T = m.arrays()[0]; assert np.isfinite(T).all(), k; print(f'{k:15s}{len(T):7d} tris lo {T.reshape(-1, 3).min(0).round(3)} hi {T.reshape(-1, 3).max(0).round(3)} foot {v[3]} {time.time()-t:.1f} s')
