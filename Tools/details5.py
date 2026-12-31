"""Fifth set of fittings: lavatory cubicles, the barber's shop, the wireless apparatus, bath and hall furniture. Conventions and LIB as in props.py."""
import numpy as np
from meshlib import *
from props import rb, cushion, legs, PI
from fittings import toilet
from details import Mesh, slab, gear
from details3 import ring, X_, dial, bell
from details4 import scaled
q_ = np.random.default_rng
def cubicle(ajar=70, w=.98, d=1.45, h=2.0):                            # closet behind painted partitions on brass feet; origin at the middle of its footprint, back towards -x
    m = Mesh(); t = Mesh(); t.add(toilet(False)); m.add(t, None, (-d/2+.24, 0, 0)); x0, x1 = -d/2, d/2-.04
    for s in (-1, 1):
        y = s*(w/2-.02); rb(m, (x0, y-.018, .16), (x1, y+.018, h), 'panel_white', .004); [rb(m, (a, y-.024, .30), (b, y+.024, h-.12), 'trim_white', .004) for a, b in ((x0+.10, x0+.14), (x1-.14, x1-.10))]; [m.cyl((x, y, 0), (x, y, .17), .014, 'brass', 10) for x in (x0+.08, x1-.05)]; rb(m, (x1-.03, y-.03, .10), (x1+.03, y+.03, h+.05), 'trim_white', .006)
    rb(m, (x1-.03, -w/2, h), (x1+.03, w/2, h+.07), 'trim_white', .008); g = Mesh(); dw = w-.12; rb(g, (-.016, 0, .18), (.016, dw, h-.05), 'mahogany', .004); [rb(g, (-.022, .08, a), (.022, dw-.08, b), 'mahogany', .006) for a, b in ((.30, .95), (1.08, h-.18))]; g.cyl((-.05, dw-.05, 1.02), (.05, dw-.05, 1.02), .012, 'brass', 10); [g.cyl((s*.05, dw-.05, 1.02), (s*.072, dw-.05, 1.02), .024, 'brass', 12) for s in (-1, 1)]; [g.box((-.02, -.01, z), (.02, .05, z+.09), 'brass') for z in (.35, 1.6)]
    m.add(g, rotz(np.radians(ajar)), (x1, -w/2+.06, 0)); rb(m, (x0+.30, w/2-.075, .72), (x0+.42, w/2-.03, .84), 'mahogany', .004); m.cyl((x0+.31, w/2-.10, .77), (x0+.41, w/2-.10, .77), .042, 'paper', 16)
    m.col = [(x0, -w/2, 0, x1, -w/2+.04, h), (x0, w/2-.04, 0, x1, w/2, h), (x0, -.24, 0, x0+.55, .24, .45)]+([(x1-.03, -w/2, 0, x1+.03, w/2, h)] if ajar < 20 else []); return m
def barber_chair():
    m = Mesh(); m.lathe([(0, 0), (.30, 0), (.31, .02), (.27, .045), (.10, .07), (.075, .12), (.07, .36), (.12, .42), (0, .42)], 'iron', n=30); rb(m, (-.25, -.27, .42), (.27, .27, .47), 'mahogany', .012); cushion(m, (-.23, -.24, .47), (.27, .24, .60), 'leather_red', .03); slab(m, [(-.42, -.25, 1.18), (-.35, -.25, 1.18), (-.35, .25, 1.18), (-.42, .25, 1.18)], [(-.26, -.25, .52), (-.19, -.25, .52), (-.19, .25, .52), (-.26, .25, .52)], 'mahogany'); g = Mesh(); cushion(g, (-.035, -.22, 0), (.05, .22, .60), 'leather_red', .025); m.add(g, roty(-.24), (-.20, 0, .58)); g = Mesh(); cushion(g, (-.04, -.13, 0), (.05, .13, .17), 'leather_red', .03); m.add(g, roty(-.24), (-.395, 0, 1.24)); m.tube([(-.36, 0, 1.12), (-.41, 0, 1.30)], .014, 'brass', 8)
    for s in (-1, 1): m.tube([(-.28, s*.29, .72), (-.10, s*.30, .78), (.22, s*.30, .77), (.28, s*.29, .68), (.25, s*.28, .47)], .022, 'brass', 10); rb(m, (-.18, s*.30-.032, .775), (.20, s*.30+.032, .81), 'mahogany', .012); m.tube([(-.20, s*.28, .47), (-.20, s*.29, .75)], .014, 'brass', 8)
    m.tube([(.24, 0, .44), (.45, 0, .22), (.50, 0, .16)], .022, 'iron', 8); rb(m, (.36, -.20, .14), (.62, .20, .165), 'iron', .006); [m.box((.40+.045*k, -.18, .165), (.415+.045*k, .18, .173), 'brass') for k in range(5)]; m.tube([(.05, .13, .40), (.16, .34, .40), (.18, .38, .44)], .010, 'steel', 7); return m
def barber_unit():                                                     # marble slab with two basins, triple mirror, tonic bottles
    m = Mesh(); rb(m, (0, -1.15, 0), (.46, 1.15, .78), 'mahogany', .01); [rb(m, (.46, y-.24, .10), (.475, y+.24, .66), 'mahogany', .012) for y in (-.82, -.28, .28, .82)]; [m.cyl((.47, y+.19, .40), (.50, y+.19, .40), .012, 'brass', 10) for y in (-.82, -.28, .28, .82)]; rb(m, (0, -1.19, .78), (.52, 1.19, .82), 'marble', .008); rb(m, (0, -1.19, .82), (.025, 1.19, .98), 'marble', .006); r = q_(21)
    for y in (-.55, .55):
        m.lathe([(0, .828), (.02, .826), (.12, .823), (.17, .835), (.185, .845), (.19, .835), (.185, .822)], 'porcelain', (.26, y, 0), 28); [(m.cyl((.10, y+e, .82), (.10, y+e, .90), .014, 'brass', 10), m.tube([(.10, y+e, .895), (.19, y+e*.6, .90), (.19, y+e*.6, .87)], .009, 'brass', 8), ring(m, (.10, y+e, .915), .022, .005, 'brass', 13, 'z')) for e in (-.07, .07)]
    for y, w in ((-.76, .34), (0, .36), (.76, .34)): rb(m, (0, y-w-.02, 1.05), (.05, y+w+.02, 1.98), 'mahogany', .012); m.quad((.052, y-w+.05, 1.12), (.052, y+w-.05, 1.12), (.052, y+w-.05, 1.90), (.052, y-w+.05, 1.90), 'mirror')
    rb(m, (0, -1.17, 1.98), (.09, 1.17, 2.06), 'mahogany', .012); rb(m, (0, -1.13, 1.005), (.13, 1.13, 1.022), 'marble', .004)
    for y in np.arange(-1.05, 1.08, .088): h, w = r.uniform(.12, .20), r.uniform(.020, .028); mt = ('bottle', 'glassy', 'gold', 'enamel_blue', 'china')[r.integers(5)]; r.random() < .85 and (m.lathe([(0, 0), (w, 0), (w, h*.6), (w*.4, h*.74), (w*.4, h*.92), (0, h*.92)], mt, (.07, y, 1.022), 12), m.cyl((.07, y, 1.022+h*.9), (.07, y, 1.022+h), w*.42, ('brass', 'cork')[r.integers(2)], 8))
    m.lathe([(0, 0), (.035, 0), (.045, .05), (.042, .05), (.03, .008), (0, .008)], 'china', (.36, .05, .82), 16); m.tube([(.36, .05, .83), (.37, .10, .92)], [.012, .007], 'oak', 8); m.lathe([(0, 0), (.022, .0), (.026, .04), (0, .055)], 'linen', (.40, -.06, .82), 10); [cushion(m, (.14, y-.13, .82+.035*k), (.40, y+.13, .855+.035*k), 'linen', .008) for y in (0, -1.03) for k in range(3)]; return m
def barber_pole(): m = Mesh(); g = Mesh(); a = np.linspace(0, 2*PI, 25); Z = np.linspace(-.32, .32, 25); n = len(a)-1; [g.quads([[(.045*np.cos(a[i]), .045*np.sin(a[i]), Z[k]), (.045*np.cos(a[i+1]), .045*np.sin(a[i+1]), Z[k]), (.045*np.cos(a[i+1]), .045*np.sin(a[i+1]), Z[k+1]), (.045*np.cos(a[i]), .045*np.sin(a[i]), Z[k+1])]], ('paint_red', 'paint_red', 'linen', 'linen', 'enamel_blue', 'linen')[((i-k) % n)*6//n]) for i in range(n) for k in range(24)]; [g.lathe([(0, 0), (.06, 0), (.065, .02), (.045, .05), (.03, .09), (0, .12)] if e > 0 else [(0, -.12), (.03, -.09), (.045, -.05), (.065, -.02), (.06, 0), (0, 0)], 'brass', (0, 0, e*.32), 18) for e in (-1, 1)]; m.add(g, None, (.14, 0, 0)); [m.tube([(0, 0, z), (.14, 0, z)], .012, 'brass', 8) for z in (-.36, .36)]; return m
def souvenirs():                                                       # the barber also sold souvenirs: glazed case with pennants, pipes, dolls, postcards, penknives
    m = Mesh(); w = .72; rb(m, (-.22, -w, 0), (.22, w, .70), 'mahogany', .01); rb(m, (-.23, -w-.02, .70), (.23, w+.02, .73), 'mahogany', .006); m.box((-.22, -w, .73), (-.205, w, 1.95), 'velvet_green'); [rb(m, (x-.015, y-.015, .73), (x+.015, y+.015, 1.95), 'mahogany', .003) for x in (-.205, .205) for y in (-w+.015, 0, w-.015) if x > 0 or y]; rb(m, (-.23, -w-.02, 1.95), (.23, w+.02, 2.02), 'mahogany', .01); [m.box((-.20, -w+.02, z), (.18, w-.02, z+.008), 'glassy') for z in (1.05, 1.36, 1.66)]; r = q_(33)
    for z in (.735, 1.06, 1.37, 1.67):
        y = -w+.10
        while y < w-.10:
            k = r.integers(6); x = r.uniform(-.08, .10)
            if k == 0: m.lathe([(0, 0), (.03, 0), (.045, .06), (.02, .09), (.03, .13), (0, .17)], ('enamel_blue', 'velvet_red', 'gold')[r.integers(3)], (x, y, z), 12); y += .11
            elif k == 1: [rb(m, (x-.035, y-.05, z+.004*i), (x+.05, y+.06, z+.004*i+.003), 'paper', .001) for i in range(8)]; m.box((x-.03, y-.045, z+.033), (x+.045, y+.055, z+.0335), ('enamel_blue', 'enamel_green', 'paint_red')[r.integers(3)]); y += .15
            elif k == 2: m.tube([(x, y-.05, z+.03), (x, y+.03, z+.02), (x, y+.06, z+.035)], [.005, .008, .009], 'oak', 7); m.lathe([(0, 0), (.015, 0), (.018, .035), (.012, .035), (.01, .01), (0, .01)], 'oak', (x, y+.065, z), 10); y += .15
            elif k == 3: m.quads([[(x, y-.06, z), (x, y+.07, z+.055), (x, y+.07, z+.065), (x, y-.06, z+.12)][::e] for e in (1, -1)], ('paint_red', 'enamel_blue')[r.integers(2)]); m.cyl((x, y-.062, z), (x, y-.062, z+.15), .003, 'oak', 6); y += .16
            elif k == 4: rb(m, (x-.04, y-.045, z), (x+.04, y+.045, z+.06), ('kraft', 'mahogany', 'black')[r.integers(3)], .004); y += .13
            else: m.lathe([(0, 0), (.028, 0), (.03, .05), (.027, .05), (.025, .006), (0, .006)], 'china', (x, y, z), 14); ring(m, (x, y+.038, z+.028), .014, .004, 'china', 13); y += .13
    return m
def marconi_wall():                                                    # tuner, magnetic detector with its moving band, change-over switches, ammeter
    m = Mesh(); rb(m, (0, -.75, 0), (.03, .75, .92), 'mahogany', .008); rb(m, (.03, -.70, .08), (.17, -.12, .40), 'mahogany', .008); [m.disc((.171, y, .24), .055, 'gold', 24, 1, 0) for y in (-.58, -.41, -.24)]; [(m.cyl((.17, y, .24), (.20, y, .24), .022, 'black', 14), m.tube([(.195, y, .24), (.195, y+.03*np.cos(k), .24+.045)], .004, 'brass', 6)) for k, y in enumerate((-.58, -.41, -.24))]; [m.cyl((.16, y, .36), (.19, y, .36), .008, 'brass', 8) for y in np.linspace(-.64, -.18, 7)]
    rb(m, (.03, .02, .06), (.20, .68, .30), 'mahogany', .008)          # detector: two pulleys, glass tube with coil between them, horseshoe magnets
    for y in (.15, .55): g = Mesh(); g.lathe([(0, 0), (.085, 0), (.09, .006), (.082, .012), (.09, .018), (.085, .024), (0, .024)], 'oak', n=26); m.add(g, X_, (.20, y, .42)); m.cyl((.19, y, .42), (.24, y, .42), .010, 'brass', 10); m.box((.17, y-.012, .28), (.195, y+.012, .43), 'brass')
    [m.tube([(.212, .15, z), (.212, .55, z)], .0025, 'copper', 5) for z in (.333, .507)]; m.cyl((.212, .27, .333), (.212, .43, .333), .012, 'glassy', 12); m.cyl((.212, .32, .333), (.212, .38, .333), .022, 'velvet_green', 14); [m.tube([(.212, y-.03, .37), (.212, y-.03, .45), (.212, y+.03, .45), (.212, y+.03, .37)], .007, 'paint_red', 7) for y in (.32, .39)]
    dial(m, (.03, -.55, .68), .085, hand=.4); dial(m, (.03, -.32, .68), .085, hand=.62)
    for y in (-.05, .12): rb(m, (.03, y-.05, .60), (.045, y+.05, .82), 'marble', .004); [m.box((.045, y-.025, z), (.065, y+.025, z+.02), 'copper') for z in (.63, .76)]; m.box((.058, y-.010, .64), (.066, y+.010, .80), 'copper'); m.tube([(.062, y, .79), (.11, y, .85)], .008, 'black', 8)
    [m.box((.031, y, z), (.033, y+.15, z+.11), 'paper') for y, z in ((.26, .62), (.44, .66))]; m.tube([(.05, .70, .30), (.06, .72, .55), (.04, .72, .92), (.03, .72, 1.4)], .008, 'cable', 7); m.tube([(.05, -.72, .30), (.05, -.73, .8), (.03, -.73, 1.4)], .008, 'cable', 7); return m
def spark_set():                                                       # the plain-discharger bench: ten-inch induction coil, Leyden jars, key
    m = Mesh(); rb(m, (-.32, -.75, .74), (.32, .75, .78), 'mahogany', .008); legs(m, 1.4, .54, .74, .03, 'mahogany', .02); rb(m, (-.30, -.70, .20), (.30, .70, .23), 'mahogany', .006); rb(m, (-.16, -.66, .78), (.16, -.02, .86), 'mahogany', .008); m.cyl((0, -.58, 1.0), (0, -.10, 1.0), .105, 'black', 28); [m.cyl((0, y-.012, 1.0), (0, y+.012, 1.0), .135, 'black', 28) for y in (-.59, -.09)]; [m.cyl((0, y, .86), (0, y, .92), .03, 'brass', 12) for y in (-.52, -.16)]
    for y in (-.46, -.22): m.cyl((0, y, 1.10), (0, y, 1.24), .012, 'glassy', 10); m.lathe([(0, 0), (.02, .008), (.026, .026), (.02, .044), (0, .052)], 'brass', (0, y, 1.24), 14)
    m.tube([(0, -.46, 1.266), (0, -.37, 1.266)], .006, 'brass', 8); m.tube([(0, -.22, 1.266), (0, -.315, 1.266)], .006, 'brass', 8); [m.lathe([(.011*np.sin(u), -.011*np.cos(u)) for u in np.linspace(0, PI, 7)], 'brass', (0, y, 1.266), 10) for y in (-.365, -.32)]
    rb(m, (-.18, .10, .78), (.18, .68, .82), 'mahogany', .006)
    for i in range(3):
        for j in range(2): c = (-.09+.18*j, .20+.19*i, .82); m.lathe([(0, 0), (.066, 0), (.068, .02), (.068, .17), (.0, .17)], 'copper', c, 20); m.lathe([(.067, .17), (.067, .25), (.05, .27), (0, .27)], 'glassy', c, 20); m.cyl((c[0], c[1], c[2]+.27), (c[0], c[1], c[2]+.36), .005, 'brass', 8); m.lathe([(.012*np.sin(u), -.012*np.cos(u)) for u in np.linspace(0, PI, 7)], 'brass', (c[0], c[1], c[2]+.37), 10)
    for j in (-.09, .09): m.tube([(j, .20, 1.19), (j, .58, 1.19)], .005, 'brass', 6)
    m.tube([(0, -.16, .89), (.12, .0, .84), (.09, .20, 1.19)], .006, 'cable', 6); rb(m, (-.28, .02, .23), (.28, .62, .56), 'mahogany', .01); rb(m, (.12, -.72, .78), (.26, -.62, .80), 'mahogany', .004); m.tube([(.19, -.70, .82), (.19, -.60, .825)], .006, 'brass', 7); m.cyl((.19, -.70, .82), (.19, -.70, .85), .018, 'black', 14); return m
def kennel(n=3):                                                       # dog kennels of barred oak, straw inside
    m = Mesh(); W = .82; Y = [(-n/2+i)*W for i in range(n+1)]; [rb(m, (-.42, y-.02, 0), (.42, y+.02, 1.05), 'oak', .004) for y in Y]; rb(m, (-.42, Y[0], 0), (.42, Y[-1], .05), 'oak', .004); rb(m, (-.44, Y[0]-.03, 1.05), (.45, Y[-1]+.03, 1.09), 'oak', .006); m.box((-.42, Y[0], .05), (-.40, Y[-1], 1.05), 'oak'); r = q_(17)
    for a, b in zip(Y, Y[1:]): [m.cyl((.40, y, .06), (.40, y, 1.05), .008, 'iron', 7) for y in np.linspace(a+.07, b-.07, 9)]; [m.box((.392, a+.02, z), (.408, b-.02, z+.025), 'iron') for z in (.08, .55, .98)]; [m.tube([(r.uniform(-.36, .34), r.uniform(a+.08, b-.08), .055+.03*r.random()), (r.uniform(-.36, .34), r.uniform(a+.08, b-.08), .06+.04*r.random())], .004, 'rope', 4) for _ in range(26)]; m.lathe([(0, 0), (.09, 0), (.11, .05), (.10, .05), (.08, .012), (0, .012)], 'enamel_blue', (.22, (a+b)/2+.15, .05), 18); m.box((.405, (a+b)/2+.22, .55), (.43, (a+b)/2+.28, .63), 'brass')
    return m
F = lambda f, *a, **k: (lambda: f(*a, **k))
mid = lambda f, dx: (lambda: moved(f(), dx))
def moved(g, dx):
    o = Mesh(); o.add(g, None, (dx, 0, 0)); c = getattr(g, 'col', None)
    if c: o.col = [(b[0]+dx, b[1], b[2], b[3]+dx, b[4], b[5]) for b in c]
    return o
LIB = dict(cubicle=(cubicle, 0, 0, (1.47, .98), 1), cubicle_s=(F(cubicle, 80, .84, 1.16), 0, 0, (1.18, .84), 1), cubicle_shut=(F(cubicle, 0), 0, 0, (1.47, .98), 1), barber_chair=(barber_chair, 0, 0, (1.12, .66), 1), barber_unit=(mid(barber_unit, -.26), 0, 0, (.54, 2.40), 1), barber_pole=(barber_pole, 0, 0, (.22, .14), 0), souvenirs=(souvenirs, 0, 0, (.48, 1.50), 1), marconi_wall=(marconi_wall, 0, 0, (.26, 1.52), 0), spark_set=(spark_set, 0, 0, (.66, 1.52), 1), kennel=(kennel, 0, 0, (.92, 2.55), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    for n, (f, *r) in LIB.items(): P = f().arrays()[0]; V = P.reshape(-1, 3); print(f'{n:14s} {len(P):6d} tris lo {V.min(0).round(2)} hi {V.max(0).round(2)} foot {r[2]}', '' if np.isfinite(V).all() else 'NAN')
