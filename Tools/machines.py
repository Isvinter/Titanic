"""Main machinery: four-cylinder triple-expansion engine with separate moving parts, low-pressure turbine. Local axes as in props.py: x along the shaft (+ forward), z up, metres.
The moving parts are placed by ATitanicShip::TickEngines; X, PHASE, ZS, CR, ROD, ECC, VROD, XV must match the constants there."""
import numpy as np
from meshlib import *
from props import rb, cushion, PI
from details import Mesh, M_, slab, gear
from details2 import dial
X = (-7.0, -2.4, 2.2, 7.0); RC = (1.23, .69, 1.07, 1.23); PHASE = (0, PI/2, PI, 3*PI/2); ZS = 1.6; CR = .95; ROD = 3.35; ECC = .12; VROD = 3.0; XV = (-4.98, -4.42, -.10, 4.60); RV = (.40, .24, .27, .40)
def bolt(m, p, r=.04, h=.07, mat='steel'): m.lathe([(0, 0), (r, 0), (r, h*.6), (r*.6, h*.62), (r*.55, h), (0, h)], mat, p, 6)
def beam(m, a, b, w, mat):                                             # rectangular bar from a to b, w = (width along x, thickness)
    a, b = A(a, float), A(b, float); d = norm(b-a); u = A([1., 0, 0]); v = norm(np.cross(d, u)); c = lambda p: [p+s*u*w[0]/2+t*v*w[1]/2 for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; slab(m, c(b), c(a), mat)
def column(m, x, s):                                                   # cast box column: splayed foot, waist, broad head
    P = [(1.70, 1.35, .40, .30), (1.70, 1.47, .40, .30), (1.69, 1.52, .30, .25), (1.62, 2.6, .27, .23), (1.32, 4.2, .24, .21), (1.02, 5.7, .27, .24), (.96, 5.95, .38, .32), (.95, 6.08, .38, .32)]; k = .72; oc = [(-1, -k), (-k, -1), (k, -1), (1, -k), (1, k), (k, 1), (-k, 1), (-1, k), (-1, -k)]
    G = [[(x+a*w, s*y+s*b*t, z) for a, b in oc] for y, z, w, t in P]; g = Mesh(); [g.quads([[G[i][j], G[i][j+1], G[i+1][j+1], G[i+1][j]][::s] for j in range(8)], 'steel_white') for i in range(len(P)-1)]; m.add(g)
    rb(m, (x-.02, min(s*1.75, s*1.40), 2.3), (x+.02, max(s*1.75, s*1.40), 4.4), 'steel_white', .005) if 0 else None; [bolt(m, (x+a, s*(1.70+b), 1.47)) for a in (-.33, .33) for b in (-.22, .22)]
def grating(m, x0, x1, y0, y1, z):
    rb(m, (x0, y0, z-.06), (x1, y0+.05, z+.02), 'steel_grey', .006); rb(m, (x0, y1-.05, z-.06), (x1, y1, z+.02), 'steel_grey', .006); m.box((x0, y0+.05, z-.03), (x1, y1-.05, z), 'floor_steel')
def handrail(m, P, h=1.05, st=1.45):
    P = A(P, float); [m.tube(P+[0, 0, q], .017, 'steel', 7) for q in (.55, h)]
    for a, b in zip(P[:-1], P[1:]):
        n = max(1, int(np.linalg.norm(b-a)/st)); [(m.cyl(a+(b-a)*i/n, a+(b-a)*i/n+[0, 0, h], .015, 'steel', 6, caps=False), m.lathe([(0, -.03), (.028, 0), (0, .03)], 'steel', a+(b-a)*i/n+[0, 0, h], 8)) for i in range(n+1)]
def pipe(m, P, r, mat='copper', n=16, fl=True):                        # pipe with flanges at the ends
    P = A(P, float); m.tube(P, r, mat, n)
    if fl:
        for a, b in ((P[0], P[1]), (P[-1], P[-2])): d = norm(b-a); m.cyl(a, a+d*.05, r*1.45, 'steel', n); m.cyl(a+d*.055, a+d*.10, r*1.45, 'steel', n)
def bend(P, r=.5, k=6):                                                # polyline with rounded corners
    P = [A(p, float) for p in P]; out = [P[0]]
    for a, b, c in zip(P[:-2], P[1:-1], P[2:]):
        u, v = norm(a-b), norm(c-b); q = min(r, .48*np.linalg.norm(a-b), .48*np.linalg.norm(c-b)); p0, p2 = b+u*q, b+v*q; out += [(1-t)**2*p0+2*t*(1-t)*b+t*t*p2 for t in np.linspace(0, 1, k)]
    return out+[P[-1]]
def engine():
    m = Mesh(); C = 'steel_white'
    for s in (-1, 1): rb(m, (-9.4, min(s*1.45, s*2.0), 0), (9.4, max(s*1.45, s*2.0), 1.35), C, .05); [bolt(m, (x, s*1.93, 1.35), .03) for x in np.arange(-9.1, 9.2, .65)]; [rb(m, (x-.05, min(s*1.97, s*2.06), .05), (x+.05, max(s*1.97, s*2.06), 1.25), C, .01) for x in np.arange(-9.2, 9.3, 1.15)]
    m.box((-9.3, -1.5, .02), (9.3, 1.5, .08), 'steel_dark')
    for x in X:                                                        # bearings on cross girders, columns, guides
        for e in (-1, 1):
            b = x+e*1.45; rb(m, (b-.34, -1.5, .05), (b+.34, 1.5, 1.38), C, .04); m.cyl((b-.31, 0, ZS), (b+.31, 0, ZS), .60, C, 32); m.cyl((b-.33, 0, ZS), (b+.33, 0, ZS), .42, 'brass', 28); rb(m, (b-.27, -.72, 1.35), (b+.27, .72, 1.78), C, .04); rb(m, (b-.22, -.16, 2.16), (b+.22, .16, 2.30), 'brass', .03); [bolt(m, (b+a, y, 1.78), .055, .30) for a in (-.16, .16) for y in (-.64, .64)]; [column(m, b, s) for s in (-1, 1)]; rb(m, (b-.40, -1.33, 5.98), (b+.40, 1.33, 6.16), C, .03)
        for s in (-1, 1):
            rb(m, (x-.42, min(s*.64, s*.74), 3.62), (x+.42, max(s*.64, s*.74), 6.05), 'steel', .01); rb(m, (x-.50, min(s*.74, s*.90), 3.55), (x+.50, max(s*.74, s*.90), 6.05), C, .03)
            for z in (3.75, 4.75, 5.7): y = .86+(5.95-z)*.20; rb(m, (x-1.45, min(s*.80, s*.98), z-.10), (x+1.45, max(s*.80, s*.98), z+.10), C, .02)
            rb(m, (x-.13, min(s*.92, s*1.10), 5.05), (x+.13, max(s*.92, s*1.10), 5.25), 'brass', .015); [m.tube(bend([(x+a, s*1.0, 5.05), (x+a, s*1.02, 4.3), (x+a*3, s*.70, 3.7)], .2, 4), .011, 'copper', 6) for a in (-.09, 0, .09)]
    # shaft between the throws, thrust end
    for a, b in ((-9.9, -7.56), (-6.44, -2.96), (-1.84, 1.64), (2.76, 6.44), (7.56, 9.7)): m.cyl((a, 0, ZS), (b, 0, ZS), .34, 'steel', 32)
    m.cyl((-9.95, 0, ZS), (-9.75, 0, ZS), .62, 'steel', 32); [m.cyl((-9.72, .48*np.cos(t), ZS+.48*np.sin(t)), (-9.66, .48*np.cos(t), ZS+.48*np.sin(t)), .05, 'steel', 6) for t in np.linspace(0, 2*PI, 10, endpoint=False)]
    gear(m, (-9.45, 0, ZS), 1.05, .16, 64, 'steel_grey', 'x', r0=.92)      # turning wheel
    for x, r in zip(X, RC):                                            # cylinders: lagged in painted sheet with brass bands, studded covers
        R = r+.15; m.lathe([(.17, 5.96), (.22, 6.0), (.22, 6.12), (r*.6, 6.16), (R+.10, 6.2), (R+.10, 6.32), (R, 6.36)], C, (x, 0, 0), 48); m.lathe([(R, 6.36), (R, 8.62)], 'enamel_green', (x, 0, 0), 48); m.lathe([(R, 8.62), (R+.12, 8.66), (R+.12, 8.78)], C, (x, 0, 0), 48); [m.lathe([(R+.002, z-.03), (R+.014, z-.025), (R+.014, z+.025), (R+.002, z+.03)], 'brass', (x, 0, 0), 48) for z in (6.55, 7.1, 7.9, 8.45)]
        m.lathe([(R+.12, 8.785), (R+.12, 8.89), (R*.93, 8.92), (R*.55, 9.06), (.26, 9.10), (.24, 9.30), (.15, 9.34), (.14, 9.62), (0, 9.66)], 'steel', (x, 0, 0), 48); [bolt(m, (x+(R+.05)*np.cos(t), (R+.05)*np.sin(t), 8.89), .038, .09) for t in np.linspace(0, 2*PI, int(22*R)+8, endpoint=False)]
        for t in np.linspace(0, 2*PI, 8, endpoint=False)+.39: d = A([np.cos(t), np.sin(t), 0]); beam(m, A([x, 0, 8.94])+d*R*.90, A([x, 0, 9.08])+d*.28, (.05, .10), 'steel') if 0 else None
        for s in (-1, 1): m.lathe([(0, 0), (.07, 0), (.07, .10), (.05, .12), (.05, .30), (.065, .32), (.03, .40), (0, .40)], 'brass', (x+s*R*.55, .3, 9.02), 14); pipe(m, bend([(x+.25, s*(R-.03), 6.5), (x+.25, s*(R+.28), 6.5), (x+.25, s*(R+.28), 4.35)], .2, 5), .035, 'copper', 8, False); m.lathe([(0, -.07), (.07, -.04), (.07, .04), (0, .07)], 'brass', (x+.25, s*(R+.28), 5.9), 12)
    for x, r in zip(XV, RV):                                           # valve chests
        m.lathe([(.08, 5.80), (.12, 5.84), (.12, 6.1), (r+.10, 6.14), (r+.10, 6.24), (r+.02, 6.28)], C, (x, 0, 0), 28); m.lathe([(r+.02, 6.28), (r+.02, 8.40)], 'enamel_green', (x, 0, 0), 28); m.lathe([(r+.02, 8.40), (r+.10, 8.44), (r+.10, 8.60), (r*.7, 8.68), (.09, 8.72), (.08, 9.0), (0, 9.03)], 'steel', (x, 0, 0), 28); [m.lathe([(r+.022, z-.025), (r+.034, z-.02), (r+.034, z+.02), (r+.022, z+.025)], 'brass', (x, 0, 0), 28) for z in (6.6, 8.1)]; [bolt(m, (x+(r+.055)*np.cos(t), (r+.055)*np.sin(t), 8.60), .025, .06) for t in np.linspace(0, 2*PI, 12, endpoint=False)]
    for xa, xb, z in ((-5.5, -4.98, 7.5), (-3.3, -4.42, 7.5), (1.05, -.1, 7.5), (5.7, 4.6, 7.5)): m.cyl((xa, 0, z), (xb, 0, z), .26, C, 20)
    pipe(m, bend([(-9.6, 1.55, 9.75), (-4.42, 1.55, 9.75), (-4.42, .25, 9.4), (-4.42, .0, 8.95)], .5), .17, 'canvas'); pipe(m, bend([(-2.4, -.75, 8.3), (-2.4, -1.75, 8.9), (-.1, -1.75, 8.9), (-.1, -.25, 8.2)], .55), .22, 'canvas')
    pipe(m, bend([(2.2, 1.15, 8.2), (2.2, 1.95, 9.2), (4.6, 1.95, 9.2), (4.6, .4, 8.1)], .6), .31, 'canvas'); pipe(m, bend([(2.0, -1.15, 7.8), (2.0, -2.0, 9.35), (-4.98, -2.0, 9.35), (-4.98, -.4, 8.1)], .7), .31, 'canvas')
    for x in (-7.0, 7.0): pipe(m, bend([(x, 1.30, 7.0), (x, 2.45, 7.0), (x, 2.75, 5.6), (x, 2.75, 3.0), (x, 3.3, 1.2)], .8), .42, C, 24) if 0 else None
    # platforms with rails, ladders, starting place
    for s in (-1, 1):
        for z, y0, y1 in ((4.2, 1.95, 2.95), (6.7, 1.95, 2.80)):
            lo, hi = sorted((s*y0, s*y1)); grating(m, -7.7, 9.3, lo, hi, z); handrail(m, [(-7.65, s*(y1-.04), z), (9.25, s*(y1-.04), z)]); [beam(m, (x, s*1.35, z-.75), (x, s*(y1-.1), z-.05), (.06, .08), 'steel_grey') for x in (-5.55, -3.85, -.95, .75, 3.65, 5.55, 8.45)]
        for z0, z1, xl in ((0.0, 4.2, 9.42), (4.2, 6.7, -7.45)): [m.cyl((xl, s*2.45+e*.2, z0), (xl, s*2.45+e*.2, z1+.9), .022, 'steel', 8) for e in (-1, 1)]; [m.cyl((xl, s*2.45-.2, z), (xl, s*2.45+.2, z), .013, 'steel', 6, caps=False) for z in np.arange(z0+.3, z1+.05, .3)]
        # gauge board and hand wheels at the middle of the engine
        g = Mesh(); rb(g, (0, -.95, 0), (.05, .95, .95), 'mahogany', .01); [dial(g, (.05, y, z), r) for y, z, r in ((-.62, .66, .19), (-.12, .66, .19), (.36, .68, .15), (.72, .68, .15), (-.7, .24, .12), (-.36, .24, .12), (0, .24, .12), (.36, .24, .12), (.70, .24, .12))]; m.add(g, rotz(s*PI/2), (-.10, s*1.86, 2.35))
        for dx, R in ((-.9, .42), (.75, .30), (1.35, .30)): c = A([dx, s*2.42, 1.15]); m.cyl((dx, s*2.1, 1.15), c, .03, 'steel', 10); m.tube([c+[R*np.cos(t), 0, R*np.sin(t)] for t in np.linspace(0, 2*PI, 33)[:-1]], .022, 'steel', 8, closed=True); [m.tube([c, c+[R*np.cos(t), 0, R*np.sin(t)]], .012, 'steel', 6) for t in np.linspace(0, 2*PI, 6)[:-1]]
        [(m.tube([(x, s*2.35, .25), (x, s*2.50, 1.45)], .020, 'steel', 8), m.lathe([(0, -.05), (.03, -.02), (.03, .03), (0, .06)], 'mahogany', (x, s*2.507, 1.50), 10)) for x in (-.35, -.1, .15)]; rb(m, (-.5, min(s*2.2, s*2.45), .0), (.3, max(s*2.2, s*2.45), .3), 'steel_grey', .02)
    m.col = [(-9.4, -2.07, 0, 9.4, 2.07, 2.3), (-9.4, -1.6, 2.3, 9.4, 1.6, 9.6), *[(-7.7, min(s*1.6, s*y1), z-.06, 9.3, max(s*1.6, s*y1), z) for s in (-1, 1) for z, y1 in ((4.2, 2.95), (6.7, 2.80))]]; return m
def crank():                                                           # one throw, pin up, origin on the shaft axis
    m = Mesh(); t = np.linspace(0, PI, 13); P = [(.60*np.cos(a), CR+.46*np.sin(a)) for a in t]+[(-.50, .25)]+[(-.62, -.10), (-.55, -.60), (-.30, -.86), (.30, -.86), (.55, -.60), (.62, -.10)]+[(.50, .25)]
    P = [(.44*np.cos(a), CR+.42*np.sin(a)) for a in t]+[(-.50, .10), (-.58, -.25), (-.52, -.62), (-.28, -.84), (.28, -.84), (.52, -.62), (.58, -.25), (.50, .10)]
    for s in (-1, 1):
        x0, x1 = sorted((s*.30, s*.56)); n = len(P); m.tris([[(x1, *P[0]), (x1, *P[i]), (x1, *P[i+1])] for i in range(1, n-1)], 'steel'); m.tris([[(x0, *P[0]), (x0, *P[i+1]), (x0, *P[i])] for i in range(1, n-1)], 'steel'); m.quads([[(x0, *P[i]), (x0, *P[(i+1) % n]), (x1, *P[(i+1) % n]), (x1, *P[i])] for i in range(n)], 'steel'); m.cyl((s*.56, 0, 0), (s*.62, 0, 0), .42, 'steel', 28); m.cyl((s*.56, 0, CR), (s*.585, 0, CR), .20, 'steel', 20)
    m.cyl((-.31, 0, CR), (.31, 0, CR), .27, 'steel', 28); return m
def rod():                                                             # connecting rod, origin at the crank pin, small end at z = ROD
    m = Mesh(); m.cyl((-.26, 0, 0), (.26, 0, 0), .44, 'steel', 32); m.cyl((-.275, 0, 0), (.275, 0, 0), .32, 'brass', 28); rb(m, (-.24, -.50, -.20), (.24, .50, .26), 'steel', .05); [(m.cyl((x, y, -.42), (x, y, .52), .055, 'steel', 12), bolt(m, (x, y, .52), .085, .12), bolt(m, (x, y, .24), .085, .0)) if 0 else m.cyl((x, y, -.40), (x, y, .46), .06, 'steel', 12) for x in (-.13, .13) for y in (-.42, .42)]
    m.lathe([(.30, .40), (.21, .52), (.185, .75), (.155, 2.55), (.19, 2.75)], 'steel', n=24); rb(m, (-.34, -.20, 2.70), (.34, .20, 2.92), 'steel', .05); [(rb(m, (min(s*.20, s*.34), -.19, 2.85), (max(s*.20, s*.34), .19, ROD), 'steel', .03), m.cyl((s*.18, 0, ROD), (s*.38, 0, ROD), .24, 'steel', 24), m.cyl((s*.17, 0, ROD), (s*.40, 0, ROD), .16, 'brass', 20)) for s in (-1, 1)]; return m
def cross():                                                           # crosshead with slippers and piston rod, origin at the pin
    m = Mesh(); rb(m, (-.17, -.30, -.26), (.17, .30, .30), 'steel', .05); m.cyl((-.36, 0, 0), (.36, 0, 0), .13, 'steel', 20); [(rb(m, (-.36, min(s*.30, s*.60), -.32), (.36, max(s*.30, s*.60), .32), 'steel', .03), rb(m, (-.38, min(s*.59, s*.635), -.36), (.38, max(s*.59, s*.635), .36), 'brass', .008)) for s in (-1, 1)]; m.lathe([(.20, .28), (.20, .40), (.13, .46), (.12, .50), (.12, 3.4)], 'steel', n=22); m.lathe([(.0, .40), (.19, .40), (.19, .50), (0, .50)], 'steel', n=6); return m
def vrod():                                                            # eccentric with strap and twin rods, origin at the centre of the sheave
    m = Mesh(); m.cyl((-.09, 0, 0), (.09, 0, 0), .47, 'steel', 32); m.cyl((-.06, 0, 0), (.06, 0, 0), .54, 'steel_grey', 32); [m.lathe([(0, 0), (.05, 0), (.05, .1), (0, .12)], 'brass', (0, 0, .53), 10) for _ in (0,)]; [m.cyl((0, y, .50), (0, y*.5, VROD), .032, 'steel', 10) for y in (-.16, .16)]; rb(m, (-.05, -.24, .46), (.05, .24, .58), 'steel_grey', .01); rb(m, (-.05, -.12, VROD-.08), (.05, .12, VROD+.06), 'steel', .01); return m
def vtop():                                                            # link and valve spindle, origin at the upper pin
    m = Mesh(); a = np.linspace(-.42, .42, 11); m.grid([[(x, .95*np.sin(t), .95*(1-np.cos(t))+z) for t in a] for x, z in ((-.05, -.07), (.05, -.07), (.05, .07), (-.05, .07), (-.05, -.07))], 'steel', flip=True); m.cyl((-.10, 0, 0), (.10, 0, 0), .07, 'brass', 14); rb(m, (-.07, -.07, .05), (.07, .07, .28), 'steel', .01); m.cyl((0, 0, .2), (0, 0, 2.0), .045, 'steel', 14); return m
def turbine():                                                         # low-pressure Parsons turbine: stepped casing with ribs and bolted joint, exhaust trunks to both condensers
    m = Mesh(); C = 'steel_white'; z = 2.75
    prof = [(0, -5.0), (.62, -5.0), (.66, -4.9), (.66, -4.55), (1.05, -4.5), (1.28, -4.42), (1.42, -4.2), (1.50, -3.4), (1.62, -3.3), (1.70, -2.4), (1.84, -2.3), (1.95, -1.2), (2.12, -1.1), (2.25, .2), (2.42, .32), (2.55, 1.6), (2.62, 1.9), (2.62, 3.9), (2.50, 4.15), (1.7, 4.45), (.90, 4.60), (.66, 4.65), (.66, 5.05), (.62, 5.1), (0, 5.1)]
    g = Mesh(); g.lathe(prof, C, n=72); [g.lathe([(r-.03, x-.05), (r+.10, x-.045), (r+.10, x+.045), (r-.03, x+.05)], C, n=72) for r, x in ((1.50, -3.35), (1.70, -2.35), (1.95, -1.15), (2.25, .26), (2.58, 1.72), (2.62, 2.5), (2.62, 3.3), (2.60, 3.98))]; m.add(g, roty(PI/2), (0, 0, z))
    W = [(-4.75, .80), (-4.45, 1.35), (-4.2, 1.70), (-3.3, 1.86), (-2.35, 2.04), (-1.15, 2.42), (.26, 2.74), (1.72, 2.92), (3.98, 2.92), (4.4, 2.1), (4.8, .85)]
    for s in (-1, 1):                                                  # horizontal joint
        for (xa, wa), (xb, wb) in zip(W[:-1], W[1:]): q = lambda zz: [(xa, s*wa*.55, zz), (xb, s*wb*.55, zz), (xb, s*wb, zz), (xa, s*wa, zz)][::s]; slab(m, q(z+.10), q(z-.10), C); n = max(1, int(np.hypot(xb-xa, wb-wa)/.24)); [bolt(m, (xa+(xb-xa)*(k+.5)/n, s*(wa+(wb-wa)*(k+.5)/n-.10), z+.10), .05, .11) for k in range(n)]
        P = [(-1.5, 1.55, 1.10, .55), (-1.5, 2.6, 1.25, .8), (-.9, 3.5, 1.35, 1.0), (0, 4.4, 1.45, 1.15)]; T = np.linspace(0, 2*PI, 33); sq = lambda v: np.sign(v)*abs(v)**.55   # exhaust trunk: rounded box sweeping up and outwards
        path = [((2.9, s*1.2, 3.8), (1.0, .9)), ((2.9, s*2.0, 4.75), (1.02, .85)), ((2.9, s*3.2, 5.25), (1.05, .85)), ((2.9, s*4.6, 5.15), (1.08, .85)), ((2.9, s*5.8, 4.55), (1.1, .85)), ((2.9, s*6.4, 3.7), (1.12, .85)), ((2.9, s*6.5, 2.9), (1.12, .85))]; Q = [A(p) for p, _ in path]; G = []
        for i, (p, (a, b)) in enumerate(path): d = norm(Q[min(i+1, 6)]-Q[max(i-1, 0)]); v = norm(np.cross(d, [1., 0, 0])); G.append([A(p)+A([1., 0, 0])*a*sq(np.cos(t))+v*b*sq(np.sin(t)) for t in T])
        m.grid(G, C, closed=True, flip=False)
        for i in (2, 3, 4): c = Q[i]; m.tube([c+(A(p)-c)*1.02 for p in G[i][:-1]], .055, C, 8, closed=True); [bolt(m, c+(A(p)-c)*1.02, .03, .04) for p in G[i][::3]] if 0 else None
        rb(m, (1.75, min(s*5.35, s*7.6), 2.75), (4.05, max(s*5.35, s*7.6), 2.95), C, .02); [bolt(m, (x, s*y, 2.95), .035) for x in np.linspace(1.85, 3.95, 8) for y in (5.42, 7.5)]
        [rb(m, (x-.35, min(s*1.5, s*2.5), 0), (x+.35, max(s*1.5, s*2.5), z-.11), C, .05) for x in (-2.7, .9, 3.4)]; [rb(m, (x-.06, min(s*1.2, s*2.9), 0), (x+.06, max(s*1.2, s*2.9), 1.3), C, .02) for x in (-1.0, 2.2)]
        for x in (-3.0, 3.0): m.cyl((x, s*(3.05 if x > 0 else 2.15), 0), (x, s*(3.05 if x > 0 else 2.15), 6.0), .09, 'steel', 14)            # guide columns for lifting the casing
        pipe(m, bend([(-3.6, s*.9, 3.95), (-3.6, s*1.7, 5.0), (-3.6, s*2.6, 5.6), (-3.6, s*2.6, 6.9)], .6), .52, C, 28); v = Mesh(); v.lathe([(0, -.5), (.62, -.48), (.70, -.2), (.70, .2), (.62, .48), (0, .5)], C, n=32); m.add(v, rotx(PI/2), (-3.6, s*2.6, 5.9)); m.tube([A([-3.6, s*3.35, 5.9])+[.34*np.cos(t), 0, .34*np.sin(t)] for t in np.linspace(0, 2*PI, 25)[:-1]], .02, 'steel', 8, closed=True); m.cyl((-3.6, s*3.0, 5.9), (-3.6, s*3.36, 5.9), .035, 'steel', 10)
        c = Mesh(); c.lathe([(0, -1.0), (.95, -.98), (1.02, -.94), (1.02, -.62), (1.20, -.60), (1.20, -.48), (1.12, -.46), (1.12, 5.6), (1.20, 5.62), (1.20, 5.74), (1.02, 5.76), (1.02, 6.1), (.95, 6.14), (0, 6.16)], C, n=48); [c.lathe([(1.11, x-.04), (1.18, x-.035), (1.18, x+.035), (1.11, x+.04)], C, n=48) for x in (.8, 4.6)]; m.add(c, roty(PI/2), (.3, s*6.5, 1.55)); [bolt(m, (x+.3, s*6.5+1.16*np.cos(t), 1.55+1.16*np.sin(t)), .035, .05) for x in (-.55, 5.68) for t in np.linspace(0, 2*PI, 28, endpoint=False)]   # condenser under the trunk
        slab(m, [(1.75, s*6.5-1.05, 2.76), (4.05, s*6.5-1.05, 2.76), (4.05, s*6.5+1.05, 2.76), (1.75, s*6.5+1.05, 2.76)], [(1.75, s*6.5-.8, 2.2), (4.05, s*6.5-.8, 2.2), (4.05, s*6.5+.8, 2.2), (1.75, s*6.5+.8, 2.2)], C); [rb(m, (x-.2, s*6.5-.9, 0), (x+.2, s*6.5+.9, .75), C, .03) for x in (.6, 5.2)]; pipe(m, bend([(6.45, s*6.5, 1.9), (7.2, s*6.5, 1.9), (7.2, s*6.5, .1)], .5), .34, 'copper', 22)
    for x in (-5.0, 4.75): rb(m, (x-.45, -.85, 0), (x+.45, .85, z-.35), C, .05); rb(m, (x-.40, -.70, z-.36), (x+.40, .70, z+.62), C, .12); rb(m, (x-.16, -.16, z+.60), (x+.16, .16, z+.78), 'brass', .03); [bolt(m, (x+a, y, z+.10), .05, .16) for a in (-.3, .3) for y in (-.78, .78)]
    m.cyl((-11.2, 0, 2.2), (-8.8, 0, 2.2), .36, 'steel', 28) if 0 else None; m.cyl((-8.9, 0, z), (-5.4, 0, z), .33, 'steel', 32); [m.cyl((x, 0, z), (x+.14, 0, z), .60, 'steel', 32) for x in (-7.3, -7.15)]; m.lathe([(.33, 0), (.52, .02), (.52, .25), (.33, .27)], 'steel', (5.1, 0, 0), 24) if 0 else None
    for x, y in ((-2.0, 1.2), (-.4, -1.35), (1.0, 1.4)): t = np.arcsin(min(.95, abs(y)/2.0)); m.lathe([(.30, 0), (.30, .05), (.26, .08), (0, .09)], C, (x, y*.8, z+np.sqrt(max(.1, np.interp(x, [-2.3, -1.2, .2, 1.6], [1.84, 1.95, 2.25, 2.55])**2-(y*.8)**2))-.02), 20)
    g = Mesh(); rb(g, (0, -.6, 0), (.04, .6, .7), 'mahogany', .01); [dial(g, (.04, yy, zz), .13) for yy in (-.36, 0, .36) for zz in (.2, .5)]; m.add(g, rotz(PI), (-5.50, 0, 1.3))
    m.col = [(-5.5, -.9, 0, -4.2, .9, 3.6), (-4.4, -2.0, 0, -1.1, 2.0, 4.7), (-1.1, -2.7, 0, 4.5, 2.7, 5.4), (4.2, -.9, 0, 5.3, .9, 3.6), (-8.9, -.35, 2.3, -5.4, .35, 3.2), *[(1.8, min(s*2.6, s*7.6), 3.2, 4.05, max(s*2.6, s*7.6), 6.0) for s in (-1, 1)], *[(-.7, min(s*5.35, s*7.65), 0, 6.5, max(s*5.35, s*7.65), 2.95) for s in (-1, 1)]]; return m
LIB = dict(engine=(engine, 0, 0, (19.4, 5.9), 1), turbine=(turbine, 0, 0, (14.2, 15.2), 1), eng_crank=(crank, 0, 0, (1.3, 1.3), 0), eng_rod=(rod, 0, 0, (.8, 1.1), 0), eng_cross=(cross, 0, 0, (.8, 1.3), 0), eng_vrod=(vrod, 0, 0, (.2, 1.1), 0), eng_vtop=(vtop, 0, 0, (.2, .9), 0))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    for n, (f, mass, vol, fp, col) in LIB.items(): P = f().arrays()[0]; V = P.reshape(-1, 3); print(f'{n:10s} {len(P):6d} tris lo {V.min(0).round(2)} hi {V.max(0).round(2)}', '' if np.isfinite(V).all() else 'NAN')
