"""Navigating bridge with its glazed front and wing cabs, wheelhouse windows, ventilator cowls, bossings of the wing shafts. Origins as in exterior.py."""
import numpy as np
from meshlib import *
from props import rb
from smalls import sl, UP, M1
from fittings import ringt
from stores import board
PI = np.pi; lin = np.linspace; W_, T, B, S, K = 'steel_white', 'teak', 'brass', 'steel', 'iron'
def box(m, a, b, mat, r=.006): a, b = A(a, float), A(b, float); rb(m, tuple(np.minimum(a, b)), tuple(np.maximum(a, b)), mat, r)
def rod(m, a, b, r, mat, n=12): m.tube([a, b], r, mat, n)
def stud(m, p, M_, r=.009, mat=B): m.add(M1(lambda g: sl(g, [(r, 0), (r, r*.3), (r*.6, r*.75), (0, r*.85)], mat, n=10, k=8)), M_, p)
def sash(m, p0, p1, z0, z1, n, t=.035, drop=False):                        # teak window frame between two points on plan, n = outward normal; drop: sash let down into its pocket, only the top rail shows
    p0, p1, n = A(p0, float), A(p1, float), A(n, float); d = norm(p1-p0); L = float(np.linalg.norm(p1-p0)); g = Mesh(); b = .05
    for a, c in (((0, z0), (b, z1)), ((L-b, z0), (L, z1)), ((0, z0), (L, z0+b*.7)), ((0, z1-b), (L, z1))): rb(g, (-t, a[0], a[1]), (t, c[0], c[1]), T, .006)
    zt = z0+b*.7+.05 if drop else z1-b
    if drop:
        rb(g, (-.016, b, zt-.05), (.016, L-b, zt), T, .005); rb(g, (-.032, L/2-.02, zt-.035), (-.014, L/2+.02, zt+.004), 'leather_brown', .002); [stud(g, (-.032, L/2+k, zt-.016), roty(-PI/2), .006) for k in (-.012, .012)]
    else: [rb(g, a, c, T, .005) for a, c in (((-.016, b, z0+b*.7), (.016, b+.035, zt)), ((-.016, L-b-.035, z0+b*.7), (.016, L-b, zt)), ((-.016, b, z0+b*.7), (.016, L-b, z0+b*.7+.05)), ((-.016, b, zt-.04), (.016, L-b, zt)))]; g.box((-.003, b+.03, z0+.08), (.003, L-b-.03, zt-.035), 'port_in')
    [stud(g, (s*t, y, z), UP if s > 0 else roty(-PI/2), .007) for s in (-1, 1) for y in (b/2, L-b/2) for z in (z0+.06, (z0+z1)/2, z1-.08)]
    M_ = np.array([[n[0], d[0], 0], [n[1], d[1], 0], [0, 0, 1.]]); det = np.linalg.det(M_)
    if det < 0: f = np.diag([1., -1, 1]); M_ = M_@f; h = Mesh(); h.add(g, None, (0, -L, 0)); g = h
    m.add(g, M_, (p0[0], p0[1], 0))
def side_light(s):                                                      # copper lantern with Fresnel lens in its screen; s -1 port red, +1 starboard green
    m = Mesh(); c = 'paint_red' if s < 0 else 'enamel_green'; L = 'lamp_red' if s < 0 else 'lamp_green'
    box(m, (-.95, 0, -.02), (.62, s*.50, .012), W_, .008); box(m, (-.95, 0, 0), (.62, s*.022, .78), c, .006); box(m, (-.95, 0, 0), (-.925, s*.50, .78), c, .006); box(m, (-.95, -s*.01, .78), (.20, s*.52, .80), W_, .006); [rod(m, (x, s*.49, 0), (x, s*.49, .78), .011, W_, 8) for x in (-.40, .18)]
    [box(m, (x-.006, 0, -.14), (x+.006, s*.34, -.02), W_, .003) for x in (-.8, -.15, .45)]
    p = (-.62, s*.26, .012); q = [(.145, 0), (.150, .012), (.150, .05), (.132, .06), (.132, .07)]; sl(m, q, 'copper', p, 40, 24); z = lin(.07, .36, 60); m.lathe([(.126+.008*abs(np.sin((v-.07)/.29*PI*9)), v) for v in z], L, p, 44); sl(m, [(.132, .36), (.150, .37), (.152, .40), (.135, .43), (.10, .50), (.085, .52), (.085, .56), (.105, .575), (.100, .60), (.03, .64), (0, .645)], 'copper', p, 40, 50)
    [rod(m, (p[0]+.143*np.cos(a), p[1]+.143*np.sin(a), .06), (p[0]+.143*np.cos(a), p[1]+.143*np.sin(a), .39), .005, 'copper', 7) for a in np.arange(6)*PI/3+.3]; m.tube([(p[0], p[1]+.07*np.cos(a), .60+.10*np.sin(a)) for a in lin(-.2, PI+.2, 17)], .005, 'copper', 7); return m
def morse():                                                            # Morse lamp on the roof of the wing cab: clear lantern on a pedestal, conduit to the key below
    m = Mesh(); sl(m, [(.12, 0), (.12, .015), (.05, .03), (.04, .06), (.04, .38), (.07, .42), (.10, .43)], W_, n=32, k=40); sl(m, [(.10, .43), (.115, .44), (.115, .47), (.10, .48)], B, n=36, k=14); m.lathe([(.098+.006*abs(np.sin((v-.48)/.20*PI*7)), v) for v in lin(.48, .68, 44)], 'glassy', n=36); sl(m, [(.10, .68), (.118, .69), (.116, .72), (.07, .77), (.05, .78), (.05, .81), (.065, .82), (0, .86)], B, n=36, k=30); [rod(m, (.112*np.cos(a), .112*np.sin(a), .46), (.112*np.cos(a), .112*np.sin(a), .70), .0045, B, 7) for a in np.arange(5)*2*PI/5]; return m
def bridge():                                                           # glazed screen and roof amidships, open wings with cabs. Origin on deck at the front edge
    m = Mesh(); W = 7.6; H = 2.45; D = 4.62; zs, zh = 1.10, H-.32; col = []
    Y = lin(-W, W, 10)                                                  # nine windows, the sashes let down on this clear night
    for a, b in zip(Y, Y[1:]): sash(m, (-.03, a+.05), (-.03, b-.05), zs, zh, (1, 0), .035, True)
    for y in Y: box(m, (-.095, y-.055, zs-.02), (.035, y+.055, H-.05), T, .014); box(m, (-.10, y-.065, zs-.02), (.04, y+.065, zs+.10), T, .010); box(m, (-.115, y-.045, zh+.02), (-.095, y+.045, H-.10), T, .012)
    box(m, (-.085, -W-.05, zh), (.030, W+.05, H-.05), T, .008); m.tube([(-.10, y, zh+.03) for y in (-W, W)], .014, T, 10)
    board(m, (-.27, -W-.05, 1.05), (.06, W+.05, 1.09), T, 1); m.tube([(-.27, y, 1.07) for y in (-W-.05, W+.05)], .022, T, 12); box(m, (-.02, -W-.05, .98), (.05, W+.05, 1.05), T, .006)
    for a, b in zip(Y, Y[1:]):                                          # matchboarding under the sill, skirting, brackets to the shelf
        n = 14; [box(m, (-.022, a+.06+(b-a-.12)*k/n+.002, .10), (-.006, a+.06+(b-a-.12)*(k+1)/n-.002, 1.0), 'panel_white', .004) for k in range(n)]
    for y in Y: box(m, (-.045, y-.06, 0), (-.006, y+.06, 1.03), 'panel_white', .006); m.tube([(-.045, y, .78), (-.09, y, .84), (-.13, y, .94), (-.22, y, 1.04)], [.018, .022, .022, .016], T, 10)
    box(m, (-.055, -W, 0), (-.006, W, .11), T, .008); m.tube([(-.34, y, .93) for y in lin(-W+.1, W-.1, 3)], .019, B, 14)
    for y in lin(-W+.1, W-.1, 10): m.tube([(-.34, y, .93), (-.20, y, .93), (-.045, y, .93)], [.013, .010, .013], B, 10); m.add(M1(lambda g: sl(g, [(.035, 0), (.033, .006), (.015, .012)], B, n=20, k=10)), roty(-PI/2), (-.045, y, .93)); sl(m, [(0, -.028), (.026, -.014), (.026, .014), (0, .028)], B, (-.34, y, .93), 16, 14)
    # roof: beams, boarded ceiling, canvas deck, gutter and moulding
    m.box((-D, -W-.25, H+.06), (.38, W+.25, H+.10), 'roof'); m.box((-D+.02, -W-.2, H+.045), (.34, W+.2, H+.058), 'ceil_white')
    for k, y in enumerate(lin(-W-.15, W+.15, 15)): box(m, (-D+.02, y-.028, H-.05), (.30, y+.028, H+.05), W_, .008)
    for x in np.arange(-D+.10, .30, .145): box(m, (x-.0685, -W-.2, H+.036), (x+.0685, W+.2, H+.048), 'ceil_white', .004)
    for x, y0, y1 in ((.36, -W-.26, W+.26),): box(m, (x-.03, y0, H-.08), (x+.03, y1, H+.13), W_, .012); m.tube([(x+.03, y, H+.10) for y in (y0, y1)], .026, W_, 12); m.tube([(x+.03, y, H-.06) for y in (y0, y1)], .016, W_, 10)
    for s in (-1, 1):
        box(m, (-D, s*(W+.20), H-.08), (.36, s*(W+.26), H+.13), W_, .012); m.tube([(-D, s*(W+.26), H+.10), (.39, s*(W+.26), H+.10)], .026, W_, 12); rod(m, (-D+.15, s*(W+.18), H), (-D+.15, s*(W+.18), .02), .030, W_, 14); [ringt(m, (-D+.15, s*(W+.18), z), .034, .007, W_, 20, 2) for z in (.35, 1.3, 2.2)]
        for x in (-1.75, -3.35): sl(m, [(.10, 0), (.10, .012), (.055, .035), (.048, .06), (.045, 1.2), (.044, H-.16), (.055, H-.13), (.10, H-.08), (.10, H-.05)], W_, (x, s*W, 0), 24, 70); [stud(m, (x+.078*np.cos(a), s*W+.078*np.sin(a), .012), None, .010, W_) for a in np.arange(4)*PI/2+PI/4]
        # weather screen from the front to the first pillar: panelled below, one sash above
        box(m, (-.95, s*W-.028, 0), (-.05, s*W+.028, 1.06), T, .006); [box(m, (x0, s*W-.034, z0), (x1, s*W+.034, z1), T, .010) for x0, x1, z0, z1 in ((-.93, -.07, .02, .14), (-.93, -.07, .93, 1.05), (-.95, -.85, 0, 1.05), (-.15, -.05, 0, 1.05), (-.55, -.45, .1, 1.0))]; sash(m, (-.95, s*W), (-.08, s*W), zs-.03, zh, (0, s), .030); box(m, (-1.02, s*W-.05, 0), (-.94, s*W+.05, H-.05), T, .012); box(m, (-.95, s*W-.03, zh), (-.05, s*W+.03, H-.05), T, .006)
        col += [(-1.02, s*W-.05, 0, 0, s*W+.05, H)]+[(x-.06, s*W-.06, 0, x+.06, s*W+.06, H) for x in (-1.75, -3.35)]
        # wing cab, overhanging the side by a foot: floor on brackets, plated breast, sashes ahead and outboard, boarded roof
        y0, y1 = s*12.0, s*14.42; X0, X1 = -2.6, .14; h = H-.06; n_ = lambda y: abs(y)
        box(m, (X0, s*12.9, -.12), (X1, y1, -.05), W_, .010); box(m, (X0+.02, s*12.95, -.052), (X1-.02, y1-s*.03, -.004), T, .003); box(m, (X0, s*13.62, -.10), (X0+.022, y1, 1.05), W_, .008); [box(m, (x-.02, s*13.9, -.45), (x+.02, s*14.10, -.10), W_, .006) or m.tris([[(x, s*14.05, -.72), (x, s*14.38, -.10), (x, s*14.05, -.10)][::e]], W_) for x in (-2.3, -1.2, -.1) for e in (-1, 1)]
        box(m, (X0, y1-s*.022, -.10), (X1, y1, 1.05), W_, .008); box(m, (X1-.022, y0, -.12), (X1, y1, 1.05), W_, .008)
        board(m, (X0-.02, y1-s*.10, 1.05) if s > 0 else (X0-.02, y1-.03, 1.05), (X1+.03, y1+.03, 1.09) if s > 0 else (X1+.03, y1+.10, 1.09), T, 0); board(m, (X1-.10, min(y0, y1), 1.052), (X1+.032, max(y0, y1), 1.092), T, 1)
        for x, y in ((X1-.05, y0+s*.05), (X1-.05, y1-s*.05), (X0+.05, y1-s*.05), (X0+.05, y0+s*.05)): box(m, (x-.045, y-.045, 0), (x+.045, y+.045, h-.02), T, .012)
        F_ = lin(n_(y0)+.10, n_(y1)-.10, 4); [sash(m, (X1-.05, s*a), (X1-.05, s*b), 1.10, h-.26, (1, 0), .030, True) for a, b in zip(F_, F_[1:])]; Q = lin(X0+.10, X1-.10, 4); [sash(m, (a, y1-s*.05), (b, y1-s*.05), 1.10, h-.26, (0, s), .030, True) for a, b in zip(Q, Q[1:])]
        box(m, (X1-.09, y0, h-.26), (X1-.01, y1, h), T, .008); box(m, (X0, y1-s*.09, h-.26), (X1, y1-s*.01, h), T, .008); box(m, (X0, y0+s*.01, h-.16), (X1, y0+s*.09, h), T, .008); box(m, (X0+.01, y0, h-.16), (X0+.09, y1, h), T, .008)
        box(m, (X0-.14, y0-s*.14, h+.045), (X1+.18, y1+s*.14, h+.075), W_, .010); m.box((X0-.13, min(y0, y1)-.13, h+.075), (X1+.17, max(y0, y1)+.13, h+.082), 'roof'); R_ = [(X0-.14, y0-s*.14), (X1+.18, y0-s*.14), (X1+.18, y1+s*.14), (X0-.14, y1+s*.14)]; m.tube([(*q, h+.06) for q in R_], .028, W_, 10, closed=True)
        for x in np.arange(X0+.07, X1, .14): box(m, (x-.066, y0, h+.028), (x+.066, y1, h+.046), 'ceil_white', .004)
        for x in lin(X0+.45, X1-.45, 4): box(m, (x-.022, y0, h-.05), (x+.022, y1, h+.03), W_, .006)
        for x in np.arange(X0+.20, X1-.15, .085): box(m, (x-.014, y0+s*.2, .012), (x+.014, y1-s*.15, .036), T, .003)
        for y in lin(n_(y0)+.3, n_(y1)-.25, 5): box(m, (X0+.18, s*y-.018, .002), (X1-.15, s*y+.018, .014), T, .002)
        m.add(side_light(s), None, (-.62, y1, .42)); m.add(morse(), None, (-1.2, s*13.2, h+.08)); m.tube([(-1.2, s*13.2, h+.04), (-1.2, s*13.2, h-.06), (-1.2, s*14.28, h-.08), (-1.2, s*14.34, 1.5)], .009, B, 8); box(m, (-1.29, s*14.26, 1.28), (-1.11, s*14.33, 1.50), T, .008); m.add(M1(lambda g: sl(g, [(.03, 0), (.03, .008), (.012, .012), (.012, .03), (.02, .04), (0, .05)], B, n=18, k=16)), rotx(s*PI/2), (-1.2, s*14.26, 1.40))
        rod(m, (X0+.3, y1-s*.17, 1.0), (X1-.2, y1-s*.17, 1.0), .016, B, 12); [rod(m, (x, y1-s*.17, 1.0), (x, y1-s*.02, .97), .010, B, 8) for x in lin(X0+.35, X1-.25, 4)]
        col += [(X0, min(y1, y1-s*.12), -.1, X1, max(y1, y1-s*.12), h), (X1-.12, min(y0, y1), 0, X1, max(y0, y1), h), (X0, min(y0, y1), h, X1, max(y0, y1), h+.08), (X0, min(s*12.9, y1), -.12, X1, max(s*12.9, y1), -.004), (X0, min(s*13.62, y1), 0, X0+.05, max(s*13.62, y1), 1.05)]+[(x-.05, y-.05, 0, x+.05, y+.05, h) for x, y in ((X0+.05, y0+s*.05), (X0+.05, y1-s*.05))]
    col += [(-.12, -W-.05, 0, .05, W+.05, 1.09), (-.06, -W, 1.09, .0, W, H), (-D, -W-.25, H+.04, .38, W+.25, H+.10)]; m.col = [tuple(float(v) for v in c) for c in col]; return m
def whwin():                                                            # window in the wheelhouse front: cased frame, sliding sash with bar, sill, origin at the sill, centre of the wall
    m = Mesh(); w = .46; [box(m, (-.075, a, c), (.075, b, d), T, .008) for a, b, c, d in ((-w, -w+.07, -.04, 1.0), (w-.07, w, -.04, 1.0), (-w, w, -.05, .02), (-w, w, .93, 1.0))]
    for s in (-1, 1): [box(m, (s*.070, a, c), (s*.092, b, d), T, .010) for a, b, c, d in ((-w-.05, -w+.03, -.02, 1.03), (w-.03, w+.05, -.02, 1.03), (-w-.05, w+.05, .97, 1.06))]; box(m, (s*.06, -w-.07, -.07), (s*.125, w+.07, -.02), T, .012)
    for a, b, c, d in ((-.39, -.345, .02, .93), (.345, .39, .02, .93), (-.39, .39, .02, .075), (-.39, .39, .88, .93), (-.345, .345, .47, .49)): box(m, (-.018, a, c), (.018, b, d), T, .005)
    m.box((-.003, -.35, .07), (.003, .35, .885), 'crystal'); [m.tube([(-.02, y, .10), (-.045, y, .11), (-.045, y, .17), (-.02, y, .18)], .006, B, 8) for y in (-.18, .18)]; m.add(M1(lambda g: sl(g, [(.020, 0), (.020, .006), (.008, .010), (.008, .022), (.016, .030), (0, .036)], B, n=18, k=14)), roty(-PI/2), (-.018, 0, .905)); return m
def cowl(r=.45, h=2.2):                                                 # ventilator: riveted stem on a coaming, turning ring on rollers with two handles, bell mouth with rolled lip, red inside, wire guard deep in the throat
    m = Mesh(); z = h*.7; C = 'paint_white'; q = r*.62; n = 48; a = lin(0, 2*PI, n+1)
    sl(m, [(q*1.42, 0), (q*1.42, .012), (q*1.16, .016), (q*1.12, .05), (q*1.10, .14), (q*1.04, .15), (q, .155), (q, z-.20)], C, n=n, k=60); [stud(m, (q*1.30*np.cos(t), q*1.30*np.sin(t), .012), None, .013, C) for t in np.arange(12)*PI/6]; rb(m, (-.012, q-.004, .15), (.012, q+.006, z-.2), C, .003)
    for v in np.arange(.20, z-.25, .07): [stud(m, (s*.030, np.sqrt(q*q-.0009), v), rotx(-PI/2), .007, C) for s in (-1, 1)]
    sl(m, [(q, z-.24), (q*1.07, z-.235), (q*1.12, z-.22), (q*1.12, z-.15), (q*1.15, z-.145), (q*1.15, z-.07), (q*1.05, z-.06), (q, z-.05)], C, n=n, k=40); [stud(m, (q*1.15*np.cos(t), q*1.15*np.sin(t), z-.107), rotz(t)@UP, .009, S) for t in np.arange(16)*PI/8]
    t = lin(0, PI/2, 30); R0 = r*1.12; P = [(0, 0, z-.06), (0, 0, z-.02)]+[(R0*(1-np.cos(b)), 0, z+R0*1.02*np.sin(b)) for b in t]+[(R0+r*.10, 0, z+R0*1.02)]; w = np.r_[q, q, r*(.62+.50*(t/(PI/2))**1.9), r*1.24]; m.tube(P, w, C, n, caps=False); p, nn, u, k = Mesh().tube(P, w-.010, 'paint_red', n, caps=False).arrays(); m.tris(p[:, ::-1], 'paint_red', -nn[:, ::-1], u[:, ::-1])
    e = A(P[-1]); m.tube([(e[0], r*1.24*np.cos(b), e[2]+r*1.24*np.sin(b)) for b in a[:-1]], .022, C, 12, closed=True)
    i = 15; c, d = A(P[i]), norm(A(P[i+1])-A(P[i])); uu = np.cross([0, 1., 0], d); W = w[i]-.012                                  # guard
    for v in np.arange(-W+.03, W, .055): l = np.sqrt(W*W-v*v); m.tube([c+uu*v-[0, l, 0], c+uu*v+[0, l, 0]], .0022, S, 5, caps=False); m.tube([c+A([0, v, 0])-uu*l, c+A([0, v, 0])+uu*l], .0022, S, 5, caps=False)
    for s in (-1, 1): m.tube([(0, s*q*1.13, z-.10), (0, s*(q*1.13+.10), z-.10), (0, s*(q*1.13+.17), z-.14), (0, s*(q*1.13+.17), z-.34)], .012, K, 10); m.add(M1(lambda g: sl(g, [(.010, 0), (.018, .01), (.021, .07), (.018, .14), (0, .15)], T, n=16, k=16)), None, (0, s*(q*1.13+.17), z-.36))
    m.col = [(-q, -q, 0, q, q, z), (-q, -r, z, e[0], r, z+R0*2)]; m.col = [tuple(float(v) for v in c) for c in m.col]; return m
def bossing(side=1, at=(-119.5, 5.7, 3.9)):                                                          # plated bossing of a wing shaft: faired into the hull forward, strake laps, stern bush with its ring of bolts
    m = Mesh(); H = 'hull_side'; x = lin(14, .12, 60); w = np.interp(x, [0, 2.5, 8, 14], [.78, 1.0, 1.72, 2.2]); m.tube([(v, 0, 0) for v in x], w, H, 56)
    for v in (11.4, 8.6, 5.8, 3.2): m.tube([(v+.07, 0, 0), (v-.07, 0, 0)], float(np.interp(v, [0, 2.5, 8, 14], [.78, 1.0, 1.72, 2.2]))+.014, H, 56)
    g = Mesh(); sl(g, [(.78, 0), (.80, .03), (.80, .16), (.62, .18), (.60, .24), (.52, .25)], 'bronze', n=56, k=40); m.add(g, roty(-PI/2), (.20, 0, 0)); [m.add(M1(lambda g: g.lathe([(.045, 0), (.045, .03), (0, .045)], 'bronze', n=6)), roty(-PI/2), (.02, .70*np.cos(b), .70*np.sin(b))) for b in np.arange(16)*PI/8]
    from gen_mesh import half                                           # what would lie inside the hull is left out
    for k, P in enumerate(m.P): W = P+A([at[0], side*at[1], at[2]]); inn = np.array([[float(half(x, z))-abs(y) > .08 for x, y, z in t] for t in W]).all(1); m.P[k], m.N[k], m.U[k], m.M[k] = P[~inn], m.N[k][~inn], m.U[k][~inn], m.M[k][~inn]
    return m
LIB = dict(bridge=(bridge, 0, 0, (0, 0), 1), whwin=(whwin, 0, 0, (.3, 1.1), 0), cowl=(cowl, 0, 0, (0, 0), 1), cowl_big=(lambda: cowl(.75, 3.4), 0, 0, (0, 0), 1), bossing=(bossing, 0, 0, (0, 0), 1), bossing_p=(lambda: bossing(-1), 0, 0, (0, 0), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    import time
    for k, v in LIB.items(): t = time.time(); m = v[0](); Q = m.arrays()[0]; assert np.isfinite(Q).all(), k; print(f'{k:15s}{len(Q):7d} tris lo {Q.reshape(-1, 3).min(0).round(3)} hi {Q.reshape(-1, 3).max(0).round(3)} {time.time()-t:.1f} s')
