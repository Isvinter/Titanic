"""Masts with crow's nest and standing rigging, Welin quadrant davits with their arms and tackle, rudder. Origins: mast on the deck it stands on, davit on the boat deck, arm at the centre of its quadrant."""
import numpy as np
from meshlib import *
from props import rb
from smalls import sl, UP, M1
from fittings import ringt
from topside import plate, bolts
from boilers import sheet, reveal
from details import gear
PI = np.pi; lin = np.linspace; P_, S, K = 'paint_white', 'steel', 'iron'; M = 'funnel'
RAKE = .155; NZ = 15.2; NR = .92; FORE = (42., .42); GY = .25; DH = 1.78   # rake of the masts, floor and radius of the crow's nest, foremast height and radius, half width and height of the openings in the mast
F = lambda z: A([-RAKE*z, 0, z]); rad = lambda z, h, r: float(np.interp(z, [0, h*.55, h*.56, h*.8, h], [r, r*.80, r*.62, r*.42, r*.20]))
def nest_x(): h, r = FORE; return -RAKE*NZ+np.sqrt(rad(NZ, h, r)**2-GY**2)+np.sqrt(NR**2-GY**2)        # centre of the nest, from the foot of the mast
def wire(m, a, b, r=.013, screw=.0):                                   # stay with thimble; at its foot a rigging screw on a deck plate
    a, b = A(a, float), A(b, float); d = norm(a-b); m.tube([b+d*screw, a], r, K, 6, caps=False)
    if screw: e = b+d*screw; m.tube([b, b+d*.10], .016, S, 8); m.tube([b+d*.08, e-d*.10], .030, K, 10); m.tube([e-d*.12, e], .014, S, 8); m.tube([e-d*.02, e+d*.22], r*1.9, K, 8); rb(m, (b[0]-.09, b[1]-.05, b[2]-.02), (b[0]+.09, b[1]+.05, b[2]+.012), K, .004); [m.lathe([(.012, 0), (.012, .010), (0, .014)], K, (b[0]+q, b[1], b[2]+.012), 6) for q in (-.065, .065)]; ringt(m, tuple(b+d*.02), .030, .010, K, 15, 0)
def trunk(m, h, r, z1):                                                # lower mast as a steel tube one can climb: door on deck, way out into the nest, rungs on the forward side
    Z = np.unique(np.r_[lin(0, z1, 40), .16, .16+DH, NZ, NZ+DH]); q = [rad(z, h, r) for z in Z]
    for o, flip in ((0, False), (-.014, True)):
        for i in range(len(Z)-1):
            zm = (Z[i]+Z[i+1])/2; low, high = .16 < zm < .16+DH, NZ < zm < NZ+DH; g = np.arcsin(GY/(q[i]+o)); a0, a1 = (-PI+g, PI-g) if low else (g, 2*PI-g) if high else (0, 2*PI); a = lin(a0, a1, 49)
            m.grid([[F(z)+[(k+o)*np.cos(t), (k+o)*np.sin(t), 0] for t in a] for z, k in zip(Z[i:i+2], q[i:i+2])], M, flip=flip, closed=not (low or high))
    for z, e, s in ((.16, 0, -1), (NZ, 0, 1)):                         # frames round the openings
        P = [(z+u*DH, v) for u, v in ((0, -1), (1, -1), (1, 1), (0, 1))]; k = lambda zz: np.sqrt(rad(zz, h, r)**2-GY**2); m.tube([F(zz)+[s*(k(zz)+(rad(zz, h, r)-k(zz))*(1-abs(v))), v*GY, 0] for zz, v in [(z, w) for w in lin(-1, 1, 9)]+[(z+DH, w) for w in lin(1, -1, 9)]], .020, M, 10, closed=True)
    x = lambda z: F(z)+[rad(z, h, r)-.085, 0, 0]
    for z in np.arange(.42, NZ+1.9, .30): w = .16; out = z > NZ-.05; m.tube([x(z)+[0, -w, 0], x(z)+[0, w, 0]], .011, S, 9) if not out else [m.tube([F(z)+[.02, s*(rad(z, h, r)-.02), 0], F(z)+[.02, s*(rad(z, h, r)-.075), 0], F(z)+[.16, s*(rad(z, h, r)-.085), 0], F(z)+[.16, s*(rad(z, h, r)-.045), 0]], .010, S, 8) for s in (-1, 1)]
    for s in (-1, 1): m.tube([x(z)+[0, s*.16, 0] for z in lin(.2, NZ-.05, 24)], .016, S, 10); [m.tube([x(z)+[0, s*.16, 0], F(z)+[np.sqrt((rad(z, h, r)-.01)**2-.18**2), s*.18, 0]], .010, S, 7) for z in np.arange(.5, NZ, 1.5)]
    d = F(.16)+[-np.sqrt(r*r-GY**2)-.02, GY+.02, 0]; g = Mesh(); rb(g, (-.012, 0, 0), (.012, 2*GY+.03, DH), M, .006); [rb(g, (-.022, .03, z-.02), (-.010, 2*GY-.02, z+.02), M, .004) for z in (.25, DH-.25)]; g.tube([(-.012, 2*GY-.06, .9), (-.07, 2*GY-.06, .9), (-.07, 2*GY-.06, 1.05)], .011, 'brass', 9); [g.cyl((0, -.012, z-.06), (0, -.012, z+.06), .018, S, 14) for z in (.25, DH-.25)]; m.add(g, rotz(1.9), tuple(d))      # door, hooked open
    m.lathe([(0, .0), (r-.02, .0), (r-.02, .02), (0, .02)], 'steel_dark', n=30); T = F(NZ+DH+.25); m.disc(tuple(T), rad(T[2], h, r)-.01, M, 30, -1)
def nest(m, h, r):                                                     # steel tub on brackets: grating, teak rail, bell with lanyard, telephone, and the box for the glasses that were never there
    c = A([nest_x(), 0, NZ]); g0 = np.arcsin(GY/NR); t = lin(-PI+g0, PI-g0, 65); ring = lambda q, z: [(c[0]+q*np.cos(a), q*np.sin(a), z) for a in t]; H = 1.12
    m.grid([ring(NR-.02, NZ-.06), ring(NR+.02, NZ+.06), ring(NR+.05, NZ+H)], M); m.grid([ring(NR-.035, NZ), ring(NR+.03, NZ+H)], M, flip=True); m.grid([ring(NR+.05, NZ+H), ring(NR+.03, NZ+H)], M); m.disc((c[0], 0, NZ-.06), NR-.02, M, 64, -1); m.disc((c[0], 0, NZ-.004), NR-.03, 'black', 64)
    for k in range(17):                                                # teak grating
        u = -NR+.07+k*(2*NR-.14)/16; l = np.sqrt(max(0, (NR-.05)**2-u*u)); l > .05 and (rb(m, (c[0]+u-.018, -l, NZ-.002), (c[0]+u+.018, l, NZ+.020), 'teak', .003), rb(m, (c[0]-l, u-.012, NZ+.000), (c[0]+l, u+.012, NZ+.014), 'teak', .003))
    m.tube([(c[0]+(NR+.04)*np.cos(a), (NR+.04)*np.sin(a), NZ+H+.015) for a in t], .034, 'teak', 12); [m.tube([(c[0]+(NR+o)*np.cos(a), (NR+o)*np.sin(a), NZ+z) for a in t], .014, M, 8) for z, o in ((.02, .022), (.55, .035))]
    for a in np.arange(12)*PI/6+PI/12: m.tube([(c[0]+(NR+.022)*np.cos(a), (NR+.022)*np.sin(a), NZ), (c[0]+(NR+.05)*np.cos(a), (NR+.05)*np.sin(a), NZ+H)], .012, M, 7); [m.add(M1(lambda g: g.lathe([(.010, 0), (.008, .006), (0, .008)], M, n=7)), rotz(b)@UP, (c[0]+(NR+.021+.03*z/H)*np.cos(b), (NR+.021+.03*z/H)*np.sin(b), NZ+z)) for z in (.10, .32, .72, .95) for b in (a+.06, a-.06)]
    for s in (-1, 1): m.tube([(c[0]+NR*.72, s*NR*.6, NZ-.05), F(NZ-1.5)+[rad(NZ, h, r)*.8, s*.18, 0]], .040, M, 12); m.tube([(c[0]-.1, s*NR*.95, NZ-.05), F(NZ-1.2)+[.1, s*.30, 0]], .034, M, 12)
    b = F(NZ+2.15)+[rad(NZ, h, r), 0, 0]; m.tube([b+[-.1, 0, .14], b+[.20, 0, .20], b+[.30, 0, .14]], .022, K, 10); g = Mesh(); sl(g, [(.200, 0), (.206, .010), (.190, .05), (.160, .10), (.140, .17), (.130, .23), (.100, .265), (.03, .28), (.02, .33)], 'brass', n=56, k=50); sl(g, [(.02, .26), (.12, .22), (.135, .15), (.155, .09), (.19, .02), (.200, 0)], 'brass', n=40, k=24); m.add(g, None, tuple(b+[.30, 0, -.19]))
    m.tube([b+[.30, 0, 0], b+[.30, 0, -.20]], .010, K, 8); sl(m, [(0, -.03), (.026, -.015), (.026, .010), (0, .03)], K, tuple(b+[.30, 0, -.20]), 14, 12); m.tube([b+[.30, 0, -.22], b+[.31, .01, -.45], b+[.29, 0, -.75]], .009, 'rope', 8); [m.lathe([(0, -.022), (.018, -.010), (.018, .010), (0, .022)], 'rope', tuple(b+[.293, 0, z]), 12) for z in (-.55, -.76)]
    x = c[0]-NR+.03; p = NZ+1.18; rb(m, (x, .30, p), (x+.16, .58, p+.36), 'teak', .010); rb(m, (x-.01, .285, p+.36), (x+.18, .595, p+.38), 'teak', .006); rb(m, (x+.158, .32, p+.03), (x+.170, .56, p+.33), 'mahogany', .005); m.add(M1(lambda g: sl(g, [(.040, 0), (.042, .005), (.028, .012), (.026, .035), (.044, .075), (.050, .082), (.024, .045), (0, .040)], 'brass', n=26, k=26)), UP, (x+.170, .44, p+.13)); m.add(M1(lambda g: sl(g, [(.034, 0), (.034, .010), (0, .016)], 'porcelain', n=22, k=10)), UP, (x+.170, .44, p+.255)); m.tube([(x+.05, .44, p), (x+.02, .40, p-.6), (x-.05, .30, NZ-.2)], .010, 'black', 7)
    x0 = c[0]-.30; y0 = -NR+.12; rb(m, (x0, y0-.02, NZ+.72), (x0+.26, y0+.13, NZ+.73), 'teak', .003); [rb(m, a, b_, 'teak', .003) for a, b_ in (((x0, y0-.02, NZ+.73), (x0+.26, y0-.008, NZ+.90)), ((x0, y0+.118, NZ+.73), (x0+.26, y0+.13, NZ+.90)), ((x0, y0-.02, NZ+.73), (x0+.012, y0+.13, NZ+.90)), ((x0+.248, y0-.02, NZ+.73), (x0+.26, y0+.13, NZ+.90)))]; g = Mesh(); rb(g, (0, 0, 0), (.27, .16, .012), 'teak', .003); m.add(g, rotx(1.9), (x0-.005, y0-.02, NZ+.905))
def mast(h=42., r=.42, nested=True, fore=True):
    m = Mesh(); zt = h*.55; zs = NZ+DH+.3 if nested else 0; nested and trunk(m, h, r, zs); m.tube([F(z) for z in lin(zs, zt, 30)], [rad(z, h, r) for z in lin(zs, zt, 30)], M, 40); m.tube([F(z) for z in lin(zt-1.6, h, 24)], [rad(max(z, zt*1.02), h, r) for z in lin(zt-1.6, h, 24)], M, 24); sl(m, [(0, 0), (.05, .02), (.10, .06), (.10, .09), (0, .13)], 'gilt', tuple(F(h)), 20, 18)
    for z, e in ((.02, .06), (zt, .03), (zt-1.55, .035), (h*.8, .02)): q = rad(z, h, r); m.tube([F(z), F(z+.12)], q+e, M, 40)
    for z in [z for z in np.arange(2.4, zt-1.6, 2.4) if not (nested and NZ-.2 < z < NZ+DH+.2)]: q = rad(z, h, r); m.tube([F(z-.10), F(z+.10)], q+.008, M, 40); [m.add(M1(lambda g: g.lathe([(.012, 0), (.009, .007), (0, .010)], M, n=6)), rotz(a)@UP, tuple(F(z+o)+[(q+.007)*np.cos(a), (q+.007)*np.sin(a), 0])) for o in (-.065, .065) for a in np.arange(18)*PI/9]
    bolts(m, (0, 0, .10), r+.03, 12, .020)
    top = F(zt-.05); feet = {}
    for s in (-1, 1):
        for i, dx in enumerate((-5.5, -3.5, -1.5, .5)): feet[s, i] = A([dx, s*10.5, .4]); wire(m, top+[0, s*.30, -.12*i], feet[s, i], .013, .55)
        L = [(feet[s, i]+norm(top-feet[s, i])*.6, top+[0, s*.30, -.12*i]) for i in (0, 3)]
        for z in np.arange(1.6, zt-1.2, .42): p, q = [a+(b-a)*(z-a[2])/(b[2]-a[2]) for a, b in L]; u = lin(0, 1, 5); m.tube([p+(q-p)*v-[0, 0, .05*4*v*(1-v)*np.linalg.norm(q-p)/6] for v in u], .0065, 'rope', 5, caps=False)      # ratlines
        wire(m, F(h*.8), (-11., s*9.4, .4), .010, .5)
    if fore: wire(m, F(zt), (34.2, 0, 1.55), .016, .6); wire(m, F(h*.8), (31.5, 0, 1.25), .011, .5)
    z = zt+1.0; b = F(z)+[rad(z, h, r)+.02, 0, 0]; rb(m, (b[0]-.05, -.16, z-.02), (b[0]+.36, .16, z), K, .004); m.tube([(b[0], 0, z-.35), (b[0]+.30, 0, z-.02)], .014, K, 8); g = Mesh(); sl(g, [(.13, 0), (.13, .03), (.11, .04), (.11, .28), (.13, .30), (.12, .34), (.06, .40), (.06, .45), (.08, .46), (0, .49)], 'copper', n=26, k=40); sl(g, [(0, .06), (.114, .07), (.1145, .25), (0, .26)], 'lamp', n=26, k=10); m.add(g, None, (b[0]+.19, 0, z))      # masthead light
    z1 = NZ+DH+.3 if nested else 0; box = lambda z, d: (float(F(z+d/2)[0]-rad(z, h, r)*.85), -rad(z, h, r)*.85, z, float(F(z+d/2)[0]+rad(z, h, r)*.85), rad(z, h, r)*.85, z+d); m.col = [box(z, 1.5) for z in np.arange(z1, h*.8, 1.5)]
    if nested:
        nest(m, h, r); x = nest_x(); dz = .75
        for z in np.arange(0, z1, dz):                                 # hollow: four walls to each step, the openings left free (that to the nest is closed for those who already stand in it)
            c = float(F(z+dz/2)[0]); w = .40
            m.col += [(c-w, s*w-.03, z, c+w, s*w+.03, z+dz) for s in (-1, 1)]+[(c+w-.03, -w, z, c+w+.03, w, z+dz)]+([(c-w-.03, -w, z, c-w+.03, w, z+dz)] if z > 1.9 else [])
        m.col.append((x-NR+.10, -NR, NZ-.10, x+NR, NR, NZ+.02)); m.col += [(x+(NR+.03)*np.cos(a)-.11, (NR+.03)*np.sin(a)-.11, NZ, x+(NR+.03)*np.cos(a)+.11, (NR+.03)*np.sin(a)+.11, NZ+1.15) for a in np.arange(32)*PI/16]
    return m
# ---- davits
def davit():                                                           # frame of the Welin quadrant davit: bed with the rack, two pierced side frames, screw spindle with its crank, cleats for the falls. The arm moves
    m = Mesh(); rb(m, (-.42, -.88, 0), (.42, .96, .022), P_, .006); [m.lathe([(.022, 0), (.022, .018), (0, .026)], K, (x, y, .022), 6) for x in (-.37, .37) for y in lin(-.80, .88, 6)]
    for s in (-1, 1):
        O = [(-.80, .02), (.90, .02), (.90, .10), (.52, .56), (.46, .66), (-.58, .66), (-.66, .56), (-.80, .10)]; H = [[(-.62, .10), (-.30, .10), (-.42, .42), (-.56, .30)], [(-.18, .10), (.26, .10), (.18, .44), (-.24, .44)], [(.40, .10), (.70, .10), (.52, .36), (.32, .42)]]; x = s*.255
        for d, back in ((.014, False), (-.014, True)): sheet(m, O, H, x+d, P_, .14, back)
        m.quads([[(x-.014, *a), (x-.014, *b), (x+.014, *b), (x+.014, *a)] for a, b in zip(O, O[1:]+O[:1])], P_); [reveal(m, h_, x+.014, x-.014, P_) for h_ in H]
        rb(m, (x-.055, -.82, .020), (x+.055, .92, .036), P_, .005); rb(m, (x-.050, -.58, .655), (x+.050, .46, .680), P_, .005); [rb(m, (x-.045, y-.010, .03), (x+.045, y+.010, z), P_, .004) for y, z in ((-.62, .60), (.49, .60))]
        for y in (-.60, .47): rb(m, (x-.05, y-.055, .49), (x+.05, y+.055, .61), P_, .012)
    rb(m, (-.080, -.62, .020), (.080, .62, .030), S, .003); [rb(m, (-.065, y-.016, .028), (.065, y+.016, .052), S, .006) for y in np.arange(-.60, .61, .0697)]
    for y in (-.60, .47): rb(m, (-.25, y-.035, .50), (.25, y+.035, .60), P_, .012)
    m.cyl((0, -.74, .55), (0, .56, .55), .028, S, 18); t = lin(0, 1, 900); m.tube([(.031*np.cos(2*PI*u*52), -.56+u*1.0, .55+.031*np.sin(2*PI*u*52)) for u in t], .0065, S, 5); m.add(M1(lambda g: sl(g, [(.028, 0), (.06, 0), (.06, .05), (.04, .06), (.028, .06)], 'brass', n=24, k=14)), rotx(PI/2), (0, -.635, .55))
    for a in (.5, .5+PI): e = A([.30*np.cos(a), -.76, .55+.30*np.sin(a)]); m.tube([(0, -.74, .55), (0, -.76, .55), e], .018, S, 12); m.add(M1(lambda g: sl(g, [(0, 0), (.018, .002), (.022, .03), (.018, .08), (.022, .13), (.016, .15), (0, .152)], 'oak', n=16, k=20)), rotx(PI/2), tuple(e))      # double crank
    m.add(M1(lambda g: sl(g, [(.02, -.03), (.05, -.03), (.05, .03), (.02, .03)], S, n=20, k=6)), rotx(PI/2), (0, -.75, .55))
    for s in (-1, 1): x = s*.36; rb(m, (x-.05, -.70, .022), (x+.05, -.44, .040), P_, .005); m.cyl((x, -.57, .03), (x, -.57, .20), .030, P_, 16); m.tube([(x, -.72, .235), (x, -.64, .20), (x, -.50, .20), (x, -.42, .235)], [.012, .024, .024, .012], P_, 12); q = lin(0, 7*2*PI, 150); m.tube([(x+.045*np.cos(a)*(1+.2*np.sin(a*.5)), -.57+.085*np.sin(a), .09+.013*a/(2*PI)) for a in q], .011, 'rope', 7)      # staghorn cleats with the falls belayed
    m.col = [(-.42, -.88, 0, .42, .96, .10), (-.31, -.82, 0, .31, .92, .68)]; return m
def arm():                                                             # arm of the davit: curved I-section with toothed quadrant, trunnion nut, sheaves and the leading part of the fall
    from scipy.interpolate import CubicSpline
    m = Mesh(); C = P_; Q = [(0, -.02, .05, .17, .055), (0, -.30, .9, .15, .052), (0, -.42, 1.9, .13, .048), (0, -.25, 2.9, .11, .044), (0, .12, 3.6, .09, .040), (0, .42, 3.86, .075, .036), (0, .66, 3.90, .06, .034)]; f = CubicSpline(range(7), Q); u = lin(0, 6, 61); V = f(u); P = V[:, :3]; d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.cross([1., 0, 0], d); w, b = V[:, 3], V[:, 4]; tw, tf = .011, .014
    sec = [(-1, -1, 0), (1, -1, 0), (1, -1, 1), ('w', -1, 1), ('w', 1, 1), (1, 1, 1), (1, 1, 0), (-1, 1, 0), (-1, 1, 1), ('-w', 1, 1), ('-w', -1, 1), (-1, -1, 1), (-1, -1, 0)]
    G = [[p+N*(k*(ww-e*tf))+A([bb*q if not isinstance(q, str) else (tw if q == 'w' else -tw), 0, 0]) for q, k, e in sec] for p, N, ww, bb in zip(P, n, w, b)]; m.quads([[G[i][j], G[i][j+1], G[i+1][j+1], G[i+1][j]] for i in range(60) for j in range(12)], C); m.quads([[G[i][j], G[i+1][j], G[i+1][j+1], G[i][j+1]] for i in range(60) for j in range(12)], C)
    for i in range(6, 58, 5): [m.quads([[P[i]+n[i]*(k*(w[i]-tf))+A([x_, 0, 0]) for k, x_ in ((-1, s*tw), (1, s*tw), (1, s*b[i]*.93), (-1, s*b[i]*.93))][::e] for e in (1, -1)], C) for s in (-1, 1)]      # web stiffeners
    g = Mesh(); gear(g, (0, 0, -.055), .546, .11, 23, C, a0=PI*.82, a1=PI*1.72, r0=.43); [g.tube([(.05*np.cos(a), .05*np.sin(a), 0), (.45*np.cos(a), .45*np.sin(a), 0)], [.045, .034], C, 12) for a in (PI*.86, PI*1.06, PI*1.27, PI*1.48, PI*1.68)]; m.add(g, rotz(PI/2)@rotx(PI/2)); m.cyl((-.115, 0, 0), (.115, 0, 0), .085, C, 30); m.cyl((-.21, 0, 0), (.21, 0, 0), .040, S, 20); m.cyl((0, -.09, 0), (0, .09, 0), .055, 'brass', 22)
    for (y, z), r in (((.60, 3.85), .085), ((.40, 3.78), .065), ((-.36, 1.55), .070)): [m.cyl((x-.012, y, z), (x+.012, y, z), r, S, 28) for x in (-.028, .028)]; m.cyl((-.075, y, z), (.075, y, z), .018, S, 14); [plate(m, [(x, y-r*.55, z-r*1.1), (x, y+r*.55, z-r*1.1), (x, y+r*.8, z+r*.6), (x, y-r*.8, z+r*.6)], .008, C) for x in (-.060, .060)]
    m.tube([(.028, .52, 3.90), (.028, .40, 3.85), (.05, .10, 3.52), (.06, -.18, 2.9), (.06, -.33, 1.9), (.05, -.43, 1.55), (.06, -.30, .9), (.10, -.20, .35)], .011, 'rope', 8); return m
def block():                                                           # double block of the falls: ash shell, sheaves, iron strop, swivel hook
    m = Mesh(); W = 'oak'; a = lin(0, 2*PI, 33); el = lambda q, x: [(x, .068*q*np.cos(t), -.14+.115*q*np.sin(t)) for t in a]
    for x0, x1 in ((-.066, -.046), (-.010, .010), (.046, .066)): m.grid([el(.90, x0), el(1, x0+.005), el(1, x1-.005), el(.90, x1)], W, closed=True); [m.tris([[(x, 0, -.14), p, q][::e] for p, q in zip(el(.90, x), el(.90, x)[1:])], W) for x, e in ((x1, 1), (x0, -1))]
    [m.cyl((x-.013, 0, -.13), (x+.013, 0, -.13), .052, 'brass', 28) for x in (-.028, .028)]; m.cyl((-.078, 0, -.13), (.078, 0, -.13), .012, K, 12); [m.tube([(s*.072, 0, -.02), (s*.073, 0, -.13), (s*.066, 0, -.26), (0, 0, -.285)], .009, K, 9) for s in (-1, 1)]; m.tube([(-.072, 0, -.02), (0, 0, .015), (.072, 0, -.02)], .009, K, 9)
    m.lathe([(0, -.315), (.018, -.310), (.022, -.295), (.018, -.280), (0, -.278)], K, n=14); t = lin(-.5*PI, 1.15*PI, 19); m.tube([(0, 0, -.31)]+[(0, .045*np.cos(b), -.375-.045*np.sin(b)) for b in t[::-1]][3:], [.012]+[.013-.006*i/15 for i in range(16)], K, 10); return m
def fall(): m = Mesh(); q = lin(-1, 0, 41); [m.tube([(x+.0035*np.cos(40*z+p), y+.0035*np.sin(40*z+p), z) for z in q], .0068, 'rope', 6, caps=False) for x, y in ((-.028, .045), (.028, .045), (-.028, -.045), (.028, -.045)) for p in (0, PI*2/3, PI*4/3)]; return m      # one metre of the four-part tackle, stretched by the game
def rudder():                                                          # built of cast sections, stock and pintles forward, plate edges and coupling bolts
    m = Mesh(); H = 'hull_side'; O = [(0, 0), (-1.2, 0), (-3.0, .7), (-4.2, 2.6), (-4.4, 5.5), (-3.6, 8.5), (-2.5, 10.6), (-1.6, 11.6), (0, 11.5)]; from scipy.interpolate import CubicSpline; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A(O[1:-1], float), axis=0), axis=1))]); t = lin(0, L[-1], 60); c = CubicSpline(L, A(O[1:-1], float))(t); E = A([(0, 0), *c, (0, 11.5)]); w = lambda x: .24*(1+x/5.6)
    for s in (-1, 1): R = [[(p[0]*q, s*w(p[0]*q)*(1-.35*(q > .97)), p[1]) for p in E] for q in (0, .2, .4, .6, .8, .96, 1)]; m.grid(R, H, flip=s < 0)
    m.quads([[(a[0], -w(a[0])*.65, a[1]), (a[0], w(a[0])*.65, a[1]), (b[0], w(b[0])*.65, b[1]), (b[0], -w(b[0])*.65, b[1])][::e] for a, b in zip(E, E[1:]) for e in (1, -1)], H); m.cyl((.05, 0, -.1), (.05, 0, 13.2), .30, H, 32)
    for z in (1.1, 3.1, 5.1, 7.1, 9.1, 10.8):
        xe = float(np.interp(z, c[:, 1], c[:, 0])); [rb(m, (xe*.80, min(s*.03, s*(w(xe*.4)+.03)), z-.11), (.10, max(s*.03, s*(w(xe*.4)+.03)), z+.11), H, .03) for s in (-1, 1)]; m.cyl((.10, 0, z-.32), (.10, 0, z+.32), .40, H, 28); [m.add(M1(lambda g: g.lathe([(.035, 0), (.030, .018), (0, .026)], H, n=8)), rotx(-s*PI/2), (x, s*(w(xe*.4)+.03), z+q)) for s in (-1, 1) for q in (-.06, .06) for x in np.arange(xe*.76, -.1, .30)]
    return m
LIB = dict(foremast=(lambda: mast(*FORE), 0, 0, (0, 0), 1), mainmast=(lambda: mast(39, .38, False, False), 0, 0, (0, 0), 1), davit=(davit, 0, 0, (0, 0), 1), davit_arm=(arm, 0, 0, (.4, 1.2), 0), fall_block=(block, 0, 0, (.2, .2), 0), fall=(fall, 0, 0, (.1, .1), 0), rudder=(rudder, 0, 0, (0, 0), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    import time
    for k, v in LIB.items(): t = time.time(); m = v[0](); T = m.arrays()[0]; assert np.isfinite(T).all(), k; print(f'{k:15s}{len(T):7d} tris lo {T.reshape(-1, 3).min(0).round(3)} hi {T.reshape(-1, 3).max(0).round(3)} foot {v[3]} {time.time()-t:.1f} s')
