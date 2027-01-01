"""Gangway doors in the ship's side, by which passengers and mails came aboard: double plate doors shut with dogs and strongbacks; in the first-class reception room behind a wrought-iron gate.
Origin on the floor at the lining, back towards -x. PLACES: deck and wanted distance from amidships, both sides; each pair stands midway between two ports. Number and place follow the halls of the plan, not a survey of the real doors."""
import numpy as np
from meshlib import *
from props import rb
from smalls import sl, M1
PI = np.pi; lin = np.linspace
PLACES = [('D', 40.5), ('E', 79.), ('E', -69.)]; WD, HT = 1.72, 2.02
def spot(r, x, ports):                                                 # middle of the gap between ports that lies nearest
    X = sorted(p[0] for p in ports(r)); M_ = [(a+b)/2 for a, b in zip(X, X[1:]) if b-a > WD+.45]; return min(M_, key=lambda m: abs(m-x)) if M_ else None
def dog(m, y, z, a, mat='steel_grey'):                                 # swivel clamp: boss, screw, wedge arm
    m.cyl((.03, y, z), (.075, y, z), .030, mat, 16); m.cyl((.075, y, z), (.115, y, z), .013, 'steel', 10); c, s = np.cos(a), np.sin(a); m.tube([(.088, y-.035*c, z-.035*s), (.092, y+.05*c, z+.05*s), (.108, y+.15*c, z+.15*s)], [.017, .015, .010], mat, 10); m.lathe([(0, -.014), (.014, -.008), (.016, 0), (.014, .008), (0, .014)], mat, (.108, y+.155*c, z+.155*s), 12)
def doors(first=False):
    m = Mesh(); F = 'panel_white' if first else 'steel_white'; w, h = WD/2, HT; B = 'brass' if first else 'steel_grey'
    for s in (-1, 1): rb(m, (-.01, min(s*w, s*(w+.11)), 0), (.085, max(s*w, s*(w+.11)), h+.11), F, .008)
    rb(m, (-.01, -w-.13, h), (.095, w+.13, h+.12), F, .010); rb(m, (-.01, -w, 0), (.11, w, .10), 'steel_grey', .006); m.box((.0, -w, .100), (.112, w, .104), 'floor_steel')
    if first: rb(m, (-.01, -w-.17, h+.12), (.125, w+.17, h+.155), F, .010)
    for s in (-1, 1):
        y0, y1 = sorted((s*.004, s*(w-.006))); rb(m, (-.01, y0, .11), (.022, y1, h-.008), F, .003)                                       # leaf
        for z in (.36, 1.02, 1.70): rb(m, (.020, y0+.03, z-.035), (.030, y1-.03, z+.035), F, .002); rb(m, (.028, y0+.03, z+.022), (.066, y1-.03, z+.032), F, .002)      # angle bars
        for y in (y0+.02, y1-.02): [m.add(M1(lambda g: g.lathe([(.011, 0), (.009, .005), (0, .008)], F, n=8)), roty(PI/2), (.022, y, z)) for z in np.arange(.17, h-.04, .105)]
        for z in (.30, 1.10, 1.86): m.cyl((.060, s*(w-.004), z-.075), (.060, s*(w-.004), z+.075), .017, B, 14); rb(m, (.024, *sorted((s*(w-.30), s*(w-.010)))[:1], z-.026), (.036, max(s*(w-.30), s*(w-.010)), z+.026), B, .003); [m.cyl((.036, s*(w-q), z), (.042, s*(w-q), z), .010, B, 8) for q in (.07, .16, .25)]
        for z in (.66, 1.38, 1.90): dog(m, s*(w+.055), z, PI if s > 0 else 0, B)
        for z in (.52, 1.52): m.tube([(.03, s*.62, z-.05), (.10, s*.62, z-.05), (.125, s*.62, z-.02), (.125, s*.62, z+.04)], .012, 'steel_grey', 8)      # hooks for the strongbacks
    m.box((.022, -.030, .12), (.030, .030, h-.02), F)
    for z in (.52, 1.52): rb(m, (.060, -.72, z-.035), (.112, .72, z+.055), 'oak', .006); [m.box((.058, y-.02, z-.037), (.114, y+.02, z+.057), 'iron') for y in (-.66, .66)]
    rb(m, (.030, -.13, 1.25), (.036, .13, 1.33), 'brass', .002); [m.cyl((.036, s*.11, 1.29), (.039, s*.11, 1.29), .006, 'brass', 8) for s in (-1, 1)]; m.col = [(-.01, -w-.13, 0, .12, w+.13, h+.12)]; return m
def gate():                                                            # two leaves of wrought iron: square bars, scrolls, rosettes, pointed tops between posts with finials
    m = Mesh(); K = 'iron'; G_ = 'gilt'; w, h = WD/2+.06, 2.06; x = 0.
    for s in (-1, 1):
        rb(m, (x-.022, s*w-.022, 0), (x+.022, s*w+.022, h+.06), K, .004); sl(m, [(0, h+.06), (.030, h+.062), (.030, h+.074), (.012, h+.082), (.026, h+.105), (.030, h+.125), (.018, h+.150), (.006, h+.168), (0, h+.180)], G_, (x, s*w, 0), 18, 16)
        a, b = sorted((s*.012, s*(w-.03))); arch = lambda y: h-.16+.14*np.cos((abs(y)/w)*PI/2)
        for y in (a, b): m.box((x-.013, y-.011, .05), (x+.013, y+.011, float(arch(y))), K)
        for z in (.07, .52, 1.02, 1.56): m.box((x-.013, a, z-.010), (x+.013, b, z+.010), K)
        yy = lin(a, b, 12); m.tube([(x, y, float(arch(y))) for y in yy], .013, K, 8)
        Y = lin(a, b, 8)[1:-1]
        for y in Y:
            t = float(arch(y)); m.box((x-.007, y-.007, .07), (x+.007, y+.007, t+.02), K); sl(m, [(0, t+.02), (.013, t+.03), (.017, t+.050), (.008, t+.085), (0, t+.120)], G_, (x, y, 0), 12, 10)
        c = (a+b)/2
        for zc, e in ((.295, 1), (1.29, 1), (.77, -1)):                # pairs of scrolls about a rosette
            for q in (-1, 1):
                for v in (-1, 1):
                    t = lin(0, 2.6*PI, 40); r = .088*(1-t/(3.1*PI)); m.tube([(x+.010*e, c+q*(.118-np.cos(k)*rr), zc+v*(.118-np.sin(k)*rr*e)) for k, rr in zip(t, r)], .0055, K, 7)
            m.add(M1(lambda g: sl(g, [(.036, -.002), (.036, .004), (.022, .012), (.024, .018), (.010, .026), (0, .028)], G_, n=16, k=12)), roty(PI/2), (x+.012, c, zc))
        for z in (.30, 1.75): m.cyl((x, s*(w-.022), z-.05), (x, s*(w-.022), z+.05), .016, K, 12)
    rb(m, (x+.010, -.075, 1.00), (x+.034, .055, 1.12), K, .004); m.lathe([(0, 0), (.018, .002), (.022, .018), (.014, .032), (0, .036)], 'brass', (x+.034+.0, -.03, 1.06), 16) if 0 else m.add(M1(lambda g: sl(g, [(.010, 0), (.010, .020), (.022, .030), (.024, .044), (.012, .056), (0, .058)], 'brass', n=18, k=16)), roty(PI/2), (x+.034, -.03, 1.06)); m.col = [(x-.03, -w-.03, 0, x+.04, w+.03, h)]; return m
LIB = dict(shell_door=(doors, 0, 0, (.14, 2.0), 1), shell_door1=(lambda: doors(True), 0, 0, (.14, 2.06), 1), entry_gate=(gate, 0, 0, (.10, 1.9), 1))
if __name__ == '__main__': __import__('props').write(LIB)
