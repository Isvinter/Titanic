"""What stands on the open decks: docking bridge, skylights, ventilators, bell, flagstaffs. Origin on the deck, back towards -x."""
import numpy as np
from meshlib import *
from props import rb
from smalls import sl, UP, M1
from fittings import ringt
from stores import board
from deckgear import rope
PI = np.pi; lin = np.linspace; F = lambda f, *a, **k: (lambda: f(*a, **k)); W = 'paint_white'
def plate(m, P, t, mat):                                               # flat plate of thickness t from its outline (convex, any plane)
    P = A(P, float); n = norm(np.cross(P[1]-P[0], P[2]-P[0]))*t/2; a, b = P+n, P-n; k = len(P)
    m.tris([[a[0], a[i], a[i+1]] for i in range(1, k-1)]+[[b[0], b[i+1], b[i]] for i in range(1, k-1)], mat); m.quads([[b[i], b[(i+1) % k], a[(i+1) % k], a[i]] for i in range(k)], mat)
def bolts(m, c, r, n, s=.012, a0=0., mat='iron'): [m.lathe([(s, 0), (s, s*.75), (0, s)], mat, (c[0]+r*np.cos(a), c[1]+r*np.sin(a), c[2]), 6) for a in a0+np.arange(n)*2*PI/n]
def stanchion(m, x, y, z, h, rails, mat=W):                            # forged rail stanchion: foot flange, balls where the rails pass
    m.lathe([(.040, 0), (.040, .008), (.024, .014), (.017, .030)], mat, (x, y, z), 16); m.cyl((x, y, z+.01), (x, y, z+h), .0155, mat, 12); [m.lathe([(0, -.032), (.020, -.026), (.030, -.010), (.030, .010), (.020, .026), (0, .032)], mat, (x, y, z+r), 14) for r in rails]
GAP = 6.2                                                              # ladders of the docking bridge, y = +-6.2 on its after side
def docking_bridge():                                                  # raised walk across the poop: plated beams on pillars, planked deck, open rails, weather cloth, two ladders
    m = Mesh(); T = 'teak'; L = 11.0; H = 2.5; B = 1.10
    for x in (-.88, .88):
        for y in lin(-10.5, 10.5, 7):
            sl(m, [(.115, 0), (.115, .018), (.070, .026), (.056, .050), (.055, .080)], W, (x, y, 0), 24, 14); m.cyl((x, y, .05), (x, y, 2.20), .055, W, 24, caps=False); sl(m, [(.055, 2.17), (.066, 2.19), (.066, 2.21), (.105, 2.232), (.105, 2.25)], W, (x, y, 0), 24, 14); bolts(m, (x, y, .018), .092, 4, .012, PI/4)
            for e in (-1, 1):
                if abs(y+e*.4) < L: plate(m, [(x, y+e*.05, 1.86), (x, y+e*.42, 2.25), (x, y+e*.05, 2.25)], .010, W)
        rb(m, (x-.006, -L+.02, 2.262), (x+.006, L-.02, 2.398), W, .001); [rb(m, (x-.060, -L+.02, z), (x+.060, L-.02, z+.013), W, .003) for z in (2.250, 2.397)]
    for y in lin(-L+.05, L-.05, 23): rb(m, (-B+.02, y-.030, 2.342), (B-.02, y+.030, 2.352), W, .002); rb(m, (-B+.02, y-.004, 2.352), (B-.02, y+.004, 2.408), W, .001)
    for s in (-1, 1): rb(m, (s*(B+.006)-.006, -L, 2.36), (s*(B+.006)+.006, L, H+.012), W, .002); rb(m, (-B, s*(L+.006)-.006, 2.36), (B, s*(L+.006)+.006, H+.012), W, .002)
    [m.add(M1(lambda g: g.lathe([(.009, 0), (.007, .005), (0, .0065)], W, n=8)), roty(s*PI/2), (s*(B+.012), y, 2.43)) for s in (-1, 1) for y in np.arange(-10.8, 10.9, .30)]
    rb(m, (-B, -L, 2.41), (B, L, H-.002), 'teak', .004); m.quads([[(-B+.006, -L+.006, H), (B-.006, -L+.006, H), (B-.006, L-.006, H), (-B+.006, L-.006, H)]], 'deck', U=[[(y, x) for x, y in ((-B, -L), (B, -L), (B, L), (-B, L))]])      # planks run along the bridge
    Rz = (.36, .70); g = .33                                           # rails: two rods and a teak capping; openings at the heads of the ladders
    spans = [(1, [(-L, L)]), (-1, [(-L, -GAP-g), (-GAP+g, GAP-g), (GAP+g, L)])]; m.col = [(-B, -L, 2.36, B, L, H)]
    for s, S in spans:
        x = s*(B-.05)
        for a, b in S:
            k = max(2, round((b-a)/1.35)+1); [stanchion(m, x, y, H, 1.0, Rz) for y in lin(a+.05, b-.05, k)]; [m.cyl((x, a+.05, H+r), (x, b-.05, H+r), .010, W, 10) for r in Rz]
            m.tube([(x, y, H+1.02) for y in lin(a, b, max(2, int((b-a)/1.5)))], .033, T, 14); m.col.append((x-.03, a, H, x+.03, b, H+1.05))
    for s in (-1, 1): y = s*(L-.05); [stanchion(m, x, y, H, 1.0, Rz) for x in (-.36, .36)]; [m.cyl((-B+.05, y, H+r), (B-.05, y, H+r), .010, W, 10) for r in Rz]; m.cyl((-B+.02, y, H+1.02), (B-.02, y, H+1.02), .033, T, 14); m.col.append((-B, y-.03, H, B, y+.03, H+1.05))
    Y = lin(-4.6, 4.6, 93); Z_ = lin(.07, .965, 9); X = lambda y, z: B-.018+.022*np.sin(PI*(z-.07)/.895)*(1+.5*np.sin(y*2.1))+.006*np.cos(y*PI/.23)*((z-.5)/.45)**4      # weather cloth laced to the forward rail
    G = [[(X(y, z), y, H+z) for y in Y] for z in Z_]; m.grid(G, 'canvas', flip=False); m.grid(G, 'canvas', flip=True)
    for z, zr in ((.965, 1.02), (.07, .012)): P = []; [P.extend([(B-.016, y, H+z-.02*np.sign(z-.5)), (B-.05-.034, y+.11, H+zr)] if z > .5 else [(B-.016, y, H+z+.02), (B-.030, y+.11, H+zr)]) for y in np.arange(-4.55, 4.5, .23)]; m.tube(P, .0035, 'rope', 5)
    for y in (-GAP, GAP):                                              # ladders with bulb-iron sides, flat treads and rails carried over the top
        for s in (-1, 1): q = y+s*.21; m.tube([(-B-.06, q, .0), (-B-.06, q, 2.3), (-B-.06, q, H+.80), (-B-.02, q, H+.95), (-B+.05, q+s*.02, H+1.0), (-B+.05, q+s*.10, H+1.01)], .017, W, 12); [rb(m, (-B-.06, q-.005, z), (-B, q+.005, z+.05), W, .002) for z in (2.38,)]; rb(m, (-B-.10, q-.04, 0), (-B-.02, q+.04, .012), W, .003)
        for z in np.arange(.27, 2.46, .273): rb(m, (-B-.085, y-.205, z-.012), (-B-.035, y+.205, z+.004), W, .003); [m.cyl((-B-.06+dx, y-.205, z+.004), (-B-.06+dx, y+.205, z+.004), .0035, W, 6) for dx in (-.018, 0, .018)]
        m.col.append((-B-.08, y-.23, 0, -B-.03, y+.23, 2.45))
    m.col += [(x-.06, y-.06, 0, x+.06, y+.06, 2.36) for x in (-.88, .88) for y in lin(-10.5, 10.5, 7)]; return m
def bridge_phone():                                                    # loud-speaking telephone in its weatherproof case on a post
    m = Mesh(); B = 'brass'; sl(m, [(.10, 0), (.10, .012), (.05, .022), (.034, .05), (.030, .30), (.030, 1.02)], W, n=22, k=18); bolts(m, (0, 0, .012), .078, 4, .010); rb(m, (-.10, -.15, 1.00), (.08, .15, 1.44), 'teak', .010); rb(m, (-.125, -.175, 1.44), (.125, .175, 1.462), 'teak', .008)
    rb(m, (.078, -.135, 1.02), (.092, .135, 1.42), 'teak', .006); rb(m, (.090, -.105, 1.05), (.095, .105, 1.39), 'mahogany', .004); O = roty(PI/2); m.add(M1(lambda g: sl(g, [(.052, 0), (.054, .006), (.040, .012), (.034, .040), (.050, .085), (.062, .095), (.060, .098), (.030, .050), (0, .046)], B, n=30, k=30)), O, (.095, 0, 1.15)); m.add(M1(lambda g: sl(g, [(.044, 0), (.044, .012), (.036, .018), (0, .020)], 'porcelain', n=28, k=14)), O, (.095, 0, 1.31)); ringt(m, (.105, 0, 1.31), .044, .004, B, 33, 0)
    [m.cyl((.088, -.137, z-.02), (.088, -.137, z+.02), .006, B, 8) for z in (1.10, 1.34)]; m.lathe([(0, 0), (.009, .004), (.009, .014), (0, .018)], B, (.10, .118, 1.22), 12); m.cyl((.02, .15, 1.24), (.02, .19, 1.24), .006, B, 8); m.cyl((.02, .19, 1.20), (.02, .19, 1.25), .005, B, 8); m.col = [(-.12, -.17, .98, .12, .17, 1.46), (-.05, -.05, 0, .05, .05, 1.0)]; return m
def flagstaff(h=8.):                                                   # raked staff in a hinged step, gilt truck with sheave, halyard belayed on a cleat; the ensign came down at sunset
    m = Mesh(); T = 'teak'; t = lin(0, 1, 13); c = lambda u: (-.6*u, 0, .16+(h-.16)*u); m.tube([c(u) for u in t], [.088-.048*u**1.4 for u in t], T, 20); sl(m, [(.21, 0), (.21, .020), (.150, .032), (.112, .06), (.104, .20), (.112, .215), (.112, .24), (.095, .245)], W, n=32, k=26); bolts(m, (0, 0, .020), .178, 6, .014)
    for u in (.10, .13, .52, .55): p = A(c(u)); r = .088-.048*u**1.4; m.tube([p-[0, 0, .012], p+[0, 0, .012]], r+.004, 'brass', 20)
    g = Mesh(); sl(g, [(.030, 0), (.052, .004), (.056, .016), (.040, .024), (.030, .030), (.056, .050), (.066, .082), (.056, .114), (.026, .134), (0, .138)], 'gilt', n=28, k=36); m.add(g, None, c(1)); a = A(c(.985)); b = A([.10, 0, 1.12]); e = A(c(.10))
    m.cyl(a+[0, -.05, 0], a+[0, .05, 0], .010, 'brass', 10); [m.tube([a+[.035, s*.045, 0], (a+b)/2+[.05, s*.035, 0], b+[0, s*.018, 0]], .0045, 'rope', 6) for s in (-1, 1)]; k = A([.075, 0, 1.10]); m.tube([k+[.02, 0, -.09], k+[.035, 0, -.05], k+[.035, 0, .05], k+[.02, 0, .09]], .011, 'brass', 10); m.cyl(k+[-.02, 0, 0], k+[.035, 0, 0], .012, 'brass', 10)
    P = [k+[.030+.012*np.cos(2*v), .030*np.sin(v), .055*np.cos(v/2)] for v in lin(0, 12*PI, 97)]; m.tube(P, .0045, 'rope', 6); m.tube([(.10+.06*np.cos(v)*(1+.02*v), .10*np.sin(v), .92+.10*np.sin(v*.5+1)*.3-.004*v) for v in lin(0, 10*PI, 81)], .0045, 'rope', 6); m.col = [(-.12, -.11, 0, .11, .11, 1.9)]; return m
def skylight(l=5., w=3.):                                              # teak skylight: panelled coaming with weather bar, two rows of hinged sashes with brass guard rods, ridge capping
    m = Mesh(); T = 'teak'; B = 'brass'; h = .80; H = 1.42; x0, y0 = l/2, w/2; rb(m, (-x0, -y0, 0), (x0, y0, .10), W, .015); rb(m, (-x0+.03, -y0+.03, .08), (x0-.03, y0-.03, h-.02), W, .010); rb(m, (-x0-.03, -y0-.03, h-.04), (x0+.03, y0+.03, h), T, .012)
    for s in (-1, 1):
        for u in np.arange(-x0+.12, x0-.6, .80): plate(m, [(u, s*(y0-.026), .16), (u+.70, s*(y0-.026), .16), (u+.70, s*(y0-.026), h-.10), (u, s*(y0-.026), h-.10)], .014, W)
        for u in np.arange(-y0+.10, y0-.5, .72): plate(m, [(s*(x0-.026), u, .16), (s*(x0-.026), u+.62, .16), (s*(x0-.026), u+.62, h-.10), (s*(x0-.026), u, h-.10)], .014, W)
        n = 6; q = A([0, -s*y0, H-h]); q = q/np.linalg.norm(q); N = A([0, s*(H-h), y0]); N = N/np.linalg.norm(N); L_ = np.hypot(y0, H-h); O = A([0, s*y0, h]); K = lambda x, v, d=0.: tuple(O+[x, 0, 0]+q*v+N*d)
        def bar(xa, xb, va, vb, d0, d1, mat):                          # square bar lying on the slope
            a = [K(xa, va, d1), K(xb, va, d1), K(xb, vb, d1), K(xa, vb, d1)]; b = [K(xa, va, d0), K(xb, va, d0), K(xb, vb, d0), K(xa, vb, d0)]; Q = [a, b[::-1]]+[[b[i], b[(i+1) % 4], a[(i+1) % 4], a[i]] for i in range(4)]; m.quads(Q if np.dot(np.cross(A(a[1])-a[0], A(a[2])-a[0]), N) > 0 else [q_[::-1] for q_ in Q], mat)
        pw = l/n
        for i in range(n):
            xa, xb = -x0+i*pw+.012, -x0+(i+1)*pw-.012; [bar(a, b, .02, L_-.05, 0, .045, T) for a, b in ((xa, xa+.075), (xb-.075, xb))]; [bar(xa+.075, xb-.075, a, b, 0, .044, T) for a, b in ((.02, .12), (L_-.14, L_-.05))]; bar((xa+xb)/2-.012, (xa+xb)/2+.012, .12, L_-.14, .008, .040, T); bar(xa+.07, xb-.07, .11, L_-.13, .018, .024, 'port_out')
            [m.cyl(K(xa+.04, v, .062), K(xb-.04, v, .062), .0055, B, 8) for v in lin(.22, L_-.24, 7)]; [m.lathe([(.010, 0), (.010, .02), (0, .024)], B, K(x, v, .044), 8) for x in (xa+.04, xb-.04) for v in lin(.22, L_-.24, 7)]; [bar(x-.035, x+.035, L_-.10, L_-.02, .044, .050, B) for x in (xa+.13, xb-.13)]
        m.tris([[(s*x0, -y0, h), (s*x0, y0, h), (s*x0, 0, H)][::s]], T); plate(m, [(s*(x0+.008), -y0*.72, h+.05), (s*(x0+.008), y0*.72, h+.05), (s*(x0+.008), 0, H-.12)], .016, W)
    rb(m, (-x0-.05, -.075, H-.005), (x0+.05, .075, H+.055), T, .015); m.cyl((-x0-.02, 0, H+.06), (x0+.02, 0, H+.06), .030, T, 14); m.col = [(-x0, -y0, 0, x0, y0, h), (-x0, -y0*.6, h, x0, y0*.6, h+(H-h)*.45), (-x0, -y0*.25, h, x0, y0*.25, H+.06)]; return m
def deckhouse_vent():                                                  # fan housing: riveted casing with louvres on all sides, hipped cover, drain pipe, access door
    m = Mesh(); a = .70; V = 'hull_white'; rb(m, (-a-.03, -a-.03, 0), (a+.03, a+.03, .09), V, .012); rb(m, (-a, -a, .08), (a, a, 1.68), V, .012)
    for k in range(4):
        g = Mesh(); door = k == 0; z0, z1 = (.95, 1.52) if door else (.52, 1.52); rb(g, (a-.004, -.52, z0-.04), (a+.014, .52, z1+.04), V, .004); g.quads([[(a+.0145, -.48, z0), (a+.0145, .48, z0), (a+.0145, .48, z1), (a+.0145, -.48, z1)]], 'black')
        for z in np.arange(z0+.03, z1-.02, .062): plate(g, [(a+.016, -.48, z+.040), (a+.016, .48, z+.040), (a+.062, .48, z), (a+.062, -.48, z)], .005, V)
        [rb(g, (a+.010, y-.012, z0-.03), (a+.030, y+.012, z1+.03), V, .003) for y in (-.49, 0, .49)]; [g.add(M1(lambda q: q.lathe([(.010, 0), (.008, .006), (0, .008)], V, n=8)), roty(PI/2), (a, y, z)) for y in (-.655, .655) for z in np.arange(.16, 1.64, .11)]; [g.add(M1(lambda q: q.lathe([(.010, 0), (.008, .006), (0, .008)], V, n=8)), roty(PI/2), (a, y, 1.635)) for y in np.arange(-.55, .56, .11)]
        if door: rb(g, (a, -.36, .16), (a+.016, .36, .84), V, .006); [rb(g, (a+.012, -.39, z-.03), (a+.026, -.28, z+.03), V, .004) for z in (.28, .72)]; [(g.cyl((a+.02, .34, z), (a+.05, .34, z), .010, 'brass', 8), rb(g, (a+.045, .30, z-.010), (a+.058, .38, z+.010), 'brass', .003)) for z in (.30, .70)]
        m.add(g, rotz(k*PI/2))
    b = a+.10; rb(m, (-b, -b, 1.68), (b, b, 1.745), V, .015); C = [(-b, -b), (b, -b), (b, b), (-b, b)]; c = .34; D = [(-c, -c), (c, -c), (c, c), (-c, c)]; m.quads([[(*C[i], 1.744), (*C[(i+1) % 4], 1.744), (*D[(i+1) % 4], 1.86), (*D[i], 1.86)] for i in range(4)]+[[(*p, 1.86) for p in D]], V); sl(m, [(.05, 1.855), (.05, 1.88), (.085, 1.90), (.085, 1.915), (0, 1.935)], V, n=20, k=16)
    m.tube([(-a+.10, a+.05, 1.66), (-a+.10, a+.05, .12), (-a+.10, a+.11, .06)], .026, V, 12); m.col = [(-b, -b, 0, b, b, 1.86)]; return m
def mushroom():                                                        # mushroom ventilator: coaming ring, neck, domed head raised on its brass screw, with handles
    m = Mesh(); sl(m, [(.225, 0), (.225, .014), (.205, .020), (.165, .032), (.152, .055), (.150, .30), (.150, .455), (.158, .462), (.158, .476), (.130, .480), (.130, .40)], W, n=40, k=34); bolts(m, (0, 0, .015), .198, 8, .010); [m.add(M1(lambda g: rb(g, (.012, -.006, .452), (.150, .006, .482), W, .002)), rotz(a)) for a in (0, PI*2/3, PI*4/3)]; m.cyl((0, 0, .42), (0, 0, .66), .014, 'brass', 12)
    sl(m, [(0, .520), (.255, .505), (.282, .492), (.298, .488), (.304, .498), (.300, .522), (.272, .562), (.205, .602), (.110, .626), (.040, .632), (.040, .640)], W, n=48, k=44); sl(m, [(.052, .632), (.052, .644), (.030, .650), (.018, .660), (.018, .676), (.030, .690), (.030, .704), (.016, .716), (0, .718)], 'brass', n=22, k=26)
    [m.tube([(.0, s*.235, .588), (.0, s*.245, .632), (.03, s*.245, .640), (.09, s*.235, .632), (.09, s*.222, .590)][::1], .008, 'brass', 9) for s in (-1, 1)]; return m
FONT = dict(T=[[(0, 1), (1, 1)], [(.5, 1), (.5, 0)]], I=[[(.5, 0), (.5, 1)], [(.3, 1), (.7, 1)], [(.3, 0), (.7, 0)]], A=[[(0, 0), (.5, 1), (1, 0)], [(.2, .4), (.8, .4)]], N=[[(0, 0), (0, 1), (1, 0), (1, 1)]], C=[[(.95, .8), (.7, 1), (.3, 1), (.02, .7), (.02, .3), (.3, 0), (.7, 0), (.95, .2)]])
FONT.update({'1': [[(.25, .8), (.5, 1), (.5, 0)], [(.25, 0), (.75, 0)]], '9': [[(.9, .65), (.7, .45), (.3, .45), (.1, .7), (.3, 1), (.7, 1), (.9, .8), (.9, .35), (.7, 0), (.25, 0)]], '2': [[(.1, .8), (.3, 1), (.7, 1), (.9, .75), (.1, 0), (.9, 0)]]})
def bell():                                                            # ship's bell in its belfry: name cut round the waist, clapper with bell rope
    m = Mesh(); B = 'brass'; prof = [(.190, .705), (.212, .712), (.214, .725), (.203, .755), (.178, .800), (.155, .850), (.140, .905), (.131, .965), (.126, 1.010), (.112, 1.045), (.072, 1.066), (.034, 1.074), (.034, 1.090)]; sl(m, prof, B, n=72, k=70); sl(m, [(.034, 1.05), (.105, 1.030), (.118, 1.00), (.130, .905), (.145, .850), (.168, .795), (.190, .745), (.190, .705)], B, n=48, k=36)
    for z, r in ((.748, .2065), (.760, .2010), (1.005, .1268), (1.018, .1246)): ringt(m, (0, 0, z), r, .0032, B, 65, 2)
    R = lambda z: float(np.interp(z, [p[1] for p in prof[2:10]], [p[0] for p in prof[2:10]]))
    for txt, z0, h_, adv in (('TITANIC', .905, .055, .345), ('1912', .842, .040, .255)):
        for i, ch in enumerate(txt):
            for st in FONT[ch]: P = []; [P.append(((1-u)*p[0]+u*q[0], (1-u)*p[1]+u*q[1])) for p, q in zip(st, st[1:]) for u in lin(0, 1, 5)[:-1]]; P.append(st[-1]); a = [-(i-(len(txt)-1)/2)*adv-(u-.5)*adv*.62 for u, v in P]; m.tube([(R(z0+h_*v)*np.cos(b)*.9995, R(z0+h_*v)*np.sin(b)*.9995, z0+h_*v) for b, (u, v) in zip(a, P)], .0032, 'black', 6)
    m.add(M1(lambda g: sl(g, [(.034, 0), (.034, .02), (.022, .028), (.022, .06), (0, .064)], B, n=20, k=16)), None, (0, 0, 1.085)); m.tube([(0, 0, 1.03), (0, 0, .76)], .010, 'iron', 9); sl(m, [(0, .690), (.024, .700), (.030, .722), (.022, .745), (.010, .765)], 'iron', n=20, k=16); m.tube([(0, 0, .70), (.004, 0, .62), (.012, 0, .52), (.010, 0, .40)], .009, 'rope', 8); [m.lathe([(0, -.022), (.016, -.012), (.018, 0), (.016, .012), (0, .022)], 'rope', (.009, 0, z), 12) for z in (.39, .52)]
    for s in (-1, 1): sl(m, [(.085, 0), (.085, .016), (.050, .026), (.034, .050), (.030, .12), (.026, .60), (.030, 1.02), (.040, 1.04), (.040, 1.07), (.028, 1.09), (.026, 1.16), (.034, 1.185), (.030, 1.225), (0, 1.245)], W, (0, s*.33, 0), 24, 50); bolts(m, (0, s*.33, .016), .066, 4, .009, PI/4)
    t = lin(-1, 1, 21); m.tube([(0, .33*u, 1.115+.115*(1-u*u)) for u in t], .020, W, 14); m.cyl((0, 0, 1.145), (0, 0, 1.225), .015, B, 12); m.add(M1(lambda g: sl(g, [(.030, 0), (.030, .010), (.014, .018), (.020, .034), (.012, .050), (0, .054)], B, n=18, k=16)), None, (0, 0, 1.245)); m.col = [(-.21, -.36, .68, .21, .36, 1.3), (-.05, -.37, 0, .05, -.28, 1.2), (-.05, .28, 0, .05, .37, 1.2)]; return m
LIB = dict(docking_bridge=(docking_bridge, 0, 0, (0, 0), 1), bridge_phone=(bridge_phone, 0, 0, (.25, .35), 1), flagstaff=(flagstaff, 0, 0, (0, 0), 1), skylight=(skylight, 0, 0, (0, 0), 1), ventbox=(deckhouse_vent, 0, 0, (0, 0), 1), mushroom=(mushroom, 0, 0, (.62, .62), 1), bell=(bell, 0, 0, (.42, .72), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    import time
    for k, v in LIB.items(): t = time.time(); m = v[0](); T = m.arrays()[0]; assert np.isfinite(T).all(), k; print(f'{k:15s}{len(T):7d} tris lo {T.reshape(-1, 3).min(0).round(3)} hi {T.reshape(-1, 3).max(0).round(3)} foot {v[3]} {time.time()-t:.1f} s')
