"""What fills the working side of the ship and the steerage: valves, junction boxes, trunks, racks, barrows, crates and the luggage of emigrants.
Wall pieces have their back at x = 0 and face +x; ceiling pieces hang down from z = 0 and run along y."""
import numpy as np
from meshlib import *
from props import rb
from smalls import sl, M1
from fittings import ringt
from stores import board
from deckgear import rope
PI = np.pi; lin = np.linspace; r_ = np.random.default_rng; X = roty(PI/2); F = lambda f, *a, **k: (lambda: f(*a, **k)); SW = 'steel_white'
def turned(m, c, prof, mat, n=20, k=20): m.add(M1(lambda g: sl(g, prof, mat, n=n, k=k)), X, c)
def handwheel(m, c, r, mat='paint_red', axis=0, spokes=5):             # cast rim, curved spokes, nut
    g = Mesh(); ringt(g, (0, 0, 0), r, r*.095, mat, 41); sl(g, [(.0, -.014), (r*.22, -.012), (r*.24, 0), (r*.20, .012), (0, .016)], mat, n=18, k=14); [g.tube([(r*.18*np.cos(a), r*.18*np.sin(a), 0), (r*.6*np.cos(a+.12), r*.6*np.sin(a+.12), -.006), (r*np.cos(a), r*np.sin(a), 0)], r*.055, mat, 8) for a in np.arange(spokes)*2*PI/spokes]; g.lathe([(.011, .014), (.011, .026), (0, .028)], 'brass', n=6); m.add(g, X if axis == 0 else np.eye(3) if axis == 2 else rotx(-PI/2), c)
def flange(m, c, r, mat, axis=2, bolts=6, t=.014):                    # pair of bolted flanges round a pipe of radius r
    g = Mesh(); g.lathe([(r, -t), (r*1.62, -t), (r*1.62, -.001), (r*1.58, 0), (r*1.62, .001), (r*1.62, t), (r, t)], mat, n=28); [g.lathe([(0, -t-.010), (r*.17, -t-.008), (r*.17, t+.008), (0, t+.010)], 'steel', (r*1.34*np.cos(a), r*1.34*np.sin(a), 0), 6) for a in np.arange(bolts)*2*PI/bolts+.3]; m.add(g, np.eye(3) if axis == 2 else X if axis == 0 else rotx(-PI/2), c)
def valve_wall(sd=1):                                                  # three risers with stop valves and engraved tallies
    m = Mesh(); q = r_(sd); C = (('steel_white', .030), ('paint_red', .024), ('copper', .019))
    for i, (c, r) in enumerate(C if sd % 2 else C[::-1]):
        y = -.19+i*.19; x = .075; z = (.92, 1.12, .80)[(i+sd) % 3]; m.cyl((x, y, 0), (x, y, 2.10), r, c, 16); flange(m, (x, y, .25+.06*i), r, c); flange(m, (x, y, 1.72-.07*i), r, c); [(m.tube([(0, y-.05, k), (x, y-r-.006, k), (x+r+.006, y, k), (x, y+r+.006, k), (0, y+.05, k)], .006, 'iron', 6)) for k in (.48, 1.95)]
        sl(m, [(r, z-.10), (r*1.5, z-.09), (r*1.5, z-.07), (r*1.9, z-.04), (r*2.1, z), (r*1.9, z+.04), (r*1.5, z+.07), (r*1.5, z+.09), (r, z+.10)], c if c != 'copper' else 'brass', (x, y, 0), 24, 30); m.cyl((x, y, z), (x+.115, y, z), r*.9, c if c != 'copper' else 'brass', 16); m.cyl((x+.11, y, z), (x+.165, y, z), .009, 'steel', 10); handwheel(m, (x+.165, y, z), .068, ('paint_red', 'enamel_green', 'black')[(i+sd) % 3]); m.add(M1(lambda g: rb(g, (0, -.030, -.014), (.003, .030, .014), 'brass', .001)), None, (x+r+.012, y, z+.17)); m.tube([(x+r+.012, y, z+.184), (x+r, y, z+.21)], .0012, 'steel', 4)
    return m
def junction(sd=1):                                                    # cast boxes with glands, cables up to the ceiling in clips
    m = Mesh(); q = r_(sd+9); B = [(0., .0, .15, .20)] if sd < 2 else [(-.14, .03, .13, .13), (.12, -.05, .17, .24)]; H = 2.3-1.35
    for y, z, w, h in B:
        rb(m, (0, y-w/2, z-h/2), (.058, y+w/2, z+h/2), 'steel_grey' if sd < 2 else SW, .010); rb(m, (.056, y-w/2+.010, z-h/2+.010), (.068, y+w/2-.010, z+h/2-.010), 'steel_grey' if sd < 2 else SW, .005); [turned(m, (.067, y+e*(w/2-.022), z+f*(h/2-.022)), [(.007, 0), (.007, .004), (0, .005)], 'brass', 6, 5) for e in (-1, 1) for f in (-1, 1)]
        n = 3 if w > .14 else 2
        for i in range(n): yy = y+(i-(n-1)/2)*.036; m.lathe([(.011, 0), (.011, .018), (.008, .024), (.006, .030)], 'brass', (.030, yy, z+h/2), 10); m.tube([(.030, yy, z+h/2+.02), (.022, yy, z+h/2+.10), (.016, yy, z+h/2+.20), (.016, yy, H)], .0062, 'cable', 7)
        [rb(m, (0, y-.065, k), (.026, y+.065, k+.018), 'galvan', .003) for k in np.arange(z+h/2+.25, H-.05, .30)]
    if sd > 1: m.tube([(.03, -.14, -.035), (.03, -.14, -.10), (.03, -.06, -.16), (.03, .05, -.19), (.03, .12, -.17)], .0062, 'cable', 7)
    return m
def trunk_v(h=2.0):                                                    # ventilating trunk down the bulkhead with an adjustable louvre
    m = Mesh(); w, d = .36, .20; rb(m, (0, -w/2, .62), (d, w/2, h), SW, .006)
    for z in (.62, 1.16, 1.70, h-.02): rb(m, (-.0, -w/2-.022, z-.018), (d+.022, w/2+.022, z+.018), SW, .003); [turned(m, (d+.018, y, z), [(.006, 0), (.006, .005), (0, .007)], SW, 6, 5) for y in lin(-w/2+.03, w/2-.03, 5)]
    rb(m, (0, -w/2+.02, .44), (d-.03, w/2-.02, .62), SW, .03); m.box((d-.001, -w/2+.05, .74), (d+.003, w/2-.05, 1.06), 'black'); [rb(m, a, b, SW, .003) for a, b in (((d, -w/2+.035, .725), (d+.014, w/2-.035, .745)), ((d, -w/2+.035, 1.055), (d+.014, w/2-.035, 1.075)), ((d, -w/2+.035, .745), (d+.014, -w/2+.052, 1.055)), ((d, w/2-.052, .745), (d+.014, w/2-.035, 1.055)))]
    for z in np.arange(.765, 1.05, .032): m.quads([[(d+.002, -w/2+.05, z+.026), (d+.013, -w/2+.05, z), (d+.013, w/2-.05, z), (d+.002, w/2-.05, z+.026)][::k] for k in (1, -1)], SW)
    m.tube([(d, w/2-.02, 1.28), (d+.03, w/2-.02, 1.28), (d+.035, w/2-.10, 1.30)], .007, 'brass', 8); m.lathe([(0, -.012), (.011, 0), (0, .012)], 'brass', (d+.036, w/2-.11, 1.302), 12); m.col = [(0, -w/2, .44, d, w/2, h)]; return m
def duct(l=2., w=.44, h=.24):                                          # sheet-iron duct under the deckhead: angle joints, hangers, mushroom outlets; runs along y
    m = Mesh(); g = SW; rb(m, (-w/2, -l/2, -h-.03), (w/2, l/2, -.03), g, .006)
    for y in (-l/2+.02, 0): rb(m, (-w/2-.026, y-.016, -h-.056), (w/2+.026, y+.016, -.004), g, .003); [m.lathe([(0, -.006), (.006, -.005), (.006, 0)], g, (x, y, -h-.056), 6) for x in lin(-w/2, w/2, 5)]
    for y in (-l/4, l/4): m.tube([(-w/2-.012, y, 0), (-w/2-.012, y, -h-.040), (w/2+.012, y, -h-.040), (w/2+.012, y, 0)], .006, 'iron', 6)
    g2 = Mesh(); sl(g2, [(.050, 0), (.052, .05), (.085, .065), (.088, .075), (.060, .088), (0, .092)], SW, n=28, k=24); m.add(g2, rotx(PI), (0, -l/4+.02, -h-.028)); return m
def duct_end(w=.44, h=.24): m = Mesh(); rb(m, (-w/2-.026, -.02, -h-.056), (w/2+.026, .012, -.004), SW, .004); m.box((-w/2+.04, .010, -h+.01), (w/2-.04, .014, -.07), 'black'); [m.box((-w/2+.04, .012, z), (w/2-.04, .020, z+.010), SW) for z in np.arange(-h+.02, -.07, .028)]; return m
def belt_rack():                                                       # open rack under the deckhead with cork life-belts laid in rows
    m = Mesh(); q = r_(2); w = 1.5; d = .34
    for z in (0, .30): [board(m, (.01+k*.085, -w/2, z), (.07+k*.085, w/2, z+.016), 'pine') for k in range(4)]
    for y in (-w/2+.02, 0, w/2-.02): rb(m, (0, y-.02, -.06), (.030, y+.02, .62), 'pine', .003); m.tube([(.03, y, -.05), (d, y, .005)], .009, 'iron', 7); m.cyl((d-.01, y, 0), (d-.01, y, .36), .008, 'iron', 8)
    m.tube([(d-.01, -w/2+.02, .36), (d-.01, w/2-.02, .36)], .008, 'iron', 8); m.tube([(d-.01, -w/2+.02, .10), (d-.01, w/2-.02, .10)], .008, 'iron', 8)
    for z in (.016, .316):
        y = -w/2+.13
        while y < w/2-.10:
            g = Mesh()
            for i in range(3):
                for s in (-1, 1): rb(g, (-.14+i*.095, min(s*.006, s*.062), 0), (-.055+i*.095, max(s*.006, s*.062), .20), 'canvas', .014)
            g.tube([(-.15, 0, .15), (.16, .0, .15)], .006, 'linen', 5); m.add(g, rotz(q.uniform(-.08, .08))@rotx(q.uniform(-.22, .22)), (.175, y, z+.006)); y += q.uniform(.135, .165)
    return m
def hand_truck(load=True, sd=1):                                       # porter's barrow leaning back, two cases strapped on
    m = Mesh(); W = 'oak'; I = 'iron'
    for s in (-1, 1): m.tube([(.06, s*.17, .17), (-.03, s*.17, .70), (-.14, s*.15, 1.18), (-.20, s*.15, 1.26)], .019, W, 10); m.cyl((.03, s*.205, .115), (.03, s*.245, .115), .115, I, 28); m.cyl((.03, s*.200, .115), (.03, s*.250, .115), .030, 'steel', 14); rb(m, (.05, s*.17-.014, .02), (.075, s*.17+.014, .30), I, .003)
    m.cyl((.03, -.22, .115), (.03, .22, .115), .012, 'steel', 10); rb(m, (.05, -.20, .012), (.27, .20, .024), I, .003); [rb(m, (np.interp(z, (.17, .70, 1.18), (.06, -.03, -.14))-.012, -.17, z-.02), (np.interp(z, (.17, .70, 1.18), (.06, -.03, -.14))+.012, .17, z+.02), W, .004) for z in (.34, .58, .84, 1.08)]
    if load:
        g = Mesh(); q = r_(sd); z = .026
        for w, h, c in ((.46, .34, 'pine'), (.40, .28, 'pine_old'), (.34, .20, 'pine')):
            dy = q.uniform(-.02, .02); [board(g, (.085, -w/2+dy, z+i*h/3+.002), (.345, w/2+dy, z+(i+1)*h/3-.002), c) for i in range(3)]; [rb(g, (.080, dy+s*(w/2-.03)-.022, z), (.350, dy+s*(w/2-.03)+.022, z+h), c, .003) for s in (-1, 1)]; z += h
        m.add(g, roty(-.14), (.0, 0, .0)); t = [(.33, .0), (.36, .0)]
    m.col = [(-.20, -.25, 0, .36, .25, .90)]; return m
def hamper(sd=1):                                                      # wicker travelling basket, lid on leather hinges, rope round it
    m = Mesh(); w, d, h = .74, .46, .44; C = 'wicker'; q = r_(sd)
    for k in range(13):
        z = .012+k*h/13; b = 1+.03*np.sin(PI*k/12); P = [(b*d/2*np.sign(np.cos(t))*abs(np.cos(t))**.35, b*w/2*np.sign(np.sin(t))*abs(np.sin(t))**.35, z+.012+.004*np.sin(22*t+PI*(k % 2))) for t in lin(0, 2*PI, 57)[:-1]]; m.tube(P, .0185, C, 6, closed=True)
    for k in range(6): z = h+.008+.010*k; b = 1.02-.012*k**1.6; P = [(b*d/2*np.sign(np.cos(t))*abs(np.cos(t))**.35, b*w/2*np.sign(np.sin(t))*abs(np.sin(t))**.35, z+.01) for t in lin(0, 2*PI, 57)[:-1]]; m.tube(P, .0165, C, 6, closed=True)
    rb(m, (-d*.40, -w*.42, h+.03), (d*.40, w*.42, h+.082), C, .018); [m.tube([(x, -w*.40, h+.083), (x, w*.40, h+.083)], .008, C, 6) for x in lin(-d*.36, d*.36, 9)]
    for s in (-1, 1): rb(m, (d/2-.002, s*.20-.016, h-.12), (d/2+.016, s*.20+.016, h+.06), 'leather_brown', .003); rb(m, (d/2+.012, s*.20-.020, h-.075), (d/2+.021, s*.20+.020, h-.040), 'brass', .002); a = lin(0, PI, 9); m.tube([(.07*np.cos(t), s*(w/2+.015+.035*np.sin(t)), h*.72) for t in a], .010, 'rope', 7)
    rb(m, (d/2+.008, -.07, .16), (d/2+.019, .07, .25), 'paper', .001); m.col = [(-d/2-.02, -w/2-.02, 0, d/2+.02, w/2+.02, h+.085)]; return m
def bedroll(sd=1):                                                     # straw mattress and blankets rolled and roped
    m = Mesh(); q = r_(sd); R = .155; l = .78; c = ('canvas_jute', 'blanket_red', 'blanket', 'wool_grey')[sd % 4]; t = lin(0, 5*PI, 76); r = lin(.03, R, 76)
    a = lin(0, 2*PI, 41); Y = lin(-l/2, l/2, 15); m.grid([[((R+.008*np.sin(5*v+y*9)+.006*np.cos(3*v)-.022*sum(np.exp(-((y-b)/.030)**2) for b in (-.24, .05, .27)))*np.cos(v), y, R*.94+max(-R*.92, (R+.008*np.sin(5*v+y*9)-.022*sum(np.exp(-((y-b)/.030)**2) for b in (-.24, .05, .27)))*np.sin(v))) for v in a] for y in Y], c, closed=True, flip=True)
    for s in (-1, 1): m.grid([[(k*R*.97*np.cos(v), s*(l/2-.002+.016*np.sin(k*16)*(k < .98)), R*.94+max(-R*.92, k*R*.97*np.sin(v))) for v in a] for k in lin(1, .02, 14)], 'canvas', closed=True, flip=s < 0)
    for y in (-.24, .05, .27): m.tube([((R-.012)*np.cos(v), y+.004*np.sin(3*v), R*.94+max(-R*.90, (R-.012)*np.sin(v))) for v in a[:-1]], .0065, 'rope', 6, closed=True)
    m.tube([(0, -.24, 2*R*.94-.006), (.01, -.10, 2*R+.050), (0, .05, 2*R*.94-.006)], .0070, 'rope', 7); m.col = [(-R, -l/2, 0, R, l/2, 2*R*.94)]; return m
def kitbag(sd=1):                                                      # seaman's canvas bag, half full, neck gathered by a cord
    m = Mesh(); q = r_(sd+4); n = 41; a = lin(0, 2*PI, n); P = [(.0, .0), (.13, .003), (.165, .03), (.175, .14), (.172, .30), (.160, .44), (.140, .54), (.075, .60), (.050, .625), (.070, .66), (.085, .70)]; f = q.uniform(0, 6, 4)
    G = [[(r*(1+.045*np.sin(2*t+f[0]+z*5)+.03*np.sin(5*t+f[1]-z*7)+(.10*np.sin(9*t+f[2]) if z > .52 else 0))*np.cos(t)+.05*z*z, r*(1+.045*np.sin(2*t+f[0]+z*5)+.03*np.sin(5*t+f[1]-z*7)+(.10*np.sin(9*t+f[2]) if z > .52 else 0))*np.sin(t), z) for t in a] for r, z in P]; c = ('canvas', 'canvas_jute')[sd % 2]; m.grid(G, c, closed=True); G = A(G[-3:]); m.grid((G-G.mean((0, 1)))*[.97, .97, 1]+G.mean((0, 1)), c, closed=True, flip=True)
    x0 = .05*.625**2; m.tube([(x0+.056*np.cos(t), .056*np.sin(t), .625) for t in a[:-1]], .006, 'rope', 6, closed=True); m.tube([(x0+.058, 0, .625), (x0+.14, .03, .52), (x0+.155, .05, .36)], .005, 'rope', 6); m.col = [(-.15, -.15, 0, .17, .15, .60)]; return m
def birdcage():                                                        # linnet in a wire cage, cloth half drawn over it
    m = Mesh(); rb(m, (-.12, -.16, 0), (.12, .16, .035), 'pine_old', .004); K = 'galvan'; a = lin(0, PI, 13); f = lambda y: .30
    for x in lin(-.11, .11, 8): m.tube([(x, -.15, .03), (x, -.15, .20)]+[(x, -.15*np.cos(t), .20+.11*np.sin(t)) for t in a[1:-1]]+[(x, .15, .20), (x, .15, .03)], .0014, K, 5)
    for y in lin(-.15, .15, 10): h = .20+.11*np.sqrt(max(0, 1-(y/.15)**2)); [m.tube([(s*.11, y, .03), (s*.11, y, h)], .0014, K, 5) for s in (-1, 1)]
    for z in (.11, .20): m.tube([(-.11, -.15, z), (.11, -.15, z), (.11, .15, z), (-.11, .15, z)], .0018, K, 5, closed=True)
    m.tube([(-.11, 0, .12), (.11, 0, .12)], .004, 'oak', 6); ringt(m, (0, 0, .335), .022, .0022, K, 21, 1); sl(m, [(0, .125), (.014, .130), (.020, .148), (.016, .166), (.012, .172), (.013, .182), (.009, .192), (0, .195)], 'wool_brown', (.02, 0, 0), 16, 20); m.tube([(.035, 0, .184), (.044, 0, .182)], [.003, .0006], 'bone', 6); m.tube([(.005, 0, .14), (-.030, 0, .118)], [.007, .004], 'wool_brown', 6)
    G = [[(x*1.04, -.157*np.cos(t)*1.01-.003*np.sin(x*80), .205+.118*np.sin(t)) for t in lin(.0, PI*.55, 13)] for x in lin(-.118, .118, 15)]; G = [[(x*1.04, -.160-.004*np.sin(x*70), .07)]+r for x, r in zip(lin(-.118, .118, 15), G)]; m.grid(G, 'cloth_red'); m.grid(G, 'cloth_red', flip=True); m.col = [(-.12, -.16, 0, .12, .16, .31)]; return m
def singer():                                                          # hand sewing machine in its box
    m = Mesh(); W = 'oak'; K = 'car_black'; rb(m, (-.10, -.22, 0), (.10, .22, .055), W, .006); rb(m, (-.085, -.20, .055), (.085, .20, .066), K, .004); m.tube([(0, .14, .066), (0, .145, .15), (0, .125, .235), (0, .06, .275), (0, -.05, .280), (0, -.12, .272), (0, -.135, .22)], [.034, .024, .024, .025, .021, .021, .018], K, 14); m.cyl((0, -.135, .225), (0, -.135, .085), .005, 'nickel', 8); rb(m, (-.012, -.147, .078), (.012, -.123, .084), 'nickel', .002); m.cyl((0, .172, .235), (0, .190, .235), .062, 'nickel', 32); ringt(m, (0, .181, .235), .062, .006, 'nickel', 33, 1); m.cyl((0, .15, .235), (0, .215, .235), .008, 'steel', 10); m.tube([(0, .21, .235), (.03, .215, .28), (.05, .24, .31)], .005, 'nickel', 8); m.cyl((.05, .225, .31), (.05, .265, .31), .010, 'oak', 10); m.cyl((0, .03, .275), (0, .03, .33), .003, 'nickel', 6); sl(m, [(.006, .295), (.014, .298), (.011, .305), (.011, .325), (.014, .331), (.006, .334)], 'linen', (0, .03, 0), 14, 14)
    [m.add(M1(lambda g: g.lathe([(.010, 0), (0, .0008)], 'gilt', n=12)), roty(PI/2), (.0245, y, .272)) for y in (-.04, 0, .04)]; m.box((-.055, -.13, .0662), (.055, -.10, .0672), 'nickel'); m.col = [(-.10, -.22, 0, .10, .22, .30)]; return m
def notice_board(sd=1):                                                # baize board with notices pinned all over it
    m = Mesh(); q = r_(sd+20); w, h = 1.1, .72; rb(m, (0, -w/2+.02, .02), (.016, w/2-.02, h-.02), 'felt', .002)
    for lo, hi in (((0, -w/2, 0), (.030, w/2, .045)), ((0, -w/2, h-.045), (.030, w/2, h)), ((0, -w/2, 0), (.030, -w/2+.045, h)), ((0, w/2-.045, 0), (.030, w/2, h))): rb(m, lo, hi, 'oak', .006)
    y = -w/2+.06
    while y < w/2-.16:
        pw = q.uniform(.12, .20); z = h-.06
        while z > .20:
            ph = min(q.uniform(.12, .26), z-.06); a = q.uniform(-.05, .05); g = Mesh(); P = [(-pw/2, -ph), (pw/2, -ph), (pw/2, 0), (-pw/2, 0)]; g.quads([[(.0006+(.010 if zz < -.1 and yy > 0 and q.random() < .4 else 0), yy, zz) for yy, zz in P]], ('page', 'paper', 'page', 'bone')[int(q.integers(4))]); k = 0
            if y+pw > w/2-.05: break
            while k < int((ph-.05)/.016): g.box((.0008, -pw/2+.016, -.045-k*.016), (.0013, pw/2-.016-q.uniform(0, .05), -.042-k*.016), 'black'); k += 1
            g.box((.0008, -pw*.3, -.030), (.0014, pw*.3, -.020), ('black', 'cloth_red', 'cloth_blue')[int(q.integers(3))]); g.add(M1(lambda u: u.lathe([(.005, 0), (.004, .003), (0, .004)], 'brass', n=8)), X, (.0010, 0, -.010)); m.add(g, rotx(a), (.0165, y+pw/2, z)); z -= ph+.02
        y += pw+.025
    return m
def mug_row():                                                         # enamel mugs on hooks beneath a shelf with plates and tins
    m = Mesh(); q = r_(7); w = 1.0; board(m, (0, -w/2, .20), (.20, w/2, .222), 'pine'); rb(m, (0, -w/2, .05), (.018, w/2, .20), 'pine', .003); [rb(m, (0, y-.012, .05), (.17, y+.012, .20), 'pine', .010) for y in (-w/2+.05, w/2-.05)]
    for i, y in enumerate(lin(-w/2+.13, w/2-.13, 6)):
        c = ('enamel_blue', 'paint_white', 'enamel_blue', 'enamel_green')[int(q.integers(4))]; m.tube([(.018, y, .135), (.05, y, .135), (.062, y, .145), (.060, y, .158)], .003, 'steel', 6); g = Mesh(); sl(g, [(0, .002), (.038, .002), (.041, 0), (.042, .078), (.0435, .081), (.041, .081), (.039, .01), (0, .008)], c, n=28, k=24); t = lin(-PI/2, PI/2, 11); g.tube([(.042+.024*np.cos(a), 0, .042+.026*np.sin(a)) for a in t], .0042, c, 7); m.add(g, rotz(q.uniform(-.3, .3))@roty(-PI/2+.15), (.105, y, .075))
    for i in range(7): sl(m, [(0, 0), (.060, .001), (.095, .010), (.110, .016), (.109, .018), (.060, .005), (0, .004)], 'paint_white', (.10, -.30+q.uniform(-.004, .004), .222+i*.006), 32, 12)
    for y, r, hh, c in ((-.10, .045, .13, 'enamel_red'), (.02, .040, .10, 'galvan'), (.14, .050, .15, 'enamel_green')): sl(m, [(0, .0), (r, 0), (r, hh-.03), (r+.003, hh-.028), (r+.003, hh), (r*.9, hh+.004), (0, hh+.005)], c, (.10, y, .222), 28, 16)
    g = Mesh(); rb(g, (-.05, -.10, 0), (.05, .10, .085), 'crust', .035); m.add(g, rotz(.3), (.10, .34, .222)); return m
def shoe_rack():                                                       # the boots of the night steward: slatted rack with blacking and brushes
    import catalog; m = Mesh(); q = r_(3); w = 1.15
    for z in (.10, .42, .74): [board(m, (.03+k*.075, -w/2, z), (.085+k*.075, w/2, z+.014), 'pine') for k in range(4)]
    for s in (-1, 1): rb(m, (0, s*w/2-.014, 0), (.35, s*w/2+.014, .96), 'pine', .006)
    B = [catalog.LIB[k][0]() for k in ('boots', 'boots2', 'boots3')]
    for z in (.114, .434):
        y = -w/2+.15
        while y < w/2-.12: q.random() < .85 and m.add(B[int(q.integers(3))], np.diag([.94]*3)@rotz(q.uniform(-.12, .12)), (.175, y, z)); y += .235
    for y, r in ((-.35, .045), (-.22, .038)): sl(m, [(0, 0), (r, 0), (r, .030), (r+.001, .031), (r+.001, .040), (0, .041)], 'black', (.15, y, .754), 24, 12)
    for y in (.0, .22): g = Mesh(); rb(g, (-.035, -.10, .024), (.035, .10, .050), 'oak', .010); rb(g, (-.030, -.095, 0), (.030, .095, .025), 'hair', .003); m.add(g, rotz(q.uniform(-.4, .4)), (.17, y, .754))
    m.grid([[(.12+.16*u, .36+.20*v, .757+.010*np.sin(9*u+6*v)) for v in lin(0, 1, 7)] for u in lin(0, 1, 7)], 'canvas', flip=True); m.col = [(0, -w/2, 0, .35, w/2, .96)]; return m
def bottle_crate(sd=1):                                                # open crate of beer or mineral water packed in straw
    m = Mesh(); q = r_(sd+2); w, d, h = .52, .38, .28; C = ('pine', 'pine_old')[sd % 2]
    for k in range(3): z = .012+k*.085; [board(m, (s*d/2-.008, -w/2, z), (s*d/2+.008, w/2, z+.078), C) for s in (-1, 1)]; [board(m, (-d/2, s*w/2-.010, z), (d/2, s*w/2+.010, z+.078), C, 0) for s in (-1, 1)]
    [board(m, (-d/2, -w/2+k*w/5+.003, 0), (d/2, -w/2+(k+1)*w/5-.003, .012), C, 0) for k in range(5)]; c = ('enamel_green', 'black')[sd % 2]
    for i in range(3):
        for j in range(4):
            if q.random() < .88: sl(m, [(0, 0), (.034, 0), (.036, .006), (.036, .15), (.030, .18), (.015, .205), (.013, .245), (.016, .250), (.016, .262), (.011, .264)], c, (-d/2+.063+i*.127, -w/2+.065+j*.130, .016), 20, 28); m.lathe([(.0125, .262), (.012, .276), (0, .277)], 'cork', (-d/2+.063+i*.127, -w/2+.065+j*.130, .016), 12)
    [m.tube([(x, y, .05), (x+q.uniform(-.05, .05), y+q.uniform(-.05, .05), q.uniform(.12, .17)), (x+q.uniform(-.08, .08), y+q.uniform(-.08, .08), q.uniform(.13, .19))], .0022, 'wicker', 4, caps=False) for x, y in zip(q.uniform(-.16, .16, 90), q.uniform(-.23, .23, 90))]; m.col = [(-d/2, -w/2, 0, d/2, w/2, h)]; return m
def veg_tub(k=0):                                                      # staved tub of potatoes or cabbages being got ready
    m = Mesh(); q = r_(k+40); R = .27; h = .36; n = 20
    for i in range(n): a, b = 2*PI*i/n+.012, 2*PI*(i+1)/n-.012; r0, r1 = R*.90, R; Q = lambda r, s, z: (r*np.cos(s), r*np.sin(s), z); m.quads([[Q(r0, a, 0), Q(r0, b, 0), Q(r1, b, h), Q(r1, a, h)], [Q(r1, a, h), Q(r1, b, h), Q(r1-.022, b, h), Q(r1-.022, a, h)], [Q(r0-.022, b, 0), Q(r0-.022, a, 0), Q(r1-.022, a, h), Q(r1-.022, b, h)]], 'pine_grey')
    m.disc((0, 0, .03), R*.9, 'pine_grey', 24); [m.lathe([(R*.90+R*.10*z/h+.001, z-.014), (R*.90+R*.10*z/h+.004, z-.013), (R*.90+R*.10*z/h+.005, z+.013), (R*.90+R*.10*z/h+.002, z+.014)], 'galvan', n=40) for z in (.07, .27)]
    for s in (-1, 1): rb(m, (s*R-.016, -.05, h-.02), (s*R+.006, .05, h+.07), 'pine_grey', .010)
    P = 54 if k == 0 else 13
    for i in range(P):
        rr = (.040 if k == 0 else .088)*q.uniform(.85, 1.15); t = q.uniform(0, 2*PI); d = (R-.03-rr)*np.sqrt(q.random()); z = .20+(.12 if k == 0 else .10)*(1-(d/R)**2)+q.uniform(-.03, .03); g = Mesh(); u = lin(0, 2*PI, 15); f = q.uniform(0, 6, 3)
        g.grid([[(rr*np.sin(v)*np.cos(w_)*(1+.07*np.sin(2*w_+f[0])+(.05*np.sin(7*w_+f[1]) if k else 0)), rr*np.sin(v)*np.sin(w_)*(1+.07*np.sin(3*w_+f[1])), rr*(.8 if k == 0 else .92)*-np.cos(v)) for w_ in u] for v in lin(.02, PI-.02, 9)], 'pine_old' if k == 0 else 'cabbage', closed=True); m.add(g, rotz(f[0])@rotx(f[2]*.3), (d*np.cos(t), d*np.sin(t), z))
    m.col = [(-R, -R, 0, R, R, h)]; return m
def rope_hank(sd=1):                                                   # coil on a hook
    m = Mesh(); q = r_(sd+6); m.tube([(0, 0, .0), (.05, 0, -.01), (.085, 0, .0), (.088, 0, .03)], .008, 'iron', 8); r = .012
    for k in range(7):
        a = .115+q.uniform(-.008, .008); b = .24+q.uniform(-.015, .02); x = .028+.018*(k % 4)+q.uniform(-.003, .003); m.tube([(x+.006*np.sin(3*t), a*np.sin(t)*(1-.25*np.cos(t)), -b+.005-(b)*-np.cos(t)) for t in lin(0, 2*PI, 33)[:-1]], r, 'rope', 7, closed=True)
    [m.tube([(.05+.045*np.cos(t), .055*np.sin(t)+.0, -.10-.014*j) for t in lin(0, 2*PI, 17)[:-1]], r*.9, 'rope', 7, closed=True) for j in range(3)]; return m
def gong():                                                            # electric alarm gong with its conduit
    m = Mesh(); turned(m, (0, 0, 0), [(.060, 0), (.062, .010), (.050, .022), (.034, .030), (.030, .045)], 'steel_grey', 28, 24); turned(m, (.040, 0, 0), [(.118, .0), (.120, .004), (.108, .020), (.075, .034), (.030, .042), (.012, .044), (.012, .052), (0, .053)], 'brass', 40, 30); rb(m, (0, -.035, -.24), (.055, .035, -.13), 'steel_grey', .010); m.tube([(.045, 0, -.13), (.055, .0, -.105), (.060, .01, -.095)], .004, 'steel', 7); m.tube([(.025, 0, .055), (.018, 0, .14), (.018, 0, .55)], .0075, 'cable', 8); [rb(m, (0, -.025, z), (.028, .025, z+.016), 'galvan', .003) for z in (.18, .42)]; return m
def drop_pipes(sd=1, H=2.46):                                                  # pipes from deck to deck in a corner, one of them lagged
    m = Mesh(); P = ((.07, -.16, .045, 'canvas'), (.055, -.03, .026, SW), (.05, .07, .019, SW), (.045, .155, .014, 'copper')) if sd < 2 else ((.070, -.10, .052, SW), (.055, .06, .024, 'paint_red'), (.045, .15, .016, SW))
    for x, y, r, c in P:
        m.cyl((x, y, 0), (x, y, H), r, c, 16); m.lathe([(r, .0), (r+.030, .0), (r+.030, .008), (r+.004, .014)], SW, (x, y, 0), 24)
        if c == 'canvas': [m.lathe([(r, z-.012), (r+.0025, z-.010), (r+.0025, z+.010), (r, z+.012)], 'galvan', (x, y, 0), 20) for z in np.arange(.30, H, .48)]
        else: flange(m, (x, y, .62+y), r, c if c != 'copper' else 'brass'); flange(m, (x, y, 1.84+y*.6), r, c if c != 'copper' else 'brass')
    for z in (.42, 1.30, 2.06): rb(m, (0, -.22, z-.016), (.018, .21, z+.016), SW, .003); [m.tube([(.012, y-r-.006, z), (x, y-r-.006, z), (x+r+.005, y, z), (x, y+r+.006, z), (.012, y+r+.006, z)], .005, 'iron', 6) for x, y, r, _ in P]
    return m
def floor_drain():                                                     # brass scupper grating
    m = Mesh(); sl(m, [(.085, 0), (.086, .004), (.078, .006), (.074, .003)], 'brass', n=36, k=10); m.disc((0, 0, .0012), .075, 'black', 24); [rb(m, (-np.sqrt(.074**2-y*y), y-.0032, .001), (np.sqrt(.074**2-y*y), y+.0032, .0042), 'brass', .0006) for y in lin(-.060, .060, 9)]; return m
def manhole():                                                         # oval cover of a tank, studs and two bars
    m = Mesh(); g = Mesh(); sl(g, [(.30, 0), (.30, .016), (.292, .020), (.245, .020), (.242, .032), (.20, .036), (0, .036)], 'steel_grey', n=48, k=24); [g.lathe([(.016, .018), (.016, .034), (.009, .036), (.009, .048), (0, .050)], 'steel', (.272*np.cos(a), .272*np.sin(a), 0), 6) for a in np.arange(18)*PI/9]; m.add(g, np.diag([1, 1.38, 1])); [m.tube([(x, -.09, .030), (x, -.085, .062), (x, .085, .062), (x, .09, .030)], .009, 'steel', 8) for x in (-.11, .11)]; return m
def cleaning_rack():                                                   # brooms, scrubbers and squeegee hung from a rail, pail cloth beside them
    m = Mesh(); q = r_(5); rb(m, (0, -.50, -.03), (.022, .50, .03), 'pine', .004)
    for i, y in enumerate(lin(-.40, .36, 5)):
        m.tube([(.022, y, 0), (.05, y, -.005), (.055, y, .018)], .004, 'steel', 6); l = (1.25, 1.12, 1.30, .95, 1.18)[i]; a = q.uniform(-.02, .02); g = Mesh(); g.cyl((0, 0, -l), (0, 0, .03), .0115, 'pine', 10)
        if i in (0, 2): rb(g, (-.028, -.15, -l-.035), (.028, .15, -l+.02), 'pine_old', .010); rb(g, (-.024, -.145, -l-.13), (.024, .145, -l-.034), ('hair', 'wicker')[i > 0], .008)
        elif i == 1: rb(g, (-.032, -.10, -l-.02), (.032, .10, -l+.02), 'pine', .008); rb(g, (-.028, -.095, -l-.05), (.028, .095, -l-.018), 'rope', .004)
        elif i == 3: [g.tube([(.012*np.cos(t), .012*np.sin(t), -l+.05), (.05*np.cos(t), .06*np.sin(t), -l-.06), (.045*np.cos(t), .075*np.sin(t)+.01*np.sin(5*t), -l-.24)], [.007, .009, .006], 'linen', 5) for t in lin(0, 2*PI, 15)[:-1]]
        else: rb(g, (-.008, -.17, -l-.04), (.008, .17, -l+.01), 'pine', .003); rb(g, (-.004, -.165, -l-.075), (.004, .165, -l-.035), 'cable', .001)
        m.add(g, rotx(a), (.060, y, 0))
    G = [[(.035+.010*np.sin(30*y+z*6), .45+y*(1-.25*z/.4), -.0-z) for y in lin(-.05, .05, 9)] for z in lin(0, .40, 9)]; m.grid(G, 'canvas'); m.grid(G, 'canvas', flip=True); return m
def tally_board():                                                     # watch bill: rows of brass tallies on hooks with two lists
    m = Mesh(); q = r_(12); w, h = .70, .50; rb(m, (0, -w/2, 0), (.020, w/2, h), 'oak', .006); rb(m, (.018, -w/2+.03, h-.09), (.022, w/2-.03, h-.035), 'black', .002)
    for j in range(4):
        for i in range(10):
            y, z = -w/2+.06+i*.064, h-.14-j*.085; turned(m, (.020, y, z), [(.003, 0), (.003, .010), (.005, .012), (0, .014)], 'steel', 8, 8)
            if q.random() < .78: m.add(M1(lambda g: g.lathe([(0, 0), (.019, 0), (.020, .001), (.019, .002), (0, .002)], 'brass', n=18)), rotx(q.uniform(-.1, .1))@X, (.024, y, z-.018))
    return m
HS = (2.16, 2.31, 2.46, 2.92)                                          # heights of the steel rooms
LIB = {**{f'valve_wall{"" if i < 2 else i}': (F(valve_wall, i), 0, 0, (.26, .58), 0) for i in (1, 2)}, **{f'junction{"" if i < 2 else i}': (F(junction, i), 0, 0, (.08, .22 if i < 2 else .44), 0) for i in (1, 2)},
    **{f'trunk_{round(h*100)}': (F(trunk_v, h), 0, 0, (.23, .42), 1) for h in HS}, 'duct': (duct, 0, 0, (.50, 2.0), 0), 'duct_end': (duct_end, 0, 0, (.50, .04), 0), 'belt_rack': (belt_rack, 0, 0, (.36, 1.52), 0), 'hand_truck': (hand_truck, 30, .06, (.62, .52), 1), 'hand_truck2': (F(hand_truck, False), 9, .012, (.56, .52), 1),
    **{f'hamper{"" if i < 2 else i}': (F(hamper, i), 14, .12, (.52, .84), 1) for i in (1,)}, **{f'bedroll{"" if i < 2 else i}': (F(bedroll, i), 6, .05, (.32, .80), 1) for i in (1, 2, 3, 4)}, **{f'kitbag{"" if i < 2 else i}': (F(kitbag, i), 7, .05, (.38, .36), 1) for i in (1, 2)}, 'birdcage': (birdcage, 1.5, .004, (.26, .34), 1), 'singer': (singer, 9, .008, (.26, .50), 1),
    **{f'notice_board{"" if i < 2 else i}': (F(notice_board, i), 0, 0, (.04, 1.1), 0) for i in (1, 2)}, 'mug_row': (mug_row, 0, 0, (.20, 1.0), 0), 'shoe_rack': (shoe_rack, 0, 0, (.37, 1.2), 1), 'bottle_crate': (bottle_crate, 16, .05, (.42, .56), 1), 'bottle_crate2': (F(bottle_crate, 2), 16, .05, (.42, .56), 1), 'veg_tub': (veg_tub, 25, .05, (.56, .56), 1), 'veg_tub2': (F(veg_tub, 1), 18, .05, (.56, .56), 1),
    **{f'rope_hank{"" if i < 2 else i}': (F(rope_hank, i), 0, 0, (.12, .26), 0) for i in (1, 2)}, 'gong': (gong, 0, 0, (.10, .24), 0), **{f'drop{i}_{round(h*100)}': (F(drop_pipes, i, h), 0, 0, (.17, .46), 0) for i in (1, 2) for h in HS}, 'floor_drain': (floor_drain, 0, 0, (.18, .18), 0), 'manhole': (manhole, 0, 0, (.60, .83), 0), 'cleaning_rack': (cleaning_rack, 0, 0, (.10, 1.05), 0), 'tally_board': (tally_board, 0, 0, (.05, .70), 0)}
if __name__ == '__main__': __import__('props').write(LIB)
