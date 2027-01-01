"""Belongings and table ware seen everywhere on board: framed pictures, set plates, suitcases, heaps of luggage, rugs, silver, games, sewing; lift gate, lattice gates, key board, water cask, invalid chair, lifebuoy. Conventions as in props.py."""
import numpy as np
from meshlib import *
from props import rb, cushion
from smalls import sl, UP, M1, border, folded
from fittings import ringt, screw
from stores import board
from cabinet import turned
from household import xl, yl, rod, frame
from topside import plate
from details import atlas
import labels as LB, signs as SG
PI = np.pi; lin = np.linspace; r_ = np.random.default_rng; B, S, K, W, E = 'brass', 'steel', 'iron', 'mahogany', 'black'
F = lambda f, *a, **k: (lambda: f(*a, **k))
# ---- pictures
GILT = [(0, 0), (0, .016), (.003, .020), (.005, .026), (.010, .032), (.017, .035), (.024, .033), (.029, .027), (.031, .022), (.034, .021), (.036, .022), (.040, .0215), (.046, .017), (.053, .013), (.057, .012), (.0585, .0135), (.061, .0135), (.063, .011), (.066, .008)]
OAK = [(0, 0), (0, .018), (.002, .021), (.006, .022), (.030, .022), (.033, .020), (.035, .015), (.041, .013), (.043, .0145), (.046, .0145), (.048, .010)]
def picture(i, w, h, fr='gilt'):                                        # moulded frame, mitred, with bead row and leaf corners (gilt) or plain oak with gilt slip; bevelled mount; screwed to the panelling with brass plates as on a ship
    P = GILT if fr == 'gilt' else OAK; m = Mesh(); M_ = (0, 0, 0); k = P[-1][0]; border(m, w, h, P if fr == 'gilt' else P[:8], fr, None, M_); fr != 'gilt' and border(m, w, h, P[7:], 'gilt', None, M_)
    if fr == 'gilt':
        o = .034; Y, Z = w/2-o, h/2-o; L = [(-Y, -Z, 1, 0, 2*Y), (Y, -Z, 0, 1, 2*Z), (Y, Z, -1, 0, 2*Y), (-Y, Z, 0, -1, 2*Z)]
        for y, z, dy, dz, l in L: n = int(l/.0115); [m.add(BEAD, None, (.0212, y+dy*l*(j+.5)/n, h/2+z+dz*l*(j+.5)/n)) for j in range(n)]
        for sy in (-1, 1):
            for sz in (-1, 1):
                c = A([.030, sy*(w/2-.017), h/2+sz*(h/2-.017)])
                for a, l, q in ((0, .040, .011), (-.62, .050, .010), (.62, .050, .010), (-1.05, .052, .008), (1.05, .052, .008)):        # acanthus: five ribbed leaflets spreading from the mitre
                    d = A([0, -sy*np.cos(a+PI/4), -sz*np.sin(a+PI/4)]); e = np.cross(A([1., 0, 0]), d); u = lin(0, 1, 9); G = [[c+d*l*t+e*q*np.sin(PI*min(1, t*.93+.07))**.8*v+A([.006*np.sin(PI*t)*(1-v*v*.8)-.008*t*t+.0015*(abs(v) < .1), 0, 0]) for v in (-1, -.5, 0, .5, 1)] for t in u]; g = Mesh(); g.grid(G, fr); nx = g.arrays()[1][:, :, 0].mean(); m.grid(G, fr, flip=bool(nx < 0))
                xl(m, [(.0095, -.004), (.010, .004), (.006, .009), (0, .0105)], fr, c, 14, 10)
    mount = .014 if i in (10, 11, 15) else 0
    if mount: border(m, w-2*k, h-2*k, [(0, .0095), (mount, .0095), (mount+.003, .0065)], 'paper', None, (0, 0, k))
    for y in (-w*.28, w*.28):
        for s, z in ((1, h), (-1, 0)): rb(m, (0, y-.010, min(z-s*.004, z+s*.026)), (.0022, y+.010, max(z-s*.004, z+s*.026)), B, .0008); screw(m, (.0022, y, z+s*.017), UP, .0045)
    t = k+mount+(.002 if mount else -.002); k = SG.PAINTED.get(i, i); c, r = k % 4, k//4; return atlas(m, (.0072, -w/2+t, t), (.0072, w/2-t, t), (.0072, w/2-t, h-t), (.0072, -w/2+t, h-t), 'paintings' if i in SG.PAINTED else 'prints', (c+.004)/4, (r+.004)/4, (c+.996)/4, (r+.996)/4)
BEAD = M1(lambda g: g.lathe([(0, -.0044), (.0031, -.0031), (.0044, 0), (.0031, .0031), (0, .0044)], 'gilt', n=7))
# ---- table
def dplate():                                                           # place plate of the saloon: fluted rim with two gilt lines, napkin folded as a bishop's mitre
    m = Mesh(); sl(m, [(0, .0032), (.070, .0032), (.0715, 0), (.0745, 0), (.076, .0032), (.090, .0068), (.1235, .0205), (.1250, .0222), (.1238, .0236), (.092, .0112), (.084, .0082), (0, .0080)], 'china', n=56, k=60); [m.lathe([(a, za), ((a+b)/2, (za+zb)/2+.0004), (b, zb)], 'gilt', n=56) for a, za, b, zb in ((.1245, .0238, .1215, .0231), (.0955, .0131, .0940, .0125))]
    n = 73; t = lin(0, 2*PI, n); g = Mesh(); pk = .020+.100*abs(np.cos(t))**2.2*(1-.06*np.cos(t)); D = 17
    def sheet_(H, off, th, ph): G = [[((.030+.011*u-.016*u*abs(np.cos(a))**3+off)*np.cos(a), (.052-.007*u+.006*np.sin(u*PI)+off*.8)*np.sin(a)+.0015*np.sin(3*a+ph)*u, .0085+h_*u+.0012*np.sin(7*a+ph)*u) for a, h_ in zip(t, H)] for u in lin(0, 1, D)]; I = [[(x-th*np.cos(a), y-th*np.sin(a), z-.0005) for (x, y, z), a in zip(R, t)] for R in G]; g.grid(G, 'linen', closed=True); g.grid(I[::-1], 'linen', closed=True); g.tube([(A(p)+A(q))/2 for p, q in zip(G[-1][:-1], I[-1])], th*.62, 'linen', 6, closed=True)
    sheet_(pk, 0., .0022, .4); sheet_(.034+.013*np.sin(t+.7)+.004*np.sin(3*t), .0028, .0018, 2.1)
    for s in (-1, 1): g.tube([(.0325*np.cos(a)*1.02, s*(.053)*abs(np.sin(a)), z) for a, z in zip(lin(PI/2-.55, PI/2+.5, 12), lin(.016, .058, 12))], .0012, 'linen', 5)
    m.add(g, rotz(.12)); return m
def cake_stand():                                                       # two-tier stand with pierced china tiers on a silver stem; petits fours, eclairs, tarts
    m = Mesh(); N = 'silver'; sl(m, [(.050, 0), (.052, .004), (.046, .009), (.026, .014), (.010, .024), (.007, .030)], N, n=36, k=36); q = r_(7)
    for z, r in ((.030, .138), (.172, .102)): sl(m, [(0, z), (r*.80, z), (r*.90, z+.004), (r, z+.016), (r*.985, z+.0185), (r*.88, z+.0085), (r*.78, z+.0050), (0, z+.0050)], 'china', n=60, k=50, ribs=None); m.lathe([(r*.998, z+.0168), (r*.985, z+.0192), (r*.970, z+.0180)], 'gilt', n=60); ringt(m, (0, 0, z+.0052), r*.70, .0009, 'gilt', 61)
    sl(m, [(.007, .030), (.010, .040), (.006, .052), (.0045, .100), (.009, .112), (.0045, .124), (.006, .160), (.012, .170), (.012, .180), (.006, .190), (.0045, .250), (.008, .262), (.004, .272)], N, n=24, k=60); m.tube([(.018*np.cos(a), 0, .290+.018*np.sin(a)) for a in lin(-PI/2, 1.5*PI, 33)[:-1]], .0028, N, 9, closed=True)
    for z, R, n in ((.0355, .100, 9), (.0355, .050, 5), (.1775, .068, 7), (.1775, .030, 3)):
        for k, a in enumerate(np.arange(n)*2*PI/n+z*9):
            c = A([R*np.cos(a), R*np.sin(a), z]); j = (k*2+int(R*100)) % 4
            if j == 0: sl(m, [(0, 0), (.013, 0), (.0135, .001), (.0185, .013), (.0188, .015), (.016, .016)], 'kraft', c, 26, 18, ribs=(18, .035)); sl(m, [(.0165, .0150), (.0120, .0185), (0, .0200)], 'velvet_red', c, 20, 12); sl(m, [(.006, .018), (.0065, .022), (.003, .027), (0, .0290)], 'petal_white', c, 16, 14)
            elif j == 1: g = Mesh(); u = lin(-1, 1, 15); g.tube([(0, .026*v, .009+.0012*np.cos(v*3)) for v in u], [.0098*(1-abs(v)**6)**.5+.0006 for v in u], 'kraft', 14); g.grid([[(.0092*np.sin(p)*(1-abs(v)**5)**.5, .0235*v, .0098+.0100*np.cos(p)*(1-abs(v)**5)**.5+.0002) for p in lin(-.95, .95, 9)] for v in u], 'leather_brown', flip=True); m.add(g, rotz(a), c)
            elif j == 2: g = Mesh(); rb(g, (-.012, -.012, 0), (.012, .012, .017), ('petal_red', 'petal_white')[k % 2], .0035); sl(g, [(.0035, .017), (.003, .020), (0, .0212)], 'gilt', n=10, k=8); m.add(g, rotz(a+.3), c)
            else: sl(m, [(0, 0), (.016, .001), (.019, .006), (.015, .011), (.013, .013), (.017, .017), (.010, .024), (0, .026)], 'kraft', c, 22, 24); sl(m, [(.0135, .0190), (.0095, .0247), (0, .0267)], 'linen', c, 18, 10)
    return m
def candelabrum():                                                      # four branches round a centre light: knopped stem, leaf-wrapped arms, drip pans, candles burnt to different lengths
    m = Mesh(); N = 'silver'; sl(m, [(0, 0), (.074, 0), (.078, .004), (.076, .009), (.066, .013), (.060, .020), (.036, .030), (.018, .042), (.012, .060), (.016, .072), (.022, .080), (.016, .090), (.009, .102), (.010, .170), (.014, .186), (.024, .198), (.024, .206), (.014, .218), (.010, .232), (.016, .242), (.020, .250), (.008, .262)], N, n=48, k=110); ringt(m, (0, 0, .0125), .064, .0022, N, 61)
    from scipy.interpolate import CubicSpline as CS; q = r_(5)
    def light(c, l): sl(m, [(.005, -.012), (.010, -.006), (.024, .000), (.0265, .004), (.0245, .0045), (.012, .002), (.010, .008), (.0125, .018), (.0125, .028), (.0145, .030), (.0135, .032), (.0100, .031)], N, c, 28, 36); u = lin(0, 1, 8); m.tube([(c[0], c[1], c[2]+.022+l*v) for v in u], [.0096]*6+[.0094, .0080], 'petal_white', 16); sl(m, [(.0080, 0), (.0060, -.0012), (0, -.0020)], 'petal_white', (c[0], c[1], c[2]+.022+l), 14, 6); m.tube([(c[0], c[1], c[2]+.020+l), (c[0]+.001, c[1], c[2]+.028+l), (c[0]+.0035, c[1], c[2]+.033+l)], .0010, E, 5); [m.tube([(c[0]+.0100*np.cos(a), c[1]+.0100*np.sin(a), c[2]+.022+l*f) for f in (1, .86, .74)], [.0014, .0018, .0026], 'petal_white', 6) for a in q.uniform(0, 6, 2)]
    for k, a in enumerate(np.arange(4)*PI/2):
        d = A([np.cos(a), np.sin(a), 0]); z = A([0, 0, 1.]); P = [d*.012+z*.208, d*.040+z*.190, d*.078+z*.198, d*.110+z*.232, d*.114+z*.252]; u = lin(0, 1, 30); C = CS(lin(0, 1, 5), P)(u); m.tube(C, .0052-.0018*u, N, 12); m.tube([d*(.050+.014*(1-t)*np.cos(5*t))+z*(.203+.014*(1-t)*np.sin(5*t)) for t in lin(0, 1, 22)], [.0028*(1-.5*t) for t in lin(0, 1, 22)], N, 8); ringt(m, d*.040+z*.1905, .0065, .0022, N, 15, 0 if abs(d[0]) > .5 else 1); light(d*.114+z*.262, (.072, .055, .066, .048)[k])
    light((0, 0, .272), .086); return m
def cloche():                                                           # oval meat dish with gadrooned border, domed cover with beaded edge and leaf handle
    N = 'silver'; m = Mesh(); a = lin(0, 2*PI, 121); el = lambda k, z, w=0.: [(.160*k*(1+w*np.cos(60*t))*np.cos(t), .229*k*(1+w*np.cos(60*t))*np.sin(t), z) for t in a]
    m.grid([el(.02, 0), el(.78, 0), el(.82, .003), el(.90, .010), el(.985, .0135, .004), el(1.0, .0150, .005), el(.985, .0170, .005), el(.94, .0150), el(.89, .0125), el(.80, .0060), el(.02, .0060)], N, closed=True); c = [(.865, .0135), (.868, .020), (.855, .024), (.845, .040), (.80, .070), (.70, .100), (.52, .124), (.30, .138), (.10, .1425), (.02, .143)]; from scipy.interpolate import PchipInterpolator as pc; u = lin(0, 1, len(c)); R, Z = (pc(u, [p[j] for p in c])(lin(0, 1, 40)) for j in (0, 1)); m.grid([el(r, z) for r, z in zip(R, Z)], N, closed=True)
    [m.add(M1(lambda g: g.lathe([(.0030, 0), (.0022, .0022), (0, .0032)], N, n=7)), None, (.160*.862*np.cos(t), .229*.862*np.sin(t), .0215)) for t in lin(0, 2*PI, 110)[:-1]]; t = lin(0, PI, 25); m.tube([(0, -.050*np.cos(v), .136+.040*np.sin(v)**.75) for v in t], [.0042+.0030*np.sin(v)**2 for v in t], N, 12)
    for s in (-1, 1): [m.grid([[(.0135*np.sin(PI*(.1+.9*(1-p)))*v+off*.016*(1-p), s*(.050+.040*(1-p)), .138-.020*(1-p)**1.5+.004*(1-v*v)-off*off*.002) for v in lin(-1, 1, 7)] for p in lin(0, 1, 11)], N, flip=s < 0) for off in (-1, 0, 1)]
    return m
def chess():                                                            # inlaid board with moulded edge, Staunton men in white and red, a game broken off
    m = Mesh(); rb(m, (-.172, -.172, 0), (.172, .172, .010), W, .003); rb(m, (-.160, -.160, .009), (.160, .160, .0112), 'walnut', .0006); [m.quad((-.144+.036*i+.0002, -.144+.036*j+.0002, .0118), (-.144+.036*(i+1)-.0002, -.144+.036*j+.0002, .0118), (-.144+.036*(i+1)-.0002, -.144+.036*(j+1)-.0002, .0118), (-.144+.036*i+.0002, -.144+.036*(j+1)-.0002, .0118), ('walnut', 'oak')[(i+j) % 2]) for i in range(8) for j in range(8)]
    FOOT = lambda r: [(0, 0), (r, 0), (r, .0022), (r*.94, .0038), (r*.78, .0052), (r*.80, .0064), (r*.55, .0085)]
    def man(p, c, mat, a=0.):
        g = Mesh()
        if p == 'P': sl(g, FOOT(.0110)+[(.0040, .0150), (.0035, .0180), (.0068, .0192), (.0068, .0202), (.0036, .0212), (.0056, .0240), (.0060, .0262), (.0045, .0300), (0, .0316)], mat, n=20, k=44)
        elif p == 'R': sl(g, FOOT(.0130)+[(.0072, .0120), (.0062, .0250), (.0085, .0275), (.0088, .0300), (.0088, .0345), (.0060, .0345), (.0060, .0318), (0, .0318)], mat, n=24, k=50); [rb(g, (.0073*np.cos(b)-.0019, .0073*np.sin(b)-.0019, .0335), (.0073*np.cos(b)+.0019, .0073*np.sin(b)+.0019, .0368), mat, .0005) for b in np.arange(6)*PI/3]
        elif p == 'N': sl(g, FOOT(.0130)+[(.0080, .0110), (.0078, .0135), (0, .0135)], mat, n=24, k=30); g.tube([(-.0020, 0, .0125), (-.0045, 0, .0200), (-.0035, 0, .0290), (.0015, 0, .0355), (.0060, 0, .0345), (.0100, 0, .0300), (.0118, 0, .0268)], [.0070, .0066, .0062, .0058, .0048, .0038, .0026], mat, 14); [g.tube([(.0000, s*.0022, .0385), (-.0008, s*.0028, .0430)], [.0018, .0004], mat, 6) for s in (-1, 1)]; g.tube([(-.0095, 0, .0180), (-.0105, 0, .0260), (-.0072, 0, .0345), (-.0005, 0, .0402)], [.0012, .0020, .0022, .0014], mat, 7)
        elif p == 'B': sl(g, FOOT(.0125)+[(.0046, .0170), (.0038, .0265), (.0082, .0285), (.0082, .0297), (.0045, .0312), (.0066, .0360), (.0060, .0405), (.0025, .0455), (.0022, .0466), (.0028, .0480), (0, .0505)], mat, n=22, k=60); g.add(M1(lambda h: rb(h, (-.0055, -.0070, -.0004), (.0055, .0070, .0004), E, .0001)), roty(-.6), (.0035, 0, .0405))
        elif p == 'Q': sl(g, FOOT(.0140)+[(.0056, .0200), (.0044, .0350), (.0092, .0375), (.0092, .0390), (.0052, .0405), (.0064, .0460), (.0092, .0540), (.0070, .0540), (.0050, .0565), (.0020, .0580), (.0028, .0602), (0, .0630)], mat, n=26, k=70); [g.add(M1(lambda h: h.lathe([(0, -.0013), (.0013, 0), (0, .0013)], mat, n=6)), None, (.0084*np.cos(b), .0084*np.sin(b), .0545)) for b in np.arange(8)*PI/4]
        else: sl(g, FOOT(.0140)+[(.0058, .0210), (.0046, .0380), (.0096, .0405), (.0096, .0422), (.0054, .0438), (.0066, .0500), (.0090, .0580), (.0080, .0592), (.0045, .0620), (.0016, .0632), (.0016, .0640)], mat, n=26, k=70); rb(g, (-.0011, -.0013, .0630), (.0011, .0013, .0720), mat, .0004); rb(g, (-.0011, -.0038, .0668), (.0011, .0038, .0692), mat, .0004)
        m.add(g, rotz(a), c)
    at = lambda s: (-.126+.036*(ord(s[0])-97), -.126+.036*(int(s[1])-1), .0118)
    for L, mat, a in ((('Kg1', 'Qe2', 'Rd1', 'Rf1', 'Bb3', 'Nf3', 'Pa2', 'Pb2', 'Pc3', 'Pe4', 'Pf2', 'Pg2', 'Ph3'), 'bone', PI/2), (('Kg8', 'Qc7', 'Ra8', 'Rf8', 'Bb7', 'Nf6', 'Pa6', 'Pb5', 'Pc5', 'Pe5', 'Pf7', 'Pg6', 'Ph7'), 'enamel_red', -PI/2)): [man(s[0], at(s[1:]), mat, a+.1*(i % 5-2)) for i, s in enumerate(L)]
    for i, p in enumerate('NBP'): man(p, (-.154, -.07+.035*i, .0112), 'enamel_red', i)
    man('P', (.154, .06, .0112), 'bone'); man('N', (.154, .025, .0112), 'bone', 2.); return m
def sewing():                                                           # work basket: woven bowl, wound balls of wool, knitting on needles, scissors, reels
    m = Mesh(); q = r_(9); a = lin(0, 2*PI, 97)
    for j in range(15): z = .004+.0052*j; r = .094+.0215*(j/14)**.8; m.tube([((r+.0022*np.cos(24*t+PI*(j % 2)))*np.cos(t), (r+.0022*np.cos(24*t+PI*(j % 2)))*np.sin(t), z) for t in a[:-1]], .0029, 'wicker', 6, closed=True)
    m.lathe([(0, .002), (.094, .002)], 'wicker', n=40); [m.tube([((.1165+.004*np.cos(20*t+p))*np.cos(t), (.1165+.004*np.cos(20*t+p))*np.sin(t), .083+.004*np.sin(20*t+p)) for t in lin(0, 2*PI, 241)[:-1]], .0028, 'wicker', 6, closed=True) for p in (0, 2*PI/3, 4*PI/3)]
    def ball(c, r, mat):
        sl(m, [(r*np.sin(u), -r*np.cos(u)) for u in lin(0, PI, 15)], mat, c, 24, 24)
        for k in range(8):
            n = norm(q.normal(size=3)); u = norm(np.cross(n, [.3, .5, .8])); v = np.cross(n, u)
            for o in lin(-.55, .55, 7): rr = r*np.sqrt(1-o*o)*1.012; m.tube([A(c)+n*r*o+rr*(u*np.cos(t)+v*np.sin(t)) for t in lin(0, 2*PI, 29)[:-1]], r*.045, mat, 5, closed=True)
    ball((.040, .034, .066), .036, 'blanket_red'); ball((-.046, .030, .062), .034, 'wool_navy'); ball((.006, -.048, .066), .037, 'wool_grey')
    u = lin(0, 1, 40); G = [[(.062+.055*t+.006*np.sin(5*b), -.055+.110*b, .100+.018*np.sin(PI*t)-.040*max(0, t-.55)*2+.0016*np.sin(60*b)*np.sin(40*t)) for b in u] for t in lin(0, 1, 30)]; [m.grid([[(x, y, z+d) for x, y, z in R] for R in G], 'wool_grey', flip=f) for d, f in ((.002, True), (-.002, False))]; m.tube([G[0][i] for i in range(40)], .0042, 'wool_grey', 7)
    for s, yy in ((-1, -.006), (1, .010)): p, e = A([.060, yy-s*.10, .104]), A([.066, yy+s*.085, .112]); m.tube([p, e, e+(e-p)*.04], [.0019, .0019, .0004], S, 8); sl(m, [(0, -.0045), (.0045, 0), (0, .0045)], E, p, 14, 10)
    for x, y, mt in ((-.050, -.030, 'velvet_green'), (-.070, .004, 'petal_red')): sl(m, [(0, .086), (.0105, .086), (.0105, .090), (.0062, .0915), (.0095, .094), (.0095, .108), (.0062, .1105), (.0105, .112), (.0105, .116), (0, .116)], mt, (x, y, 0), 18, 30); [m.lathe([(0, z+e*.0002), (.0108, z+e*.0002), (.0108, z-e*.0036), (.005, z-e*.0036)][::e], 'pine', (x, y, 0), 18) for z, e in ((.0860, -1), (.1160, 1))]
    g = Mesh(); [(g.tube([(0, 0, 0), (.040, s*.004, 0), (.052, s*.010, 0)], [.0022, .0024, .0020], S, 7), g.tube([(.066+.014*np.cos(t), s*(.016+.008*np.sin(t)), 0) for t in lin(0, 2*PI, 21)[:-1]], .0019, S, 7, closed=True), plate(g, [(0, -s*.0035, 0), (0, s*.003, 0), (-.050, s*.0006, 0)], .0012, S)) for s in (-1, 1)]; m.add(g, rotz(2.2)@roty(.15), (-.010, .085, .094)); return m
# ---- luggage
def rr_(l, h, r, i=0., n=7, cz=None):                                   # rounded rectangle in (y, z), standing on z = 0, inset i
    R = max(r-i, .0015); cz = h/2; o = []
    for sy, sz, a0 in ((1, -1, -PI/2), (1, 1, 0), (-1, 1, PI/2), (-1, -1, PI)): o += [(sy*(l/2-i-R)+R*np.cos(a), cz+sz*(h/2-i-R)+R*np.sin(a)) for a in lin(a0, a0+PI/2, n)]
    return o
def shell(m, x0, x1, l, h, r, e, mat, z=0.):                            # box with rounded edges, flat faces at x0 and x1
    g = Mesh(); q = lin(0, PI/2, 6); S_ = [(x0+e*(1-np.sin(a)), e*(1-np.cos(a))) for a in q[::-1]]+[(x1-e*(1-np.sin(a)), e*(1-np.cos(a))) for a in q]; L = [[(x, y, v+z) for y, v in rr_(l, h, r, i)] for x, i in S_]; L = [p+p[:1] for p in L]; G = A(L); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[5], axis=0), axis=1))]; V = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, 3], axis=0), axis=1))]
    g.grid(G, mat, closed=True, U=[[(a*2, b*2) for a in u] for b in V]); T, N = g.arrays()[:2]; bad = ((T.mean(1)-A([(x0+x1)/2, 0, z+h/2]))*N.mean(1)).sum(1).mean() < 0; m.grid(G, mat, closed=True, U=[[(a*2, b*2) for a in u] for b in V], flip=bool(bad))
    for P, s in ((G[0][:-1], -1), (G[-1][:-1], 1)): c = P.mean(0); k = len(P); m.tris([[c, P[i], P[(i+1) % k]][::s] for i in range(k)], mat)
def corner(m, x0, x1, l, h, r, e, mat, sy, sz, L0=.052, t=.0016, z=0.):   # leather cap sewn over one corner of such a box, both faces
    n = 9; q = lin(0, PI/2, 5); half = [(e*(1-np.sin(a)), e*(1-np.cos(a))) for a in q]; prof = [(x0-t, L0*v) for v in (.96, .8, .5)]+[(x0+d-t*(1-d/e), i-t*d/e) for d, i in half[::-1]]+[(x1-d+t*(1-d/e), i-t*d/e) for d, i in half]+[(x1+t, L0*v) for v in (.5, .8, .96)]; G = []
    for x, i in prof:
        R = max(r-i, .0015)+(t if i <= e else 0); w = L0*max(0., 1-(max(i, 0)/L0)**2.2)**(1/2.2); cy, cz = l/2-max(i, 0)-max(r-i, .0015), h/2-max(i, 0)-max(r-i, .0015); arc = [(cy+R*np.cos(a), cz+R*np.sin(a)) for a in lin(0, PI/2, n)]; p = [(arc[0][0], arc[0][1]-w*v) for v in (1, .6, .25)]+arc+[(arc[-1][0]-w*v, arc[-1][1]) for v in (.25, .6, 1)]; G.append([(x, sy*y, z+h/2+sz*v) for y, v in p])
    g = Mesh(); g.grid(G, mat); T, N = g.arrays()[:2]; c = A([(x0+x1)/2, sy*(l/2-L0), z+h/2+sz*(h/2-L0)]); m.grid(G, mat, flip=bool(((T.mean(1)-c)*N.mean(1)).sum(1).mean() < 0))
    for k in (0, -1): R = A(G[k]); d = R-c; d[:, 0] = 0; R = R-.0025*d/np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]*-1; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]; J = np.arange(.002, s[-1], .0062); at = lambda v: A([np.interp(v, s, R[:, j]) for j in range(3)]); [m.tube([at(v), at(min(v+.0040, s[-1]))], .00055, 'hide_tan' if mat != 'hide_tan' else 'linen', 4) for v in J]
def clasp(m, x, y, z):                                                  # nickelled lever lock on the seam, seen from above (z) with the flap to +x
    rb(m, (x-.020, y-.021, z-.0005), (x+.026, y+.021, z+.0022), B, .0012); rb(m, (x+.002, y-.0135, z+.002), (x+.0225, y+.0135, z+.0065), B, .0022); m.add(M1(lambda g: sl(g, [(.0052, 0), (.0052, .0012), (.0035, .0018), (0, .0018)], B, n=16, k=10)), None, (x+.0125, y, z+.0065)); rb(m, (x+.0120, y-.0009, z+.0082), (x+.0150, y+.0009, z+.0086), E, .0001); m.cyl((x-.0015, y-.0115, z+.0035), (x-.0015, y+.0115, z+.0035), .0023, B, 10); [screw(m, (x+u, y+s*.0165, z+.0022), None, .0026) for u in (-.014, .019) for s in (-1, 1)]
def suitcase(hide='hide_tan', edge='hide_dark', straps=True, tag=True, l=.64, h=.41, d=.19, sticks=(('wanted', -.02, .14, .17, .05), ('hotel1', .10, .27, .13, -.12)), q0=0):
    m = Mesh(); x = d/2; r, e = .026, .009; seam = .014; shell(m, -x, seam-.0012, l, h, r, e, hide); shell(m, seam+.0012, x, l, h, r, e, hide); g = [(0, y, z) for y, z in rr_(l, h, r, .0035)]; m.tube([(seam, y, z) for _, y, z in g], .0042, edge, 7, closed=True)
    for s in (-1, 1): m.tube([(seam+s*.0095, y*(1+.0012/l), z+(z-h/2)*.0012/h) for _, y, z in [(0, a, b) for a, b in rr_(l, h, r, 0)]], .0017, edge, 6, closed=True)
    for sy in (-1, 1):
        for sz in (-1, 1): corner(m, -x, x, l, h, r, e, edge, sy, sz)
        clasp(m, seam, sy*.135, h); m.tube([(0, sy*.086, h-.001), (0, sy*.086, h+.013), (0, sy*.066, h+.013), (0, sy*.066, h-.001)], .0028, B, 8); rb(m, (-.014, sy*.076-.017, h-.0008), (.0105, sy*.076+.017, h+.0016), edge, .0008)
        rb(m, (-.060, sy*(l/2-.11)-.008, -.0002), (.060, sy*(l/2-.11)+.008, .0035), B, .0015) if not straps else None
    t = lin(0, PI, 25); m.tube([(0, -.076*np.cos(a), h+.010+.036*np.sin(a)**.55) for a in t], [.0052+.0052*np.sin(a)**2 for a in t], edge, 12); [ringt(m, (0, s*.0745, h+.0155), .0065, .0018, B, 15, 1) for s in (-1, 1)]
    if straps:
        for sy in (-1, 1):
            yy = sy*.215; w = .0145; o = .0024; P = [(px, pz) for px, pz in [(-x-o, .030), (-x-o, h-.012), (-x+.006, h+o), (0, h+o+.001), (x-.006, h+o), (x+o, h-.012), (x+o, .030), (x+.000, .0035), (x-.012, -.0001), (-x+.012, -.0001), (-x, .0035), (-x-o, .030)]]; G = [[(a, yy+v*w, b) for v in (-1, 1)] for a, b in P]; gg = Mesh(); gg.grid(G, edge); T, N = gg.arrays()[:2]; m.grid(G, edge, flip=bool(((T.mean(1)-A([0, yy, h/2]))*N.mean(1)).sum(1).mean() < 0))
            [m.tube([(a, yy+s*w, b) for a, b in P], .0013, edge, 5) for s in (-1, 1)]
            z0 = h*.60; m.tube([(x+.0045, yy-.020, z0), (x+.0045, yy+.020, z0), (x+.0045, yy+.020, z0+.030), (x+.0045, yy-.020, z0+.030)], .0021, B, 8, closed=True); m.tube([(x+.0050, yy, z0+.030), (x+.0072, yy, z0+.002)], .0016, B, 7); rb(m, (x+.0026, yy-.0135, z0-.085), (x+.0048, yy+.0135, z0+.026), edge, .0010); rb(m, (x+.0026, yy-.0175, z0-.022), (x+.0066, yy+.0175, z0-.010), edge, .0012); [m.disc((x+.0049, yy, z0-.035-.014*k), .0016, E, 8, 1, 0) for k in range(4)]
    for n, a, b, c, tn in sticks: LB.stick(m, (x+.0008, a, b), (1, 0, 0), c, n, tn)
    if tag: m.tube([(0, .045, h+.044), (.020, .060, h+.030), (x+.006, .078, h+.002), (x+.011, .080, h-.022)], .0011, 'linen', 5); g = Mesh(); plate(g, [(0, -.021, -.078), (0, .021, -.078), (0, .021, -.010), (0, .012, 0), (0, -.012, 0), (0, -.021, -.010)], .0010, 'kraft'); g.add(M1(lambda u: u.lathe([(.0052, 0), (.0052, .0006), (.0022, .0008)], 'petal_red', n=12)), UP, (.0006, 0, -.012)); m.add(g, rotx(.10), (x+.011, .080, h-.018))
    return m
def suitcase2(): return suitcase('hide_dark', 'leather_black', False, True, .58, .37, .17, (('cabin', -.13, .13, .17, -.05), ('hotel2', .12, .11, .14, .10), ('hotel3', -.02, .25, .13, .04)))
def suitcase3(): return suitcase('canvas', 'hide_tan', True, False, .66, .42, .20, (('initials3', 0, .30, .24, 0), ('notwanted', .04, .15, .18, .08)))
def suitcase_open():                                                    # lid back, packed in haste: shirts, a sleeve hanging out, hair brush, framed portrait, boots rolled in a towel
    m = Mesh(); q = r_(2); H, D = 'hide_tan', 'hide_dark'; l, w, h = .62, .42, .115                       # lower half on the floor, opening upwards; hinge at -x
    def tray(g, h):
        for lo, hi in (((-w/2, -l/2, 0), (w/2, l/2, .006)), ((-w/2, -l/2, 0), (-w/2+.007, l/2, h)), ((w/2-.007, -l/2, 0), (w/2, l/2, h)), ((-w/2, -l/2, 0), (w/2, -l/2+.007, h)), ((-w/2, l/2-.007, 0), (w/2, l/2, h))): rb(g, lo, hi, H, .0028)
        rb(g, (-w/2+.0068, -l/2+.0068, .006), (w/2-.0068, l/2-.0068, .0075), 'linen', .0005); g.tube([(-w/2+.003, -l/2+.003, h), (w/2-.003, -l/2+.003, h), (w/2-.003, l/2-.003, h), (-w/2+.003, l/2-.003, h)], .0036, D, 7, closed=True)
    tray(m, h); [(rb(m, (w/2-.0005, s*.135-.020, h-.030), (w/2+.0035, s*.135+.020, h-.002), B, .0012)) for s in (-1, 1)]; t = lin(0, PI, 21); m.tube([(w/2+.006+.030*np.sin(a)**.6, -.072*np.cos(a), h*.5-.004*np.sin(a)) for a in t], [.0050+.0045*np.sin(a)**2 for a in t], D, 10)
    c = A([-w/2, 0, h])
    G = Mesh(); tray(G, .060); LB.stick(G, (0, .05, 0), (0, 0, -1), .19, 'hotel2', .1)
    th = 1.86; ex = A([np.cos(th), 0, np.sin(th)]); ez = A([np.sin(th), 0, -np.cos(th)])                       # lid: its own x runs up the opened lid, its z (opening) faces +x and a little up
    M = np.stack([ex, A([0, -1., 0]), ez], 1); M[:, 1] = np.cross(M[:, 2], M[:, 0]); m.add(G, M, tuple(c-M@A([-w/2, 0, .060])))
    for s in (-1, 1): a = A([.04, s*(l/2-.004), h]); b = c+ex*.23+A([0, s*(l/2-.004), 0]); m.tube([a, (a+b)/2+A([0, 0, -.03]), b], .0030, D, 6); m.cyl(c+A([0, s*.18-.03, 0]), c+A([0, s*.18+.03, 0]), .0045, B, 12)
    z = .0085
    for k, (mt, y0, y1, x0, x1, t_) in enumerate((('linen', -.290, -.030, -.185, .020, .022), ('linen', -.285, -.035, -.180, .015, .020), ('petal_white', -.288, -.040, -.184, .018, .021))): folded(m, x0, x1, y0, y1, z+.0215*k, t_, mt, q)
    [folded(m, .030, .188, -.285, -.020, .0085+.030*k, .029, mt, q) for k, mt in enumerate(('wool_navy', 'wool_grey', 'wool_navy'))]; z1 = .0085+.0215*3
    g = Mesh(); rb(g, (-.045, -.012, 0), (.045, .012, .0035), 'linen', .0012); m.add(g, rotz(1.4), (-.085, -.160, z1+.0005)); sl(m, [(0, 0), (.0035, .0005), (.0035, .0018), (0, .0022)], 'bone', (-.088, -.160, z1+.004), 12, 10)
    u = lin(0, 1, 16); v = lin(-1, 1, 11); P = [(.06, .02, .112), (.13, .03, .128), (.20, .05, .132), (.232, .055, .110), (.240, .060, .060), (.250, .062, .020), (.290, .070, .006), (.335, .080, .005)]
    from scipy.interpolate import CubicSpline as CS; C = CS(lin(0, 1, len(P)), P)(u); m.grid([[(c_[0]+.004*np.sin(3*b+5*a), c_[1]+.052*b*(1-.15*a), c_[2]+.0065*(1-b*b)+.003*np.sin(6*b+9*a)) for b in v] for a, c_ in zip(u, C)], 'linen', flip=True); m.grid([[(c_[0]+.004*np.sin(3*b+5*a), c_[1]+.052*b*(1-.15*a), c_[2]-.002+.003*np.sin(6*b+9*a)*abs(b)) for b in v] for a, c_ in zip(u, C)], 'linen')
    cushion(m, (-.19, .02, .008), (.03, .285, .088), 'blanket_red', .030)
    for s in (-1, 1): g = Mesh(); u_ = lin(0, 1, 15); g.tube([(0, -.10+.20*a, .030-.006*a) for a in u_], [.026*(1-(2*abs(a-.5))**5*.55)*(.92 if .3 < a < .45 else 1) for a in u_], 'leather_black', 14); m.add(g, rotz(.12*s), (-.085+s*.034, .150, .070))
    g = Mesh(); u_ = lin(-1, 1, 13); g.tube([(0, .055*a, .006) for a in u_], [.0190*(1-a**4*.8)*.9+.002 for a in u_], 'silver', 16); m.add(g, np.diag([1, 1, .42]), (.105, -.19, .101)); rb(m, (.095, -.135, .099), (.115, -.030, .108), 'silver', .004)
    g = Mesh(); border(g, .10, .13, [(0, 0), (0, .006), (.003, .009), (.010, .008), (.013, .004)], 'silver'); g.quad((.0042, -.038, -.053), (.0042, .038, -.053), (.0042, .038, .053), (.0042, -.038, .053), 'paper'); g.quad((0, .05, -.065), (0, -.05, -.065), (0, -.05, .065), (0, .05, .065), 'velvet_green'); m.add(g, rotz(.5)@roty(-PI/2), (.105, .165, .098)); cushion(m, (.040, .035, .008), (.192, .285, .096), 'wool_green', .025); return m
def pile(items, d=1.12, sd=1, col=()):                                  # heap of given pieces: (builder, x, y, z, yaw, roll)
    m = Mesh(); [m.add(f(), rotz(a)@(roty(b) if b else np.eye(3)), (x, y, z)) for f, x, y, z, a, b in items]; m.col = list(col); return m
def luggage_pile():                                                     # waiting to be carried below: trunks at the wall, cases flat on top, bags and bundles before them
    from cargo import trunk, crate; from cabinet import hatbox, carpetbag, sea_chest; from smalls import bundle; import cargo as C
    return pile([(F(trunk, 2, C.S3), -.27, -.55, 0, .02, 0), (F(trunk, 0, C.S1), -.27, .47, 0, -.03, 0), (suitcase, -.03, -.62, .700, .05, -PI/2), (suitcase2, -.06, .50, .660, -.12, -PI/2), (F(hatbox, 1), -.28, -.02, .560, .4, 0), (F(hatbox, 2), -.27, .55, .755, 1.1, 0), (suitcase3, .16, -.58, 0, .06, 0), (F(carpetbag, 1), .19, .10, 0, -.15, 0), (F(bundle, 1), .27, .66, 0, .5, 0), (suitcase2, .38, -.42, 0, -.20, 0)], col=[(-.55, -1.06, 0, .03, .97, .60), (-.50, -.95, .55, .0, .82, .85), (.03, -.92, 0, .30, -.25, .40), (.03, -.18, 0, .36, .38, .34), (.05, .38, 0, .50, .95, .30), (.27, -.72, 0, .48, -.12, .36)])
def luggage_pile2():
    from cargo import trunk; from cabinet import hatbox, carpetbag, sea_chest; from smalls import bundle; import cargo as C
    return pile([(F(trunk, 1, C.S2), -.26, -.28, 0, -.02, 0), (F(hatbox, 3), -.28, .44, 0, 0, 0), (F(hatbox, 1), -.27, .45, .236, .5, 0), (F(hatbox, 2), -.28, .44, .472, 1.3, 0), (F(sea_chest, 2), -.25, -.27, .562, .05, 0), (F(bundle, 0), -.24, -.30, .975, .3, 0), (suitcase, .14, -.40, 0, .04, 0), (F(bundle, 2), .24, .30, 0, 1.2, 0), (F(carpetbag, 2), .33, -.22, 0, .25, 0)], col=[(-.55, -.78, 0, .03, .24, .58), (-.50, -.74, .55, 0, .20, .97), (-.50, .24, 0, -.05, .66, .72), (.03, -.73, 0, .25, -.07, .40), (.02, .05, 0, .50, .55, .30), (.25, -.48, 0, .49, .04, .32)])
def rug(l=1.9, w=1.0, mat='carpet_blue', edge='velvet_red'):                               # knotted bedside rug: field, guard stripes and border, bound sides, knotted fringe
    m = Mesh(); q = r_(int(l*100)); u, v = lin(-l/2, l/2, 41), lin(-w/2, w/2, 25); f = lambda x, y: .0095+.0010*np.sin(3.1*x+1.7*y)*np.cos(4.3*y)
    def field(a, b, mt, o): U, V = lin(-l/2+a, l/2-a, 41), lin(-w/2+b, w/2-b, 25); m.grid([[(x, y, f(x, y)+o) for y in V] for x in U], mt, flip=True)
    field(0, 0, edge, 0); field(.085, .085, 'hide_tan', .0006); field(.095, .095, mat, .0012); field(.150, .150, 'hide_tan', .0018); field(.157, .157, edge, .0022); field(.170, .170, mat, .0028)
    [m.tube([(x, s*w/2, .0055+.0008*np.sin(9*x)) for x in u], .0052, edge, 7) for s in (-1, 1)]
    for s in (-1, 1):
        m.tube([(s*l/2, y, .0055) for y in v], .0050, 'linen', 6)
        for y in np.arange(-w/2+.008, w/2-.004, .0135): a = q.uniform(-.008, .008, 2); m.tube([(s*(l/2+.002), y, .0060), (s*(l/2+.014), y+a[0]*.2, .0050), (s*(l/2+.030), y+a[0]*.6, .0035), (s*(l/2+.050), y+a[0]+a[1]*.5, .0026)], [.0018, .0030, .0022, .0034], 'linen', 5)
    return m
# ---- halls, offices, steerage
def lift_gate():                                                        # electric lift: carved oak surround with pilasters, half-round floor dial, folding brass gate, lit cage with mirror and seat behind it
    m = Mesh(); w, h, O = .62, 2.1, 'oak'; rb(m, (0, -w, 0), (.010, w, h), W, .003); rb(m, (.008, -w+.05, .92), (.016, w-.05, 1.86), 'mirror', .004); border(m, 2*w-.06, .98, [(0, .008), (0, .020), (.010, .026), (.024, .024), (.030, .016)], W, None, (0, 0, 1.39)); rb(m, (.008, -w+.05, .46), (.046, w-.05, .52), 'velvet_green', .010); [rb(m, (.008, -w+.06+k*.285, .10), (.018, -w+.06+k*.285+.255, .42), W, .005) for k in range(4)]
    for s in (-1, 1):
        y = s*(w+.07); rb(m, (0, y-.070, 0), (.118, y+.070, .16), O, .010); rb(m, (0, y-.060, .16), (.104, y+.060, h-.10), O, .008); [m.cyl((.104, y+d, .22), (.104, y+d, h-.20), .0062, O, 12) for d in (-.040, -.024, -.008, .008, .024, .040)]; rb(m, (0, y-.066, h-.15), (.112, y+.066, h-.13), O, .006); rb(m, (0, y-.074, h-.06), (.124, y+.074, h-.02), O, .010); xl(m, [(.030, 0), (.034, .006), (.026, .012), (.018, .010), (.012, .018), (0, .020)], O, (.102, y, h-.095), 28, 24)
    rb(m, (0, -w-.145, h-.02), (.118, w+.145, h+.085), O, .008); rb(m, (0, -w-.155, h+.085), (.138, w+.155, h+.115), O, .012); c = A([.120, 0, h+.008]); t = lin(0, PI, 41)
    xl(m, [(.062, 0), (.064, .006), (.058, .012), (.054, .009)], B, c+A([0, 0, .028]), 48, 20); m.disc(c+A([.006, 0, .028]), .056, 'china', 40, 1, 0); [m.tube([c+A([.0070, .040*np.cos(a), .028+.040*np.sin(a)]), c+A([.0070, .050*np.cos(a), .028+.050*np.sin(a)])], .0012, E, 5) for a in lin(-.3, PI+.3, 7)]; m.tube([c+A([.009, 0, .028]), c+A([.009, .040*np.cos(2.1), .028+.040*np.sin(2.1)])], [.0035, .0010], E, 7)
    Y = lin(-w+.025, w-.025, 15); x = .075; dy = Y[1]-Y[0]
    for y in Y: rb(m, (x-.0045, y-.0060, .030), (x+.0045, y+.0060, h-.045), B, .0020)
    for z in np.arange(.14, h-.28, .30):
        for e, o in ((1, .0075), (-1, .0115)):
            for i in range(14): a, b = A([x+o, Y[i], z+(0 if e > 0 else .24)]), A([x+o, Y[i+1], z+(.24 if e > 0 else 0)]); n = A([0, -(b-a)[2], (b-a)[1]]); n = n/np.linalg.norm(n)*.0055; plate(m, [a-n, b-n, b+n, a+n], .0022, B)
        [m.add(M1(lambda g: g.lathe([(.0052, 0), (.0046, .0022), (0, .0036)], B, n=9)), UP, (x+.0126, y, z+q)) for y in Y for q in (0, .24)]; [m.add(M1(lambda g: g.lathe([(.0045, 0), (.0040, .0020), (0, .0032)], B, n=8)), UP, (x+.0126, y+dy/2, z+.12)) for y in Y[:-1]]
    rb(m, (.050, -w, 0), (.104, w, .012), B, .003); [rb(m, (xx-.004, -w, .012), (xx+.004, w, .026), B, .0015) for xx in (.062, .088)]; rb(m, (.055, -w, h-.045), (.098, w, h-.020), B, .004); rb(m, (x-.008, w-.055, .98), (x+.020, w-.020, 1.20), B, .004); m.tube([(x+.018, w-.038, 1.02), (x+.048, w-.038, 1.03), (x+.048, w-.038, 1.15), (x+.018, w-.038, 1.16)], [.006, .007, .007, .006], B, 12)
    y = w+.07; rb(m, (.108, y-.034, 1.04), (.116, y+.034, 1.24), B, .003); [xl(m, [(.0150, 0), (.0160, .003), (.0120, .005), (.0110, .004), (.0105, .009), (0, .010)], mt, (.116, y, z), 22, 16) for z, mt in ((1.18, 'china'), (1.10, E))]; [screw(m, (.116, y+a, z), UP, .0035) for a in (-.026, .026) for z in (1.05, 1.23)]; return m
def bostwick(w=.62, h=2.0, n=8):                                        # collapsible steel lattice gate between steerage and the rest: channel pickets, flat bars riveted at each crossing, rollers, padlocked hasp
    m = Mesh(); Y = lin(-w/2+.03, w/2-.03, n); D = 'steel_dark'; dy = Y[1]-Y[0]
    for y in Y: rb(m, (.030, y-.0085, .040), (.0325, y+.0085, h-.045), D, .0008); [rb(m, (.030, min(y+s*.0085, y+s*.0062), .040), (.046, max(y+s*.0085, y+s*.0062), h-.045), D, .0008) for s in (-1, 1)]
    for z in np.arange(.14, h-.40, .29):
        for e, o in ((1, .0485), (-1, .0530)):
            for i in range(n-1): a, b = A([o, Y[i], z+(0 if e > 0 else .25)]), A([o, Y[i+1], z+(.25 if e > 0 else 0)]); q = A([0, -(b-a)[2], (b-a)[1]]); q = q/np.linalg.norm(q)*.0075; plate(m, [a-q, b-q, b+q, a+q], .0032, S)
        [m.add(M1(lambda g: g.lathe([(.0068, 0), (.0060, .0030), (0, .0048)], D, n=9)), UP, (.0545, y, z+v)) for y in Y for v in (0, .25)]; [m.add(M1(lambda g: g.lathe([(.0060, 0), (.0052, .0026), (0, .0042)], D, n=8)), UP, (.0545, y+dy/2, z+.125)) for y in Y[:-1]]
    for z0, z1 in ((0, .008), (h-.010, h)): rb(m, (.018, -w/2-.03, z0), (.074, w/2+.03, z1), D, .002); s = 1 if z0 == 0 else -1; [rb(m, (xx-.003, -w/2-.03, min(z1 if s > 0 else z0, (z1 if s > 0 else z0)+s*.026)), (xx+.003, w/2+.03, max(z1 if s > 0 else z0, (z1 if s > 0 else z0)+s*.026)), D, .001) for xx in (.021, .071)]
    [m.cyl((.046, y-.007, .022), (.046, y+.007, .022), .014, S, 16) for y in Y[::2]]; rb(m, (.054, -w/2+.006, h*.46), (.078, -w/2+.072, h*.46+.17), B, .005); m.tube([(.078, -w/2+.040, h*.49), (.104, -w/2+.040, h*.495), (.104, -w/2+.040, h*.575), (.078, -w/2+.040, h*.58)], .0062, B, 12); xl(m, [(.008, 0), (.008, .002), (0, .0026)], S, (.078, -w/2+.020, h*.535), 14, 8)
    k = (.082, -w/2+.022, h*.455); m.tube([(k[0], k[1]-.012, k[2]-.012), (k[0], k[1]-.012, k[2]+.008), (k[0], k[1], k[2]+.020), (k[0], k[1]+.012, k[2]+.008), (k[0], k[1]+.012, k[2]-.012)], .0034, S, 9); rb(m, (k[0]-.009, k[1]-.021, k[2]-.055), (k[0]+.009, k[1]+.021, k[2]-.010), B, .006); m.disc((k[0]+.0092, k[1], k[2]-.032), .0045, E, 12, 1, 0); m.col = [(.015, -w/2-.03, 0, .085, w/2+.03, h)]; return m
def key_board():                                                        # purser's keys: numbered hooks in six rows, keys with pierced bows and brass tallies, glazed cabinet standing open
    m = Mesh(); rb(m, (0, -.5, 0), (.018, .5, .75), W, .004); frame(m, (-.47, .03), (.47, .72), .030, .046, W); rb(m, (.017, -.47, .03), (.020, .47, .72), 'velvet_green', .0006); r = r_(13)
    for z in lin(.66, .10, 6):
        for y in lin(-.43, .43, 12):
            m.tube([(.019, y, z), (.036, y, z), (.041, y, z+.003), (.042, y, z+.009)], .0017, B, 7); rb(m, (.0200, y-.0125, z+.0135), (.0212, y+.0125, z+.0275), 'bone', .0004); [m.tube([(.0216, y+.004*e-.0016, z+.0165), (.0216, y+.004*e+.0016, z+.0245)], .0005, E, 4) for e in (-1, 0, 1)]
            if r.random() < .82:
                a = r.uniform(-.07, .07); g = Mesh(); big = r.random() < .2; l = .062 if big else .048; b = lin(0, 2*PI, 23)[:-1]; g.tube([(0, .0098*np.cos(t)*(1+.12*np.cos(2*t)), -.0085+.0088*np.sin(t)) for t in b], .0017, S if not big else B, 7, closed=True); g.tube([(0, 0, -.0170), (0, 0, -.022), (0, 0, -l)], [.0036, .0024, .0022], S if not big else B, 9); [g.lathe([(.0038, z_), (.0042, z_+.0012), (.0038, z_+.0024)], S, n=10) for z_ in (-.021, -.025)]; rb(g, (-.0010, .0010, -l+.001), (.0010, .0125, -l+.0060), S, .0003); rb(g, (-.0010, .0010, -l+.0080), (.0010, .0105, -l+.0130), S, .0003)
                if r.random() < .75: ringt(g, (.0022, .004, -.0205), .0052, .0006, B, 15, 0); g.add(M1(lambda u: u.lathe([(0, 0), (.0110, 0), (.0110, .0014), (.0095, .0018), (0, .0018)], B, n=20)), UP, (.0026, .0060, -.0350))
                m.add(g, rotx(a), (.0385, y, z-.0010))
    return m
def water_cask():                                                       # scuttle butt of the crew and steerage: staved oak cask on its cradle, brass tap with wooden key, tin mugs on hooks, drip pail
    m = Mesh(); O = 'oak'; R = lambda v: .212+.058*(1-(v/.36)**2); g = Mesh(); n = 20
    for k in range(n):
        a0, a1 = 2*PI*k/n+.008, 2*PI*(k+1)/n-.008; t = lin(a0, a1, 4); g.grid([[(R(v)*np.cos(a), R(v)*np.sin(a), v) for a in t] for v in lin(-.36, .36, 13)], O, U=[[(v*1.5, k*.37+(a-a0)*.25) for a in t] for v in lin(-.36, .36, 13)]); [g.quads([[(R(.36)*np.cos(a), R(.36)*np.sin(a), e*.36) for a in (a0, a1)]+[((R(.36)-.020)*np.cos(a), (R(.36)-.020)*np.sin(a), e*.36) for a in (a1, a0)]], O) if e > 0 else g.quads([([(R(.36)*np.cos(a), R(.36)*np.sin(a), e*.36) for a in (a0, a1)]+[((R(.36)-.020)*np.cos(a), (R(.36)-.020)*np.sin(a), e*.36) for a in (a1, a0)])[::-1]], O) for e in (-1, 1)]
    sl(g, [(R(v)-.0035, v) for v in lin(-.355, .355, 9)], E, n=40, k=12)
    for e in (-1, 1): g.disc((0, 0, e*.334), .2035, O, 40, e)
    for z, hw in ((-.325, .022), (-.215, .018), (-.115, .016), (.115, .016), (.215, .018), (.325, .022)): g.lathe([(R(z-hw)+.0005, z-hw), (R(z-hw)+.0035, z-hw+.001), (R(z+hw)+.0035, z+hw-.001), (R(z+hw)+.0005, z+hw)], K, n=48); g.add(M1(lambda u: u.lathe([(.006, 0), (.004, .003), (0, .004)], K, n=8)), rotz(.6)@roty(PI/2), ((R(z)+.0030)*np.cos(.6), (R(z)+.0030)*np.sin(.6), z))
    c = (0, 0, .985); m.add(g, UP, c); m.add(M1(lambda u: sl(u, [(.026, 0), (.024, .018), (0, .020)], 'pine', n=18, k=12)), None, (0, 0, .985+R(0)-.006))
    for x in (-.22, .22):
        for s in (-1, 1): board(m, (x-.028, s*.245-.028, 0), (x+.028, s*.245+.028, .70), 'pine', 2); m.tube([(x, s*.245, .16), (x, s*.02, .58)], .016, 'pine', 4)
        board(m, (x-.032, -.300, .70), (x+.032, .300, .775), 'pine', 1); [plate(m, [(x, s*.14, .773), (x, s*.275, .773), (x, s*.245, .880)], .060, 'pine') for s in (-1, 1)]
    [board(m, (-.25, s*.245-.014, .20), (.25, s*.245+.014, .27), 'pine', 0) for s in (-1, 1)]
    z = .835; xl(m, [(.022, 0), (.024, .006), (.016, .012), (.0135, .020), (.0135, .060), (.018, .066), (.018, .090), (.013, .096)], B, (.335, 0, z), 22, 40); m.tube([(.43, 0, z), (.452, 0, z-.004), (.462, 0, z-.022), (.462, 0, z-.045)], [.0135, .0125, .0115, .0125], B, 14); sl(m, [(.009, .010), (.011, .020), (.007, .030), (.007, .044)], B, (.413, 0, z), 16, 20); m.tube([(.413, -.032, z+.050), (.413, 0, z+.050), (.413, .032, z+.050)], [.0075, .0060, .0075], O, 12)
    board(m, (.252, -.27, .585), (.270, .27, .645), 'pine', 1)
    for y in (-.19, .19): m.tube([(.268, y, .625), (.300, y, .622), (.306, y, .640)], .0028, B, 7); q = (.318, y+.0, .520); sl(m, [(0, 0), (.036, 0), (.038, .003), (.039, .080), (.0405, .082), (.0385, .083), (.0365, .080), (.0355, .006), (0, .004)], 'galvan', q, 30, 40); m.tube([(q[0], y+.038, q[2]+.066), (q[0], y+.060, q[2]+.062), (q[0], y+.062, q[2]+.030), (q[0], y+.038, q[2]+.018)], .0032, 'galvan', 7)
    from wares import pail; g = Mesh(); pail(g, 'galvan'); m.add(g, None, (.43, 0, 0)); m.col = [(-.26, -.30, 0, .29, .30, 1.25), (.29, -.15, 0, .58, .15, .30)]; return m
def wheelchair():                                                       # invalid chair: large spoked wheels with hand rims, cane seat and back, scrolled oak arms, leg rest on slides, castor behind
    m = Mesh(); O = 'oak'; cx = -.05; from scipy.interpolate import CubicSpline as CS; sm = lambda P, n=26: CS(lin(0, 1, len(P)), P)(lin(0, 1, n))
    for s in (-1, 1):
        y = s*.290; ringt(m, (cx, y, .305), .292, .0125, 'car_tyre', 73, 1); ringt(m, (cx, y, .305), .274, .0095, O, 73, 1); ringt(m, (cx, y+s*.032, .305), .248, .0062, 'nickel', 61, 1); yl(m, [(0, -.045), (.022, -.044), (.030, -.030), (.022, -.016), (.022, .016), (.030, .024), (.020, .034), (.012, .040), (0, .042)], S, (cx, y, .305), 24, 40, s)
        for k, a in enumerate(np.arange(20)*PI/10): e = (-1)**k*.024; d = A([np.cos(a), 0, np.sin(a)]); m.tube([A([cx, y+e, .305])+d*.026, A([cx, y, .305])+d*.270], .0017, 'nickel', 5)
        for a in np.arange(5)*2*PI/5+.2: d = A([np.cos(a), 0, np.sin(a)]); m.tube([A([cx, y, .305])+d*.266, A([cx, y+s*.032, .305])+d*.248], .0028, 'nickel', 6)
        m.tube(sm([(-.385, s*.205, 1.145), (-.330, s*.210, 1.00), (-.255, s*.215, .80), (-.215, s*.215, .60), (-.205, s*.215, .42), (-.215, s*.215, .30)]), .0155, O, 14); sl(m, [(0, -.018), (.018, -.008), (.018, .008), (0, .018)], O, (-.390, s*.205, 1.155), 20, 16); m.tube(sm([(.285, s*.215, .30), (.285, s*.215, .46), (.275, s*.222, .58), (.262, s*.235, .690)]), .0150, O, 12); m.tube([(-.215, s*.215, .440), (.300, s*.215, .440)], .0160, O, 12)
        m.tube(sm([(-.245, s*.222, .735), (-.10, s*.245, .722), (.10, s*.250, .716), (.245, s*.243, .712), (.305, s*.236, .695), (.300, s*.234, .668), (.275, s*.236, .672)], 40), [.0125]*6+[.0165]*26+[.0140]*8, O, 14); [m.tube([(x_, s*.216, .452), (x_+.006, s*.236, .715)], [.0085, .0070], O, 10) for x_ in (-.11, -.01, .09, .19)]; [screw(m, (cx, s*.232, .305+q), rotx(-s*PI/2), .006) for q in (-.02, .02)]; rb(m, (cx-.035, min(s*.198, s*.236), .290), (cx+.035, max(s*.198, s*.236), .440), K, .006)
        m.tube(sm([(.285, s*.190, .445), (.400, s*.190, .395), (.490, s*.188, .290), (.545, s*.186, .170), (.580, s*.184, .130)]), .0120, O, 12)
        ringt(m, (-.40, s*.11, .072), .062, .010, 'car_tyre', 33, 1); m.cyl((-.40, s*.11-.012, .072), (-.40, s*.11+.012, .072), .054, O, 24); [m.tube([(-.40, s*.11+e*.018, .072), (-.385, s*.11+e*.016, .150), (-.370, s*.11, .170)], .0050, K, 8) for e in (-1, 1)]; m.tube([(-.370, s*.11, .165), (-.300, s*.14, .240), (-.212, s*.205, .325)], .0100, K, 10)
    m.cyl((cx, -.31, .305), (cx, .31, .305), .0095, S, 14); [m.cyl((x_, -.215, z_), (x_, .215, z_), .0115, O, 12) for x_, z_ in ((.285, .36), (-.208, .36), (-.352, 1.06), (-.245, .775))]; m.tube([(-.385, -.205, 1.100), (-.440, -.15, 1.105), (-.450, 0, 1.106), (-.440, .15, 1.105), (-.385, .205, 1.100)], [.010, .0135, .0135, .0135, .010], O, 12)
    def caned(P, f):                                                    # woven cane panel between four corners
        P = A(P, float); at = lambda a, b: (P[0]*(1-a)+P[1]*a)*(1-b)+(P[3]*(1-a)+P[2]*a)*b; g = [[at(a, b) for b in lin(0, 1, 9)] for a in lin(0, 1, 9)]; m.grid(g, 'wicker'); m.grid(g, 'wicker', flip=True); n_ = norm(np.cross(P[1]-P[0], P[3]-P[0]))*f; [m.tube([at(a, b)+n_*.0016 for b in (0, .5, 1)], .0013, 'wicker', 4) for a in lin(.02, .98, 24)]; [m.tube([at(a, b)+n_*.0026 for a in (0, .5, 1)], .0013, 'wicker', 4) for b in lin(.02, .98, 24)]
    caned([(-.190, -.200, .448), (.285, -.200, .452), (.285, .200, .452), (-.190, .200, .448)], 1); caned([(-.248, -.200, .790), (-.248, .200, .790), (-.348, .200, 1.050), (-.348, -.200, 1.050)], 1); cushion(m, (-.185, -.195, .455), (.275, .195, .515), 'velvet_green', .022); [rb(m, (.395+.045*k, -.185, .372-.055*k-.012*k*k), (.432+.045*k, .185, .382-.055*k-.012*k*k), O, .004) for k in range(3)]; board(m, (.540, -.190, .125), (.690, .190, .140), O, 1); [rb(m, (.560+.05*k, -.15, .139), (.572+.05*k, .15, .142), B, .001) for k in range(3)]
    folded(m, -.13, .22, -.170, .170, .512, .044, 'blanket_red', r_(3)); m.col = [(-.25, -.30, .28, .31, .30, .52), (-.46, -.21, .5, -.23, .21, 1.16), (cx-.30, -.31, 0, cx+.30, .31, .6), (.31, -.19, .1, .69, .19, .4)]; return m
def lifebuoy():                                                         # cork ring in painted canvas: seam, four canvas cleats with the grab line seized through, ship's name and port
    m = Mesh(); a = lin(0, 2*PI, 121); R, b, t = .300, .070, .050; x0 = .052; g = Mesh(); G = [[(x0+t*np.sin(u), (R+b*np.cos(u)+.0008*np.sin(31*c))*np.cos(c), (R+b*np.cos(u)+.0008*np.sin(31*c))*np.sin(c)) for c in a] for u in lin(0, 2*PI, 33)]; g.grid(G, 'hull_white', closed=True); T, N = g.arrays()[:2]; o = ((T.mean(1)-A([x0, 0, 0])-norm(T.mean(1)*[0, 1, 1])*R)*N.mean(1)).sum(1).mean(); m.grid(G, 'hull_white', closed=True, flip=bool(o < 0))
    LB.drape(m, (x0, 0, R), (1, 0, 0), .285, 'titanic', k=(25, 9), eps=.0022); LB.drape(m, (x0, 0, -R), (1, 0, 0), .285, 'liverpool', k=(25, 9), eps=.0022)
    for c in np.arange(4)*PI/2+PI/4:
        M = rotx(c); h = Mesh(); u = lin(0, 2*PI, 33); w = .030; h.grid([[(x0+(t+.0025)*np.sin(v), R+(b+.0025)*np.cos(v), q) for v in u] for q in lin(-w, w, 7)], 'canvas', closed=False); T, N = h.arrays()[:2]; o = ((T.mean(1)-A([x0, R, 0]))*N.mean(1)).sum(1).mean(); h = Mesh(); h.grid([[(x0+(t+.0025)*np.sin(v), R+(b+.0025)*np.cos(v), q) for v in u] for q in lin(-w, w, 7)], 'canvas', flip=bool(o < 0)); [h.tube([(x0+(t+.0025)*np.sin(v), R+(b+.0025)*np.cos(v), q) for v in u[:-1]], .0022, 'canvas', 6, closed=True) for q in (-w, w)]; [h.tube([(x0+(t+.006)*np.sin(v), R+(b+.006)*np.cos(v), q) for v in u[:-1]], .0030, 'rope', 6, closed=True) for q in (-.006, 0, .006)]; m.add(h, M, (0, 0, 0))
    u = lin(0, 2*PI, 193)[:-1]; L = [R+b+.006+.020*abs(np.sin(2*(c-PI/4)))**1.5*(1+.25*np.sin(c)) for c in u]; [m.tube([(x0+.0035*np.cos(90*c+p), (l+.0035*np.sin(90*c+p))*np.cos(c), (l+.0035*np.sin(90*c+p))*np.sin(c)) for c, l in zip(lin(0, 2*PI, 577)[:-1], np.interp(lin(0, 2*PI, 577)[:-1], u, L))], .0036, 'rope', 6, closed=True) for p in (0, PI)]; return m
LIB = {f'pic{i}': (F(picture, i, *((.45, .59, 'oak') if i in (10, 11) else (.50, .38, 'oak') if i == 15 else (.62, .82) if i in SG.TALL else (1.5, .62, 'oak') if i in SG.WIDE else (1.0, .76))), 0, 0, (.06, 1.52 if i in SG.WIDE else .52 if i in (10, 11, 15) else 1.02 if i not in SG.TALL else .64), 0) for i in range(22)}
LIB.update(dplate=(dplate, .55, .0003, (.25, .25), 1), suitcase=(suitcase, 12, .050, (.25, .66), 1), suitcase2=(suitcase2, 9, .036, (.25, .66), 1), suitcase3=(suitcase3, 11, .052, (.25, .70), 1), suitcase_open=(suitcase_open, 7, .020, (.62, .66), 1), rug=(rug, 0, 0, (2.0, 1.0), 0), rug2=(F(rug, 1.9, 1.0, 'carpet_green', 'hide_dark'), 0, 0, (2.0, 1.0), 0), rug3=(F(rug, 1.9, 1.0, 'carpet_red', 'wool_navy'), 0, 0, (2.0, 1.0), 0), lifebuoy=(lifebuoy, 2.5, .03, (.12, .8), 0), chess=(chess, .9, .001, (.36, .36), 1),
    cake_stand=(cake_stand, 1.4, .002, (.28, .28), 1), candelabrum=(candelabrum, 1.6, .0012, (.28, .28), 1), cloche=(cloche, 1.8, .003, (.33, .47), 1), sewing=(sewing, .5, .002, (.3, .26), 1), lift_gate=(lift_gate, 0, 0, (.16, 1.55), 0), bostwick=(bostwick, 0, 0, (.12, .7), 1), key_board=(key_board, 0, 0, (.07, 1.02), 0), water_cask=(water_cask, 0, 0, (.8, .62), 1), wheelchair=(wheelchair, 15, .03, (1.1, .72), 1), luggage_pile=(luggage_pile, 0, 0, (1.14, 2.2), 1), luggage_pile2=(luggage_pile2, 0, 0, (1.12, 1.66), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    import time
    for k, v in LIB.items(): t = time.time(); m = v[0](); T = m.arrays()[0]; assert np.isfinite(T).all(), k; print(f'{k:15s}{len(T):7d} tris lo {T.reshape(-1, 3).min(0).round(3)} hi {T.reshape(-1, 3).max(0).round(3)} foot {v[3]} {time.time()-t:.1f} s')
