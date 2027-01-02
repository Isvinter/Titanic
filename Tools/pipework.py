"""Pipes, gratings and loose gear of the machinery spaces. Runs lie along y, wall pieces have their back at x = 0 and face +x, ceiling pieces hang down from z = 0."""
import numpy as np
from meshlib import *
from props import rb
from smalls import sl, M1
from fittings import ringt
from stores import board
from service import handwheel, flange, turned
PI = np.pi; lin = np.linspace; r_ = np.random.default_rng; X = roty(PI/2); Y_ = rotx(-PI/2); F = lambda f, *a, **k: (lambda: f(*a, **k)); I = 'steel_grey'
def lagged(m, a, b, r, band=.55, mat='canvas'):                        # pipe in painted lagging with metal bands, along y or z
    a, b = A(a, float), A(b, float); m.cyl(a, b, r, mat, 28); d = norm(b-a); L = np.linalg.norm(b-a); R = Y_ if abs(d[1]) > .5 else X if abs(d[0]) > .5 else np.eye(3)
    for u in np.arange(band/2, L, band): m.add(M1(lambda g: g.lathe([(r, -.016), (r+.004, -.013), (r+.004, .013), (r, .016)], 'galvan', n=28)), R, a+d*u)
def main_run(l=2.):                                                    # two lagged steam mains and smaller pipes under the deckhead on hangers
    m = Mesh(); P = ((-.34, .19, 'canvas'), (.12, .14, 'canvas'), (.40, .045, 'copper'), (.52, .035, I)); z = -.42
    for x, r, c in P:
        if c == 'canvas': lagged(m, (x, -l/2, z), (x, l/2, z), r)
        else: m.cyl((x, -l/2, z), (x, l/2, z), r, c, 16); flange(m, (x, l/4, z), r, 'brass' if c == 'copper' else c, 1)
    for y in (-l/2+.35, l/2-.35): rb(m, (-.60, y-.03, z-.27), (.62, y+.03, z-.20), I, .004); [m.cyl((x, y, z-.25), (x, y, 0), .011, 'iron', 8) for x in (-.57, .59)]; [m.tube([(x+(r+.006)*np.cos(t), y, z+(r+.006)*np.sin(t)) for t in lin(0, 2*PI, 25)[:-1]], .008, 'iron', 6, closed=True) for x, r, _ in P]
    for x, r in ((-.34, .19), (.12, .14)): flange(m, (x, 0, z), r+.01, I, 1, 12, .026)
    return m
def main_valve():                                                      # stop valve on the steam main with its big wheel, worked from the plates
    m = Mesh(); z = -.42; r = .19; g = Mesh(); sl(g, [(r, -.34), (r+.03, -.32), (r+.03, -.26), (r+.09, -.16), (r+.13, 0), (r+.09, .16), (r+.03, .26), (r+.03, .32), (r, .34)], I, n=36, k=36); m.add(g, Y_, (-.34, 0, z)); [flange(m, (-.34, y, z), r+.01, I, 1, 12, .026) for y in (-.33, .33)]; sl(m, [(.17, z-.40), (.20, z-.39), (.20, z-.35), (.14, z-.33), (.15, z-.10)], I, (-.34, 0, 0), 30, 24); m.cyl((-.34, 0, z-.40), (-.34, 0, z-.72), .020, 'steel', 12); [m.cyl((-.34+s*.10, 0, z-.38), (-.34+s*.07, 0, z-.60), .014, I, 8) for s in (-1, 1)]; rb(m, (-.44, -.03, z-.63), (-.24, .03, z-.58), I, .008); handwheel(m, (-.34, 0, z-.72), .24, 'paint_red', 2, 6); return m
def wall_bank(w=2., H=2.2):                                            # bank of pipes running along the bulkhead with a cross connection
    m = Mesh(); P = ((.35, .055, I), (.56, .070, 'canvas'), (.80, .034, 'paint_red'), (1.62, .042, I), (1.78, .026, 'copper'), (1.92, .026, I))
    for z, r, c in P:
        x = .12
        if c == 'canvas': lagged(m, (x, -w/2, z), (x, w/2, z), r, .5)
        else: m.cyl((x, -w/2, z), (x, w/2, z), r, c, 16); flange(m, (x, -w/4+.1, z), r, 'brass' if c == 'copper' else c, 1)
    for y in (-w/2+.2, w/2-.2): rb(m, (0, y-.025, .24), (.022, y+.025, 2.02), I, .004); [m.tube([(.02, y, z-r-.005), (.12, y, z-r-.005), (.12+r+.005, y, z), (.12, y, z+r+.005), (.02, y, z+r+.005)], .007, 'iron', 6) for z, r, _ in P]
    y = .28; m.cyl((.12, y, .35), (.12, y, 1.62), .040, I, 16); sl(m, [(.04, 1.00), (.065, 1.01), (.065, 1.04), (.09, 1.10), (.09, 1.14), (.065, 1.20), (.065, 1.23), (.04, 1.24)], I, (.12, y, 0), 24, 24); m.cyl((.12, y, 1.12), (.31, y, 1.12), .030, I, 14); m.cyl((.30, y, 1.12), (.37, y, 1.12), .010, 'steel', 8); handwheel(m, (.37, y, 1.12), .11, 'paint_red'); flange(m, (.12, y, .74), .04, I); flange(m, (.12, y, 1.42), .04, I)
    m.cyl((.12, -.42, .80), (.12, -.42, 1.30), .012, 'copper', 10); g = Mesh(); sl(g, [(.0, -.02), (.085, -.018), (.090, 0), (.088, .022), (.078, .026)], 'brass', n=32, k=16); g.lathe([(.078, .020), (0, .021)], 'china', n=28); g.box((-.004, -.01, .0215), (.004, .055, .0225), 'black'); m.add(g, X, (.14, -.42, 1.38)); return m
def grating_bay(l=2., w=.95, rail=True):                               # length of gallery: bar grating on brackets with handrails; stands out from the wall, runs along y, origin at walking level
    m = Mesh(); I_ = 'steel_grey'; n = int(l/.034); m.boxes([(.02, -l/2+(k+.5)*l/n-.0035, -.030, w, -l/2+(k+.5)*l/n+.0035, 0) for k in range(n)], I_); [m.box((x-.005, -l/2, -.034), (x+.005, l/2, -.004), I_) for x in lin(.05, w-.03, 5)]; [rb(m, (x-.02, -l/2, -.10), (x+.02, l/2, .004), I_, .004) for x in (.02, w)]
    for y in (-l/2+.3, l/2-.3): rb(m, (0, y-.025, -.14), (w, y+.025, -.09), I_, .004); m.tube([(.0, y, -.70), (w*.85, y, -.12)], .020, I_, 8)
    if rail:
        for y in (-l/2+.04, 0, l/2-.04): m.cyl((w, y, 0), (w, y, 1.0), .016, 'steel', 10); [m.lathe([(0, -.03), (.022, -.02), (.028, 0), (.022, .02), (0, .03)], 'steel', (w, y, z), 14) for z in (.52, 1.0)]
        [m.cyl((w, -l/2, z), (w, l/2, z), r, 'steel', 12) for z, r in ((.52, .012), (1.0, .018))]
    m.col = [(0, -l/2, -.10, w+.02, l/2, .005), (w-.02, -l/2, 0, w+.02, l/2, 1.02)] if rail else [(0, -l/2, -.10, w+.02, l/2, .005)]; return m
def guard_rail(l=2.):                                                  # polished rail on stanchions before moving machinery; runs along y
    m = Mesh()
    for y in (-l/2+.05, l/2-.05): sl(m, [(.055, 0), (.055, .012), (.024, .03), (.018, .08), (.016, .46), (.028, .49), (.030, .51), (.028, .53), (.016, .56), (.015, .94), (.028, .97), (.031, .99), (.026, 1.02), (0, 1.035)], 'steel', (0, y, 0), 20, 50)
    [m.cyl((0, -l/2, z), (0, l/2, z), r, 'steel', 14) for z, r in ((.51, .013), (.99, .019))]; m.col = [(-.04, -l/2, 0, .04, l/2, 1.02)]; return m
def work_lamp():                                                       # wire-guarded hand lamp hanging by its flex from a hook
    m = Mesh(); m.tube([(0, 0, 0), (0, 0, -.06), (.02, 0, -.08)], .006, 'iron', 6); m.tube([(.02, 0, -.06), (.025, .02, -.30), (.02, 0, -.56)], .005, 'cable', 6); g = Mesh(); sl(g, [(0, 0), (.016, -.004), (.018, -.03), (.015, -.10), (.022, -.125), (.024, -.15), (0, -.152)][::-1], 'oak', n=18, k=20); sl(g, [(0, -.27), (.022, -.258), (.030, -.23), (.026, -.19), (.014, -.155)], 'china', n=20, k=20); [g.tube([(.024*np.cos(a), .024*np.sin(a), -.145), (.046*np.cos(a), .046*np.sin(a), -.19), (.044*np.cos(a), .044*np.sin(a), -.25), (0, 0, -.295)], .0022, 'steel', 5) for a in np.arange(6)*PI/3]; [ringt(g, (0, 0, z), .046, .0022, 'steel', 21) for z in (-.19, -.235)]; m.add(g, rotx(.06), (.02, 0, -.55)); return m
def hose_coil(sd=1):                                                   # canvas hose thrown down in loops
    m = Mesh(); q = r_(sd+2); t = lin(0, 2*PI*3.4, 110); R = .30+.05*np.sin(.9*t+1)+.02*t/6; P = np.stack([R*np.cos(t)+.03*np.sin(2.3*t), R*.85*np.sin(t), .024+.016*np.clip(np.sin(1.7*t)+.3, 0, 1)*(t > 6)], 1); m.tube(P, .022, 'canvas', 10); d = norm(P[-1]-P[-3]); m.tube([P[-1], P[-1]+d*.05, P[-1]+d*.30], [.025, .024, .011], 'brass', 12); return m
def drip_tray():                                                       # tray with oil, two cans and a wad of waste
    m = Mesh(); w, d = .62, .42; K = 'galvan'; rb(m, (-d/2, -w/2, 0), (d/2, w/2, .006), K, .002)
    for lo, hi in (((-d/2, -w/2, 0), (d/2, -w/2+.008, .07)), ((-d/2, w/2-.008, 0), (d/2, w/2, .07)), ((-d/2, -w/2, 0), (-d/2+.008, w/2, .07)), ((d/2-.008, -w/2, 0), (d/2, w/2, .07))): rb(m, lo, hi, K, .003)
    m.box((-d/2+.008, -w/2+.008, .006), (d/2-.008, w/2-.008, .016), 'black')
    for y, r, h in ((-.16, .07, .14), (.02, .055, .11)): sl(m, [(0, .0), (r, 0), (r, h*.75), (r*.3, h), (r*.25, h+.02), (0, h+.022)], 'copper' if y < 0 else 'galvan', (.02, y, .016), 24, 20); m.tube([(.02+r*.9, y, .016+h*.4), (.02+r*1.9, y, .016+h*1.0), (.02+r*2.5, y, .016+h*1.45)], [.009, .006, .003], 'brass', 8); m.tube([(.02-r, y, .016+h*.7), (.02-r-.045, y, .016+h*.6), (.02-r, y, .016+h*.15)], .005, 'brass', 6)
    q = r_(4); [m.tube([(-.05+q.uniform(-.07, .07), .20+q.uniform(-.06, .06), .03+q.uniform(0, .05)) for _ in range(6)], .0035, 'linen', 4, caps=False) for _ in range(26)]; m.col = [(-d/2, -w/2, 0, d/2, w/2, .10)]; return m
def clinker(sd=1):                                                     # raked-out clinker and ash, still dusty, with a slice lying across
    m = Mesh(); q = r_(sd+50); n = 21; a = lin(0, 2*PI, 37); f = q.uniform(0, 6, 5); m.grid([[((.62*u)*np.cos(t)*(1+.15*np.sin(2*t+f[0])+.06*np.sin(7*t+f[1])), (.50*u)*np.sin(t)*(1+.15*np.sin(3*t+f[2])), .19*(1-u)**1.0*(1+.25*np.sin(5*t+f[3]+6*u))-.004) for t in a] for u in lin(1, .0, n)], 'steel_dark', closed=True)
    for _ in range(70): u = np.sqrt(q.random())*1.05; t = q.uniform(0, 2*PI); s = q.uniform(.018, .060); c = (.62*u*np.cos(t), .5*u*np.sin(t), max(0, .17*(1-u))+s*.3); g = Mesh(); p = lin(0, 2*PI, 7); k = q.uniform(.6, 1.3, (4, 7)); k[:, -1] = k[:, 0]; g.grid([[(s*k[i, j]*np.sin(v)*np.cos(b), s*k[i, j]*np.sin(v)*np.sin(b), -s*.8*np.cos(v)) for j, b in enumerate(p)] for i, v in enumerate((.15, 1.1, 2.0, 2.95))], ('coal', 'rust', 'coal', 'iron')[int(q.integers(4))], closed=True); m.add(g, rotz(q.uniform(0, 6))@rotx(q.uniform(0, 3)), c)
    m.tube([(-.95, -.35, .012), (-.2, .05, .20), (.9, .55, .03)], .012, 'iron', 8); return m
def firebricks():                                                      # stack of furnace bricks, bag of fire clay, trowel
    m = Mesh(); q = r_(3)
    for k in range(5):
        for i in range(4):
            for j in range(2):
                if k == 4 and (i > 1): continue
                c = A([(j-.5)*.235, (i-1.5)*.120, k*.068+.034]); e = (.112, .056, .032); g = Mesh(); rb(g, (-e[0], -e[1], -e[2]), e, 'brick', .004); m.add(g, rotz(q.uniform(-.03, .03)), c)
    a = lin(0, 2*PI, 29); m.grid([[(r*(1+.06*np.sin(3*t))*np.cos(t)*.8, .48+r*(1+.05*np.sin(4*t+1))*np.sin(t), z) for t in a] for r, z in ((.15, 0), (.18, .06), (.17, .20), (.12, .29), (.05, .32), (.07, .36))], 'sackcloth', closed=True); m.col = [(-.24, -.25, 0, .24, .25, .34), (-.15, .32, 0, .15, .64, .30)]; return m
def plate_stack():                                                     # spare floor plates, a jack and a chain block lying on them
    m = Mesh(); q = r_(7); [m.add(M1(lambda g: rb(g, (-.45, -.30, 0), (.45, .30, .010), 'floor_steel', .002)), rotz(q.uniform(-.05, .05)), (q.uniform(-.02, .02), q.uniform(-.02, .02), k*.0115)) for k in range(7)]; sl(m, [(.11, .08), (.11, .10), (.075, .13), (.070, .32), (.055, .35), (.030, .36), (.030, .44), (.06, .45), (.06, .47), (0, .472)], 'enamel_blue', (.1, .05, 0), 28, 30); m.tube([(.1, .05, .30), (.30, .16, .28), (.42, .22, .27)], .011, 'steel', 8); m.col = [(-.47, -.32, 0, .47, .32, .09), (-.02, -.07, .08, .22, .17, .47)]; return m
def heater_tank():                                                     # upright feed heater, lagged, with mountings
    m = Mesh(); R = .42; H = 2.0; sl(m, [(.30, 0), (.34, .02), (.34, .10), (R-.02, .14), (R, .18)], I, n=40, k=20); m.cyl((0, 0, .18), (0, 0, H-.22), R, 'mahogany', 48); [m.add(M1(lambda g: g.lathe([(R, -.022), (R+.006, -.018), (R+.006, .018), (R, .022)], 'brass', n=48)), None, (0, 0, z)) for z in (.24, .78, 1.28, H-.28)]; sl(m, [(R, H-.22), (R+.035, H-.215), (R+.035, H-.16), (R-.02, H-.14), (.30, H-.05), (.12, H), (0, H)], I, n=40, k=30)
    for a in np.arange(16)*PI/8: m.lathe([(.018, H-.16), (.018, H-.138), (0, H-.132)], 'steel', ((R+.012)*np.cos(a), (R+.012)*np.sin(a), 0), 6)
    m.tube([(R-.02, 0, .50), (R+.20, 0, .50), (R+.26, 0, .42), (R+.26, 0, 0)], .050, I, 16); flange(m, (R+.26, 0, .22), .05, I); m.tube([(0, 0, H-.02), (0, 0, H+.12), (-.10, 0, H+.22), (-.50, 0, H+.22)], .060, 'copper', 16); m.cyl((R+.05, .16, .55), (R+.05, .16, 1.45), .010, 'china', 10); [m.cyl((R-.05, .16, z), (R+.065, .16, z), .018, 'brass', 12) for z in (.53, 1.47)]; g = Mesh(); sl(g, [(.0, -.02), (.085, -.018), (.090, 0), (.088, .022), (.078, .026)], 'brass', n=32, k=16); g.lathe([(.078, .020), (0, .021)], 'china', n=28); g.box((-.004, -.01, .0215), (.004, .055, .0225), 'black'); m.add(g, X, (R+.03, -.12, 1.52)); handwheel(m, (R+.36, 0, .50), .09); m.cyl((R+.2, 0, .5), (R+.36, 0, .5), .012, 'steel', 8); m.col = [(-R, -R, 0, R, R, H), (R, -.08, 0, R+.32, .08, .6)]; return m
LIB = {'main_run': (main_run, 0, 0, (1.25, 2.0), 0), 'main_valve': (main_valve, 0, 0, (.7, .8), 0), 'wall_bank': (wall_bank, 0, 0, (.50, 2.0), 0), 'grating_bay': (grating_bay, 0, 0, (1.0, 2.0), 1), 'guard_rail': (guard_rail, 0, 0, (.12, 2.0), 1), 'work_lamp': (work_lamp, 0, 0, (.10, .10), 0), 'hose_coil': (hose_coil, 0, 0, (1.0, .9), 0), 'hose_coil2': (F(hose_coil, 5), 0, 0, (1.0, .9), 0), 'drip_tray': (drip_tray, 3, .01, (.44, .64), 1),
    'clinker': (clinker, 0, 0, (1.3, 1.1), 0), 'clinker2': (F(clinker, 2), 0, 0, (1.3, 1.1), 0), 'firebricks': (firebricks, 0, 0, (.50, .95), 1), 'plate_stack': (plate_stack, 0, 0, (.96, .68), 1), 'heater_tank': (heater_tank, 0, 0, (1.3, .96), 1)}
if __name__ == '__main__': __import__('props').write(LIB)
