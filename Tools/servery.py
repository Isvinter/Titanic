"""Pantries: bain-marie, service tables with overshelves, urn range, plate racks, egg boiler, knife cleaner, slicer, toaster, moulds, cutlery trays, ice-cream freezer. Conventions as in props.py."""
import numpy as np
from meshlib import *
from props import rb
from smalls import sl, UP, M1, counter, spout
from fittings import ringt, screw
from cabinet import Joiner, slab_top, tap, knob
from household import xl, yl, rod, handwheel
from workplaces import handle
PI = np.pi; lin = np.linspace; r_ = np.random.default_rng; B, N, C, I = 'brass', 'nickel', 'copper', 'iron'
def legs(m, X, Y, h, mat='steel_white', r=.022):                         # round legs with ball feet
    for x in X:
        for y in Y: m.cyl((x, y, .03), (x, y, h), r, mat, 16); sl(m, [(0, 0), (.020, .001), (.030, .012), (.030, .026), (r+.004, .040), (r, .050)], N, (x, y, 0), 18, 20)
def lidpot(m, x, y, z, r, h, mat=C, knobm=B):                           # round pan sunk in a hot plate: collar, domed lid, handle
    sl(m, [(r+.016, 0), (r+.018, .004), (r+.012, .008), (r+.004, .010), (r+.002, .030), (r+.006, .034), (r+.006, .040), (r*.97, .046), (r*.86, .046+h*.45), (r*.60, .046+h*.80), (r*.25, .046+h*.97), (0, .046+h)], mat, (x, y, z), 48, 60)
    t = z+.046+h; spout(m, [(x, y-.045, t-.012), (x, y-.040, t+.022), (x, y, t+.030), (x, y+.040, t+.022), (x, y+.045, t-.012)], .0055, knobm)
def bain_marie():                                                       # steam-heated table: copper pans in two rows, steam valve, stock pots on the shelf below
    m = Mesh(); L, W = 1.0, .44; rb(m, (-W, -L, .70), (W, L, .86), N, .012); rb(m, (-W-.02, -L-.02, .86), (W+.02, L+.02, .885), N, .008); legs(m, (-W+.05, W-.05), (-L+.06, 0, L-.06), .71)
    for y, r in ((-.72, .165), (-.28, .165), (.16, .165), (.66, .215)):
        for x in ((-.20, .21) if r < .2 else (0,)): lidpot(m, x, y, .885, r if r < .2 else .25, .060 if r < .2 else .095)
    rb(m, (-W+.03, -L+.03, .225), (W-.03, L-.03, .245), 'steel', .004); q = r_(3)
    for k, y in enumerate((-.70, -.28, .18, .66)):
        r, h = ((.17, .20), (.14, .16), (.19, .23), (.16, .17))[k]; sl(m, [(0, 0), (r-.012, 0), (r, .010), (r, h-.006), (r+.007, h), (r+.002, h+.006), (r-.006, h), (r-.008, .020), (0, .016)], C, (q.uniform(-.05, .05), y, .246), 44, 60); [spout(m, [(0, y+s*r, .246+h*.72), (0, y+s*(r+.040), .246+h*.76), (0, y+s*(r+.040), .246+h*.60), (0, y+s*r, .246+h*.56)], .007, B) for s in (-1, 1)]
    m.tube([(W-.08, L+.03, 0), (W-.08, L+.03, .78), (W-.08, L-.01, .80)], .016, C, 14); handwheel(m, (W-.08, L+.085, .52), .045, .0055, 'enamel_red', ax=1, n=4, hub=.012); m.cyl((W-.08, L+.01, .52), (W-.08, L+.085, .52), .009, B, 12); m.cyl((W-.08, L+.03, .47), (W-.08, L+.03, .57), .026, B, 20)
    xl(m, [(.016, 0), (.016, .030), (.011, .034), (.011, .070), (.017, .074), (.017, .086), (0, .088)], B, (W, -L+.14, .74), 20, 20); rod(m, (W+.030, -L+.10, .765), (W+.030, -L+.18, .765), .005, B); m.col = [(-W-.02, -L-.02, 0, W+.02, L+.02, 1.0)]; return m
def plate_pile(m, x, y, z, n, r=.125, mat='china', sd=0):
    q = r_(sd+n)
    for k in range(n): sl(m, [(0, 0), (r*.56, 0), (r*.60, .002), (r*.72, .006), (r, .0135), (r+.0005, .0150), (r*.72, .0085), (r*.58, .0045), (0, .004)], mat, (x+q.uniform(-.002, .002), y+q.uniform(-.002, .002), z+.0052*k), 36, 18)
def service():                                                          # serving counter, open to both sides, with two heated overshelves of plates and dish covers
    m = Mesh(); g = counter(2.3, 'panel_white', 'steel', -.36, .36); col = [(-.38, -1.15, 0, .42, 1.15, .90)]; m.add(g)
    for y in (-1.08, 0, 1.08):
        for x in (-.15, .15): m.cyl((x, y, .90), (x, y, 1.70), .013, N, 14); sl(m, [(.024, 0), (.024, .004), (.014, .012), (.013, .020)], N, (x, y, .90), 16, 14); sl(m, [(.013, 0), (.018, .006), (.018, .016), (.008, .024), (0, .026)], N, (x, y, 1.70), 16, 16)
    for z in (1.27, 1.60):
        rb(m, (-.20, -1.13, z), (.20, 1.13, z+.018), N, .005); [rod(m, (x, -1.12, z+.060), (x, 1.12, z+.060), .0055, N) for x in (-.195, .195)]; [m.cyl((x, y, z+.015), (x, y, z+.062), .005, N, 8) for x in (-.195, .195) for y in lin(-1.12, 1.12, 7)]
    q = r_(8)
    for k, y in enumerate(lin(-.97, .97, 8)): n = int(q.integers(5, 17)); k != 3 and plate_pile(m, q.uniform(-.02, .02), y, 1.289, n, .122 if k % 3 else .105, sd=k)
    for k, y in enumerate((-.85, -.42, .05, .55, .92)):
        if k == 3: plate_pile(m, 0, y, 1.619, 9, .135); continue
        a, b = (.165, .125) if k % 2 else (.140, .110); t = lin(0, 2*PI, 53); m.grid([[(b*r*np.cos(v), y+a*r*np.sin(v), 1.619+z) for v in t] for r, z in ((1.05, 0), (1.07, .004), (.99, .008), (.99, .036), (.94, .070), (.80, .104), (.55, .128), (.25, .140), (0, .142))], 'silver', closed=True); spout(m, [(0, y-.032, 1.755), (0, y-.026, 1.784), (0, y+.026, 1.784), (0, y+.032, 1.755)], .0052, 'silver')
    m.col = col+[(-.20, -1.13, 1.27, .20, 1.13, 1.75)]; return m
def urns():                                                             # range of three steam-heated urns for coffee, hot water and milk over a drip tray, cups kept warm below
    m = Mesh(); J = Joiner('steel_white', 4); J.b((-.30, -.95, .08), (.30, .95, .74), 1, .010); J.b((-.28, -.93, 0), (.26, .93, .09), 1); m.add(J.m); rb(m, (-.32, -.97, .74), (.34, .97, .775), N, .010); rb(m, (.10, -.90, .775), (.33, .90, .790), N, .004)
    [rod(m, (.115, y, .7935), (.315, y, .7935), .0035, N, 8) for y in lin(-.86, .86, 44)]
    for k in range(3):
        y = -.60+.60*k; d = Mesh(); rb(d, (0, -.27, 0), (.014, .27, .52), N, .004); m.add(d, None, (.300, y, .15)); handle(m, (.314, y+.20, .48), (.314, y+.20, .34), .03, .007, B); [m.cyl((.307, y-.272, z-.03), (.307, y-.272, z+.03), .006, B, 8) for z in (.24, .58)]
        R = (.185, .205, .165)[k]; H = (.52, .62, .44)[k]; x = -.07; z = .775; [m.tube([(x+.13*np.cos(a), y+.13*np.sin(a), z), (x+.15*np.cos(a), y+.15*np.sin(a), z+.05), (x+.11*np.cos(a), y+.11*np.sin(a), z+.09)], [.016, .011, .014], B, 10) for a in (PI/4, 3*PI/4, 5*PI/4, 7*PI/4)]; z += .08
        mt = C if k == 1 else N; sl(m, [(0, 0), (R*.80, 0), (R*.96, .012), (R, .040), (R, H*.50), (R+.006, H*.50+.006), (R, H*.50+.012), (R, H-.030), (R+.010, H-.014), (R+.010, H), (R*.95, H+.010)], mt, (x, y, z), 56, 90); sl(m, [(R*.95, H+.010), (R*.90, H+.040), (R*.62, H+.085), (R*.25, H+.105), (.018, H+.110), (.014, H+.122), (.024, H+.136), (.018, H+.152), (0, H+.156)], mt, (x, y, z), 56, 60)
        for s in (-1, 1): spout(m, [(x, y+s*(R-.004), z+H*.80), (x, y+s*(R+.045), z+H*.84), (x, y+s*(R+.050), z+H*.66), (x, y+s*(R-.004), z+H*.62)], .0075, B); m.cyl((x, y+s*(R+.049), z+H*.69), (x, y+s*(R+.049), z+H*.81), .012, 'black', 14)
        t = z+.075; xl(m, [(.022, 0), (.022, .004), (.013, .010), (.012, .060), (.017, .064), (.017, .090), (.010, .094), (.009, .110)], B, (x+R-.004, y, t), 20, 30); m.tube([(x+R+.082, y, t), (x+R+.088, y, t-.010), (x+R+.088, y, t-.040)], [.011, .011, .009], B, 12); m.cyl((x+R+.072, y, t), (x+R+.072, y, t+.040), .007, B, 10); rod(m, (x+R+.072, y-.030, t+.042), (x+R+.072, y+.030, t+.042), .0065, 'black')
        g0, g1 = t+.055, z+H*.90; [xl(m, [(.012, 0), (.012, .030), (.008, .034), (0, .034)], B, (x+R-.004, y-.075+.0, v), 14, 12) for v in (g0, g1)]; m.cyl((x+R+.006, y-.075, g0), (x+R+.006, y-.075, g1), .0058, 'glassy', 12); m.cyl((x+R+.006, y-.075, g0), (x+R+.006, y-.075, g0+(g1-g0)*(.66, .8, .4)[k]), .0044, ('hide_dark', 'glassy', 'porcelain')[k], 10)
        m.tube([(x-R*.6, y+.08, z+.03), (-.295, y+.08, z+.03), (-.295, y+.08, 1.62), (-.295, 0, 1.66)], .010, C, 12)
    m.cyl((-.295, -.95, 1.66), (-.295, .95, 1.66), .017, C, 16); m.tube([(-.295, .93, 1.66), (-.295, .96, 1.64), (-.295, .96, 0)], .017, C, 14); handwheel(m, (-.225, .96, 1.30), .042, .005, 'enamel_red', ax=0, n=4, hub=.011); m.cyl((-.30, .96, 1.30), (-.225, .96, 1.30), .008, B, 10); m.cyl((-.295, .96, 1.25), (-.295, .96, 1.35), .026, B, 18); m.col = [(-.32, -.97, 0, .34, .97, .79), (-.32, -.85, .79, .12, .85, 1.55)]; return m
def dish_rack():                                                        # double plate rack on the floor: pine dowels, plates standing on edge, wet cloth over the rail
    J = Joiner('pine', 12); W, L = .36, .95
    for y in (-L, L-.045): [J.b((x, y, 0), (x+.055, y+.045, 1.62), 2) for x in (-W, W-.055)]; [J.b((-W+.05, y+.008, z), (W-.05, y+.038, z+.050), 0) for z in (.14, .62, 1.10, 1.56)]
    for z in (.16, .62, 1.10): [J.b((x, -L+.04, z), (x+.028, L-.04, z+.034), 1) for x in (-W+.012, -.060, .032, W-.040)]
    [J.b((x, -L+.04, 1.56), (x+.028, L-.04, 1.60), 1) for x in (-W+.012, W-.040)]; m = J.m; q = r_(5); Y = np.arange(-L+.085, L-.07, .052)
    for z0, z1, R in ((.18, .62, .135), (.645, 1.10, .125), (1.125, 1.56, .110)):
        for x in (-W+.026, -.046, .046, W-.026): [m.cyl((x, y, z0), (x, y, z1+.01), .0058, 'pine', 8) for y in Y]
        for sx in (-1, 1):
            for y in Y[:-1]:
                if q.random() < .70:
                    g = Mesh(); sl(g, [(0, 0), (R*.56, 0), (R*.60, .002), (R*.72, .007), (R, .015), (R+.0005, .0165), (R*.72, .0100), (R*.58, .0050), (0, .0045)], 'china', n=34, k=18); m.add(g, rotx(-PI/2+q.uniform(.10, .16)), (sx*.19, y+.014, z0+R+.016))
    m.col = [(-W, -L, 0, W, L, 1.62)]; return m
def egg_boiler():                                                       # electric egg boiler: copper tank, four wire baskets on arms that lift by clockwork when the minutes are up
    m = Mesh(); rb(m, (-.20, -.34, 0), (.20, .34, .022), 'marble', .004); rb(m, (-.15, -.30, .040), (.15, .30, .215), C, .018); [m.cyl((x, y, .020), (x, y, .046), .014, B, 12) for x in (-.12, .12) for y in (-.26, .26)]; rb(m, (-.158, -.308, .205), (.158, .308, .220), N, .006); m.box((-.135, -.285, .2205), (.135, .285, .2215), 'glassy', '-z'); rb(m, (-.17, -.31, .022), (-.145, .31, .42), N, .006); q = r_(4)
    for k in range(4):
        y = -.215+.1433*k; up = k in (1, 3); z = .300 if up else .205; rb(m, (-.146, y-.052, .300), (-.118, y+.052, .410), N, .008); xl(m, [(.036, 0), (.038, .004), (.036, .010), (.032, .012), (.031, .009), (0, .009)], B, (-.118, y, .357), 32, 20); m.disc((-.1085, y, .357), .030, 'china', 32, 1, 0); a = 1.9-1.1*k; m.tube([(-.107, y, .357), (-.107, y+.023*np.cos(a), .357+.023*np.sin(a))], [.0026, .0010], 'black', 6); [m.cyl((-.1078, y+.024*np.cos(b), .357+.024*np.sin(b)), (-.1070, y+.024*np.cos(b), .357+.024*np.sin(b)), .0016, 'black', 6) for b in np.arange(6)*PI/3]
        spout(m, [(-.130, y, .300), (-.125, y, z+.10), (-.060, y, z+.115), (0, y, z+.100), (0, y, z+.060)], .0045, N); c = A([0, y, z]); t = lin(0, 2*PI, 33)
        for h, r in ((.055, .058), (.028, .054), (.002, .046)): m.tube([c+A([r*np.cos(a), r*np.sin(a), h]) for a in t[:-1]], .0019, N, 6, closed=True)
        [m.tube([c+A([.058*np.cos(a), .058*np.sin(a), .055]), c+A([.046*np.cos(a), .046*np.sin(a), .002]), c+A([0, 0, .0])], .0014, N, 5) for a in np.arange(14)*PI/7]; m.tube([c+A([0, -.058, .055]), c+A([0, -.040, .068]), c+A([0, 0, .072]), c+A([0, .040, .068]), c+A([0, .058, .055])], .0024, N, 6)
        [sl(m, [(0, 0), (.012, .003), (.0205, .014), (.0215, .026), (.0165, .043), (.008, .053), (0, .056)], ('porcelain', 'paper')[int(q.integers(2))], tuple(c+A([.026*np.cos(a), .026*np.sin(a), .006])), 18, 20) for a in (.4, 2.5, 4.6)]
    tap(m, .145, -.20, .045, h=.03, reach=.06, mat=B); m.tube([(-.16, .28, .10), (-.195, .29, .08), (-.20, .30, .024)], .006, 'black', 8); return m
def knife_cleaner():                                                    # rotary knife cleaner: wooden drum with iron bands on a cast stand, slots round the rim, crank
    m = Mesh(); z = 1.02; R = .30
    for s in (-1, 1): [m.tube([(sx*.30, s*.19, .012), (sx*.24, s*.17, .25), (sx*.10, s*.145, .62), (0, s*.135, z-.05)], [.024, .018, .017, .026], 'enamel_green', 12) for sx in (-1, 1)]; m.tube([(-.235, s*.168, .27), (0, s*.168, .33), (.235, s*.168, .27)], .012, 'enamel_green', 10); yl(m, [(.050, 0), (.050, .030), (.030, .040), (.016, .044), (0, .044)], B, (0, s*.125, z), 26, 24, s)
    [m.cyl((x, -.18, .27), (x, .18, .27), .012, 'enamel_green', 10) for x in (-.235, .235)]; yl(m, [(0, 0), (R-.02, 0), (R, .010), (R, .030), (R+.006, .034), (R+.006, .058), (R, .062), (R, .150), (R+.006, .154), (R+.006, .178), (R, .182), (R, .202), (R-.02, .212), (0, .212)], 'oak', (0, -.106, z), 64, 110); [yl(m, [(R+.0062, 0), (R+.0095, .002), (R+.0095, .022), (R+.0062, .024)], B, (0, y, z), 64, 14) for y in (-.072, .048)]
    for k, a in enumerate(lin(.45, 2.70, 7)):                            # knives standing in the slots
        d = A([np.cos(a), 0, np.sin(a)]); c = A([0, 0, z])+d*R; rb(g := Mesh(), (-.020, -.010, 0), (.020, .010, .016), B, .003); M_ = np.stack([A([-np.sin(a), 0, np.cos(a)]), A([0, 1., 0]), d], 1); M_ = M_ if np.linalg.det(M_) > 0 else M_*A([-1, 1, 1]); m.add(g, M_, c); k not in (2, 5) and (m.tube([c+d*.012, c+d*.040], [.008, .007], 'steel', 10), m.tube([c+d*.036, c+d*.060, c+d*.130, c+d*.140], [.0075, .0085, .0105, .006], 'porcelain', 14))
    m.tube([(0, .165, z), (0, .215, z), (.10, .222, z-.15)], [.012, .012, .010], I, 12); m.cyl((.10, .215, z-.15), (.10, .325, z-.15), .016, 'oak', 16, r2=.019); m.col = [(-.32, -.20, 0, .32, .33, 1.40)]; return m
def slicer():                                                           # ham slicer: red flywheel, round blade, carriage with a ham, slices on the tray
    m = Mesh(); R = 'enamel_red'; rb(m, (-.20, -.36, 0), (.20, .30, .040), R, .014); [m.cyl((x, y, -.0), (x, y, .012), .020, 'black', 14) for x in (-.16, .16) for y in (-.30, .25)]; rb(m, (-.19, .02, .035), (-.02, .24, .22), R, .012); yl(m, [(.05, 0), (.06, .03), (.05, .06)], R, (-.10, .22, .235), 24, 14)
    handwheel(m, (-.10, .340, .235), .205, .0115, R, ax=1, n=5, hub=.030); m.cyl((-.10, .20, .235), (-.10, .355, .235), .014, 'steel', 14); m.cyl((.02, .35, .385), (.02, .44, .385), .014, 'pine', 16); m.cyl((.02, .335, .385), (.02, .36, .385), .007, B, 10)
    yl(m, [(0, 0), (.05, .001), (.128, .004), (.134, .0055), (.128, .007), (.05, .012), (.045, .016), (0, .017)], 'steel', (-.02, -.045, .215), 72, 36); rb(m, (-.13, -.30, .070), (.16, -.07, .084), N, .004); [rod(m, (x, -.33, .055), (x, .00, .055), .008, 'steel') for x in (-.08, .10)]; [rb(m, (x, -.30, .084), (x+.008, -.08, .125), N, .003) for x in (-.125, .147)]
    q = r_(2); g = Mesh(); u, v = lin(0, 1, 26), lin(0, 2*PI, 41); w = lambda t: .088*np.sin(PI*np.clip(.10+.86*t, 0, 1))**.45*(1-.38*t); g.grid([[(w(t)*np.cos(a)*(1+.05*np.sin(3*a+4*t)), -.060-.26*t, w(t)*.82*np.sin(a)*(1+.04*np.sin(2*a+1))) for a in v] for t in u], 'hide_tan', flip=True); g.grid([[(w(0)*k*np.cos(a)*(1+.05*np.sin(3*a)), -.060+.0005, w(0)*.82*k*np.sin(a)*(1+.04*np.sin(2*a+1))) for a in v] for k in (1, .92)], 'fat', flip=True); g.grid([[(w(0)*k*np.cos(a)*(1+.05*np.sin(3*a)), -.060+.0005, w(0)*.82*k*np.sin(a)*(1+.04*np.sin(2*a+1))) for a in v] for k in (.92, 0)], 'meat', flip=True); m.add(g, None, (.015, .005, .160)); rb(m, (.06, -.30, .22), (.075, -.18, .25), N, .004)
    for k in range(3): t = lin(0, 2*PI, 33); G = [[(.08+.075*r*np.cos(a), .10+.045*k+.060*r*np.sin(a), .043+.004*k+.004*np.sin(3*a+k)*r) for a in t] for r in (0, .90, 1)]; m.grid(G[:2], 'meat'); m.grid(G[1:], 'fat'); m.grid(G, 'meat', flip=True)
    return m
def toaster():                                                          # electric toaster: glowing wires behind guards, slices leaning on the racks, toast in a silver stand
    m = Mesh(); rb(m, (-.15, -.28, 0), (.15, .28, .020), 'marble', .004); q = r_(7)
    for k in range(2):
        y = -.14+.28*k; rb(m, (-.05, y-.115, .020), (.05, y+.115, .038), N, .005); [rb(m, (-.012, y+s*.112-.006, .03), (.012, y+s*.112+.006, .215), N, .003) for s in (-1, 1)]; rb(m, (-.020, y-.120, .212), (.020, y+.120, .224), N, .004); [rod(m, (0, y-.108, z), (0, y+.108, z), .0022, 'fire_dim', 6) for z in lin(.055, .195, 9)]
        for s in (-1, 1):
            [m.tube([(s*.020, v, .040), (s*.022, v, .205)], .0016, N, 5) for v in lin(y-.10, y+.10, 9)]; [m.tube([(s*.085, v, .024), (s*.030, v, .20)], .002, N, 5) for v in (y-.08, y, y+.08)]; rod(m, (s*.085, y-.09, .026), (s*.085, y+.09, .026), .003, N)
            if (k, s) != (1, 1): b = Mesh(); rb(b, (-.055, -.050, 0), (.055, .050, .011), 'crust', .004); rb(b, (-.049, -.044, .0112), (.049, .044, .0118), 'fat' if s > 0 else 'crust', .0002); m.add(b, rotz(0)@roty(s*(PI/2-.32) if s > 0 else -(PI/2-.32)), (s*.052, y, .088))
    m.tube([(-.05, .25, .03), (-.12, .29, .02), (-.19, .30, .004)], .0055, 'black', 8); return m
def moulds():                                                           # copper jelly and cake moulds: fluted, turban and stepped
    m = Mesh(); P = ((-.10, -.30, .085, .10, 12), (.06, -.12, .070, .125, 8), (-.08, .06, .060, .075, 16), (.07, .24, .095, .115, 10), (-.12, .28, .055, .065, 6))
    for x, y, r, h, n in P:
        t = lin(0, 2*PI, 12*n+1); Z = ((1.08, 0), (1.10, .004), (1.0, .010), (.98, h*.38), (.90, h*.42), (.80, h*.48), (.78, h*.74), (.66, h*.80), (.52, h*.88), (.40, h*.97), (.26, h), (.16, h*.95), (.12, h*.70), (0, h*.66)); m.grid([[(x+r*k*np.cos(a)*(1+(.055 if .2 < k < 1.05 else 0)*abs(np.sin(n*a/2))), y+r*k*np.sin(a)*(1+(.055 if .2 < k < 1.05 else 0)*abs(np.sin(n*a/2))), z) for a in t] for k, z in Z], C)
    return m
def cutlery():                                                          # baize-lined tray with fiddle-pattern knives, forks and spoons laid in divisions
    J = Joiner('mahogany', 3); J.b((-.19, -.30, 0), (.19, .30, .008), 1, .002); [J.b((x, -.30, 0), (x+.009, .30, .052), 1, .002) for x in (-.19, .181)]; [J.b((-.19, y, 0), (.19, y+.009, .052), 0, .002) for y in (-.30, -.152, -.004, .144, .291)]; m = J.m; rb(m, (-.18, -.29, .008), (.18, .29, .0095), 'felt', .0003); q = r_(9)
    for d, kind in enumerate(('knife', 'fork', 'spoon', 'fork')):
        for k in range(22):
            g = Mesh(); z = 0
            if kind == 'knife': g.tube([(-.135, 0, 0), (-.125, 0, 0), (-.04, 0, 0), (-.035, 0, 0)], [.004, .0065, .0055, .004], 'porcelain', 10); rb(g, (-.036, -.0085, -.0008), (.120, .0085, .0008), 'silver', .0006)
            else:
                g.tube([(-.10, 0, 0), (-.085, 0, .001), (.02, 0, .003), (.045, 0, .001)], [.0055, .0045, .0024, .0030], 'silver', 8)
                if kind == 'spoon': t = lin(0, 2*PI, 21); G = [[(.072+.030*r*np.cos(a), .019*r*np.sin(a), -.006*(1-r*r)) for a in t] for r in (0, .5, .85, 1)]; g.grid(G, 'silver'); g.grid(G, 'silver', flip=True)
                else: rb(g, (.042, -.010, -.0008), (.062, .010, .0010), 'silver', .0006); [g.tube([(.060, e, 0), (.080, e, -.002), (.104, e, .002)], [.0016, .0015, .0007], 'silver', 6) for e in (-.0085, -.0028, .0028, .0085)]
            m.add(g, rotz(q.uniform(-.10, .10))@rotx(q.uniform(-.5, .5)), (q.uniform(-.020, .020), -.222+.148*d+q.uniform(-.045, .045), .016+.0016*k))
    return m
def freezer():                                                          # ice-cream freezer: oak pail with hoops, tin can in broken ice, crank gear across the top
    m = Mesh(); t = lin(0, 2*PI, 145); n = 18
    m.grid([[((r+.0025*abs(np.cos(n*a/2))**.3)*np.cos(a), (r+.0025*abs(np.cos(n*a/2))**.3)*np.sin(a), z) for a in t] for r, z in ((.150, 0), (.155, .003), (.176, .320), (.172, .324), (.156, .324), (.154, .30))], 'oak'); m.disc((0, 0, .296), .156, 'ice', 40); [sl(m, [(r, z), (r+.0045, z+.002), (r+.0055, z+.026), (r+.001, z+.028)], 'galvan', n=60, k=14) for r, z in ((.1585, .050), (.1725, .250))]; q = r_(6)
    for k in range(70): a, r, s = q.uniform(0, 2*PI), q.uniform(.105, .145), q.uniform(.010, .020); g = Mesh(); rb(g, (-s, -s*.7, -s*.6), (s, s*.7, s*.6), 'ice', .003); m.add(g, rotz(q.uniform(0, 3))@rotx(q.uniform(0, 3)), (r*np.cos(a), r*np.sin(a), .300+q.uniform(-.004, .012)))
    sl(m, [(.092, .28), (.092, .345), (.096, .348), (.096, .366), (.088, .372), (.030, .380), (.020, .392), (0, .394)], 'galvan', n=40, k=40); rb(m, (-.022, -.185, .394), (.022, .185, .416), I, .005); [rb(m, (-.020, s*.180-.006, .27), (.020, s*.180+.006, .414), I, .004) for s in (-1, 1)]; sl(m, [(0, 0), (.045, 0), (.050, .010), (.045, .034), (.02, .044), (0, .045)], I, (0, 0, .410), 28, 24)
    m.cyl((0, .03, .432), (0, .215, .432), .010, I, 12); m.tube([(0, .210, .432), (.0, .218, .432), (.09, .222, .340)], [.010, .010, .008], I, 10); m.cyl((.09, .215, .340), (.09, .315, .340), .015, 'oak', 16); return m
def milk_churn():                                                       # tinned churn with mushroom lid and side handles
    m = Mesh(); G = 'galvan'; sl(m, [(0, 0), (.150, 0), (.158, .006), (.158, .030), (.150, .036), (.148, .30), (.153, .306), (.148, .312), (.142, .46), (.120, .55), (.092, .62), (.088, .66), (.094, .672), (.090, .680)], G, n=56, k=110); sl(m, [(.094, .672), (.118, .678), (.122, .690), (.108, .706), (.050, .718), (.018, .722), (.016, .738), (.024, .746), (.016, .756), (0, .757)], G, n=48, k=44)
    for s in (-1, 1): spout(m, [(0, s*.128, .520), (0, s*.185, .530), (0, s*.190, .450), (0, s*.140, .440)], .0085, G)
    xl(m, [(.036, 0), (.036, .0025), (0, .0030)], B, (.147, 0, .24), 24, 8); return m
LIB = dict(bain_marie=(bain_marie, 0, 0, (.95, 2.1), 1), service=(service, 0, 0, (.85, 2.35), 1), urns=(urns, 0, 0, (.72, 2.0), 1), dish_rack=(dish_rack, 0, 0, (.76, 1.95), 1), egg_boiler=(egg_boiler, 14, .03, (.42, .70), 0), knife_cleaner=(knife_cleaner, 0, 0, (.68, .60), 1), slicer=(slicer, 28, .03, (.44, .85), 0), toaster=(toaster, 6, .01, (.32, .60), 0), moulds=(moulds, 2, .01, (.40, .80), 0), cutlery=(cutlery, 7, .01, (.40, .62), 0), freezer=(freezer, 9, .03, (.38, .55), 1), milk_churn=(milk_churn, 30, .05, (.34, .40), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    for k, v in LIB.items(): T = v[0]().arrays()[0]; assert np.isfinite(T).all(), k; print(f'{k:15s}{len(T):7d} tris lo {T.reshape(-1, 3).min(0).round(3)} hi {T.reshape(-1, 3).max(0).round(3)} foot {v[3]}')
