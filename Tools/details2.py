"""Third set of fittings: bridge and wheelhouse, stacked cargo, Turkish bath, hospital, galley, offices, lifts, personal things. Same conventions as details.py."""
import numpy as np
import labels as LB
from meshlib import *
from props import rb, cushion, legs, PI
from details import Mesh, M_, L, cloth, slab, gear, books, q_
ring = lambda c, r, n=25, ax='x': [(c[0], c[1]+r*np.cos(t), c[2]+r*np.sin(t)) if ax == 'x' else (c[0]+r*np.cos(t), c[1]+r*np.sin(t), c[2]) for t in np.linspace(0, 2*PI, n)[:-1]]
def dial(m, c, r, mat='brass'):                                        # round face looking to +x
    d = Mesh(); d.lathe([(r, 0), (r*1.08, .012), (r*1.05, .035), (r*.94, .035), (r*.93, .022)], mat, n=28); d.disc((0, 0, .022), r*.95, 'china', 28)
    for i in range(12): a = i*PI/6; d.box((.8*r*np.cos(a)-.05*r, .8*r*np.sin(a)-.05*r, .022), (.8*r*np.cos(a)+.05*r, .8*r*np.sin(a)+.05*r, .0235), 'black')
    m.add(d, roty(PI/2), c); m.tube([(c[0]+.026, c[1], c[2]), (c[0]+.026, c[1]+.45*r, c[2]+.5*r)], .012*r/.1, 'black', 5)
# ---- bridge and wheelhouse
def phones():                                                          # four loud-speaking telephones: engine room, crow's nest, forecastle, poop
    m = Mesh(); rb(m, (0, -.72, 0), (.035, .72, .62), 'mahogany', .008)
    for y in (-.54, -.18, .18, .54): h = Mesh(); h.lathe([(.022, 0), (.024, .10), (.045, .17), (.085, .22), (.08, .218), (.04, .165), (0, .1)], 'brass', n=20); rb(m, (.03, y-.1, .12), (.12, y+.1, .5), 'brass', .02); m.add(h, roty(PI/2-.25), (.10, y, .38)); m.cyl((.10, y, .2), (.14, y, .2), .028, 'black', 12); rb(m, (.034, y-.09, .525), (.04, y+.09, .565), 'china', .001); m.tube([(.06, y, .12), (.05, y, 0)], .012, 'brass', 8)
    return m
def flag_locker():
    m = Mesh(); rb(m, (-.17, -.78, 0), (-.15, .78, 1.5), 'oak'); r = q_(8); [rb(m, (-.17, y-.012, .08), (.17, y+.012, 1.5), 'oak', .004) for y in np.linspace(-.78, .78, 9)]; [rb(m, (-.17, -.79, z-.012), (.17, .79, z+.012), 'oak', .004) for z in np.linspace(.08, 1.5, 7)]; rb(m, (-.19, -.82, 1.5), (.2, .82, 1.54), 'oak'); rb(m, (-.16, -.78, 0), (.13, .78, .08), 'oak')
    for i, y in enumerate(np.linspace(-.78, .78, 9)[:-1]+.0975):
        for j, z in enumerate(np.linspace(.08, 1.5, 7)[:-1]+.012):
            if r.random() < .9: c = ('enamel_red', 'enamel_blue', 'gold', 'linen', 'black', 'linen')[r.integers(6)]; m.cyl((-.12, y+r.uniform(-.02, .02), z+.055), (.145+r.uniform(-.03, .01), y, z+.055), .052, c, 12); m.cyl((.05, y, z+.055), (.07, y, z+.055), .056, 'linen', 12)
    return m
def wtd_panel():                                                       # bell push and lever for the watertight doors
    m = Mesh(); rb(m, (0, -.3, 0), (.04, .3, .55), 'mahogany', .01); d = Mesh(); d.lathe([(.12, 0), (.13, .02), (.1, .05), (.03, .06), (0, .06)], 'brass', n=28); m.add(d, roty(PI/2), (.04, -.1, .3)); m.tube([(.09, -.1, .3), (.13, -.1, .44)], .012, 'brass', 8); m.lathe([(0, -.02), (.022, 0), (0, .022)], 'black', (.135, -.1, .455), 12)
    g = Mesh(); g.lathe([(.075, 0), (.08, .03), (.05, .07), (0, .08)], 'brass', n=24); m.add(g, roty(PI/2), (.04, .16, .38)); rb(m, (.04, .06, .12), (.046, .26, .24), 'china', .001); rb(m, (.04, -.24, .07), (.046, .02, .13), 'enamel_red', .001); return m
def chart_table():
    m = Mesh(); rb(m, (-.52, -.85, .84), (.52, .85, .90), 'mahogany'); rb(m, (-.48, -.80, .30), (.46, .80, .84), 'mahogany', .015); [rb(m, (.455, s*.4-.36, z), (.475, s*.4+.36, z+.095), 'mahogany', .006) for s in (-1, 1) for z in (.34, .445, .55, .655, .745)[:4]]; [m.tube([(.475, s*.4+e*.12, z+.05), (.50, s*.4+e*.12, z+.05)], .008, 'brass', 6) for s in (-1, 1) for z in (.34, .445, .55, .655) for e in (-1, 1)]; [rb(m, (x-.04, y-.04, 0), (x+.04, y+.04, .32), 'mahogany') for x in (-.42, .40) for y in (-.74, .74)]
    c = Mesh(); c.box((-.36, -.55, 0), (.36, .55, .002), 'linen'); [c.box((x, -.55, .002), (x+.0015, .55, .0025), 'enamel_blue') for x in np.linspace(-.3, .3, 6)]; [c.box((-.36, y, .002), (.36, y+.0015, .0025), 'enamel_blue') for y in np.linspace(-.45, .45, 8)]; c.tube([(.25, -.5, .003), (.05, -.1, .003), (-.02, .1, .003), (-.05, .5, .003)], .0022, 'enamel_red', 4); m.add(c, rotz(.04), (0, -.1, .901))
    m.tube([(.1, .05, .906), (.0, .12, .906), (.08, .2, .906)], .004, 'brass', 6); m.cyl((-.12, -.3, .912), (-.12, .1, .912), .011, 'mahogany', 10); rb(m, (.2, .3, .903), (.24, .72, .909), 'brass', .002); m.add(books(4, 11), None, (-.33, .68, .9)); return m
def barometer(): m = Mesh(); rb(m, (0, -.09, 0), (.03, .09, .82), 'mahogany', .02); m.lathe([(0, 0), (.16, 0), (.165, .02), (.15, .035)], 'mahogany', n=28) if 0 else None; dial(m, (.03, 0, .22), .12); rb(m, (.03, -.03, .42), (.04, .03, .74), 'china', .002); m.cyl((.046, 0, .45), (.046, 0, .68), .005, 'enamel_red', 6); m.lathe([(0, 0), (.03, .02), (.0, .08)], 'brass', (.02, 0, .82), 12); return m
def voice_pipes(): m = Mesh(); [(m.tube([(.05, y, -.9), (.05, y, .0), (.07, y, .06), (.12, y, .10)], .022, 'brass', 10), m.lathe([(.022, 0), (.045, .05), (.04, .05), (0, .01)], 'brass', (.125, y, .10), 14), rb(m, (0, y-.04, -.5), (.05, y+.04, -.46), 'brass', .004)) for y in (-.15, 0, .15)]; return m
# ---- cargo
def _crate(m, c, s, r):
    x, y, z = c; a, b, h = s; rb(m, (x-a/2+.012, y-b/2+.012, z), (x+a/2-.012, y+b/2-.012, z+h), 'pine', .006)
    for e in (-1, 1): [rb(m, (x-a/2, y+e*b/2-.012*(e > 0)*1-.0 if e > 0 else y-b/2, z+q), (x+a/2, y+b/2 if e > 0 else y-b/2+.012, z+q+.07), 'pine', .003) for q in (.02, h-.09)]; [rb(m, (x+a/2-.012 if e > 0 else x-a/2, y-b/2, z+q), (x+a/2 if e > 0 else x-a/2+.012, y+b/2, z+q+.07), 'pine', .003) for q in (.02, h-.09)]
def _net(m, w, d, h, mat='rope', st_=.3):                              # lashing over a pile
    for y in np.arange(-w/2+.15, w/2, st_*2): m.tube([(-d/2-.02, y, .05), (-d/2-.02, y, h), (0, y, h+.03), (d/2+.02, y, h), (d/2+.02, y, .05)], .012, mat, 6)
    for x in np.arange(-d/2+.2, d/2, st_*2.4): m.tube([(x, -w/2-.02, .05), (x, -w/2-.02, h), (x, 0, h+.035), (x, w/2+.02, h), (x, w/2+.02, .05)], .012, mat, 6)
MARKS = ('southampton', 'newyork', 'fragile', 'sideup', 'coffee', 'tea', 'books_', 'wine', 'lace', 'machinery', 'number', 'burgee')
def marks(m, x, y, z, a, b, t, out, top, q):                           # shippers' marks on the faces of a crate that can be seen
    for on, c, n, w in ((out[0], (x+.012, y+b/2, z+t*.5), (-1, 0, 0), b), (out[1], (x+a-.012, y+b/2, z+t*.5), (1, 0, 0), b), (out[2], (x+a/2, y+.012, z+t*.5), (0, -1, 0), a), (out[3], (x+a/2, y+b-.012, z+t*.5), (0, 1, 0), a)):
        if on and q.random() < .75: LB.stick(m, c, n, min(w*.66, t*1.1), MARKS[q.integers(len(MARKS))], q.uniform(-.03, .03))
def crate_stack(sd=1, d=2.2, w=2.6, h=1.75):
    m = Mesh(); r = q_(sd); q2 = q_(sd+50); H = []; z = 0
    while z < h-.45:
        t = r.uniform(.45, .68); t = min(t, h-z); x = -d/2; nx = 2 if t > .5 else 3
        for i in range(nx):
            y = -w/2; ny = r.integers(3, 5)
            for j in range(ny): _crate(m, (x+d/nx/2, y+w/ny/2, z), (d/nx-.03-r.uniform(0, .04), w/ny-.03-r.uniform(0, .05), t-(r.uniform(0, .08) if z+t > h-.4 else 0)), r); marks(m, x, y, z, d/nx, w/ny, t, (i == 0, i == nx-1, j == 0, j == ny-1), z+t > h-.4, q2); y += w/ny
            x += d/nx
        z += t
    _net(m, w, d, z); m.col = [(-d/2, -w/2, 0, d/2, w/2, z)]; return m
def cask_row():
    m = Mesh(); prof = [(0, .0), (.27, 0), (.285, .02), (.33, .22), (.35, .45), (.33, .68), (.285, .88), (.27, .90), (0, .88)]
    def cask(x, y, z):
        c = Mesh(); c.lathe(prof, 'oak', n=22); [c.lathe([(a, b), (a+.008, b+.02), (a2, b+.05)], 'iron', n=22) for a, b, a2 in ((.292, .05, .305), (.338, .24, .343), (.347, .60, .338), (.303, .80, .292))]; m.add(c, roty(PI/2), (x, y, z))
    for x in (-1.0, .05): [cask(x, y, .37) for y in (-1.1, -.37, .37, 1.1)]; [cask(x, y, .99) for y in (-.74, 0, .74)]
    [rb(m, (x-.05, -1.55, 0), (x+.05, 1.55, .10), 'pine') for x in (-.8, -.3, .25, .75)]; [slab(m, [(x-.05, s*1.44, .02), (x+.05, s*1.44, .02), (x+.05, s*1.6, .02), (x-.05, s*1.6, .02)][::s], [(x-.05, s*1.5, .3), (x+.05, s*1.5, .3), (x+.05, s*1.6, .3), (x-.05, s*1.6, .3)][::s], 'pine') for x in (-.8, .75) for s in (-1, 1)]; m.col = [(-1.02, -1.5, 0, 1.0, 1.5, .72), (-1.02, -1.1, .72, 1.0, 1.1, 1.32)]; return m
def _bale(m, x, y, z, a, b, h, r):                                     # pressed bale: bulging between its iron bands
    U = np.linspace(-a/2, a/2, 25); bulge = lambda u: .012+.022*abs(np.cos(PI*(u/a*3))); c = [(-1, -1), (-.9, -1), (0, -1.03), (.9, -1), (1, -1), (1, -.9), (1.03, 0), (1, .9), (1, 1), (.9, 1), (0, 1.03), (-.9, 1), (-1, 1), (-1, .9), (-1.03, 0), (-1, -.9), (-1, -1)]
    G = [[(x+u, y+p*(b/2-.03+bulge(u)), z+h/2+q*(h/2-.03+bulge(u))) for p, q in c] for u in U]; m.grid(G, 'canvas', closed=True)
    for u, s in ((U[0], -1), (U[-1], 1)): cushion(m, (x+u-.03, y-b/2+.02, z+.02), (x+u+.03, y+b/2-.02, z+h-.02), 'canvas')
    [m.tube([(x+u, y+p*(b/2-.012), z+h/2+q*(h/2-.012)) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .009, 'iron', 5, closed=True) for u in (-a/3*.5*1.0-a/6*0, a/6)]
def bales(sd=2):
    m = Mesh(); r = q_(sd)
    for k, z in enumerate((0, .56, 1.12)):
        for i, x in enumerate((-.55, .55)):
            for y in ((-.8, 0, .8) if k < 2 else (-.4, .4)):
                a, b = 1.04, .74; e = r.uniform(-.02, .02); _bale(m, x, y+e, z, a, b, .55, r); LB.stick(m, (x+np.sign(x)*(a/2+.032), y+e, z+.28), (np.sign(x), 0, 0), .50, ('cotton', 'number', 'southampton', 'cotton')[int(i*3+k+y*2.6) % 4])
    m.col = [(-1.07, -1.2, 0, 1.07, 1.2, 1.12), (-1.07, -.8, 1.12, 1.07, .8, 1.7)]; return m
def sack_pile(sd=4):
    m = Mesh(); r = q_(sd)
    for k in range(5):
        n = 5-k//2
        for i in range(n):
            for j in range(2): x, y = (j-.5)*.92+r.uniform(-.04, .04), (i-(n-1)/2)*.46+r.uniform(-.03, .03); b = Mesh(); cushion(b, (-.46, -.25, 0), (.46, .25, .22), 'canvas'); b.tube([(.43, 0, .11), (.52, 0, .13)], .05, 'canvas', 8); m.add(b, rotz((0 if j else PI)+r.uniform(-.09, .09)), (x, y, .19*k))
    m.col = [(-.95, -1.15, 0, .95, 1.15, .5), (-.92, -.9, .5, .92, .9, 1.0)]; return m
def tea_chest(): m = Mesh(); rb(m, (-.24, -.24, 0), (.24, .24, .50), 'pine', .004); [rb(m, a, b, 'steel', .002) for sx in (-1, 1) for sy in (-1, 1) for a, b in ((tuple(np.minimum((sx*.246, sy*.246, 0), (sx*.20, sy*.20, 0))), tuple(np.maximum((sx*.246, sy*.246, .504), (sx*.20, sy*.20, .504)))),)]; LB.stick(m, (0, .2405, .25), (0, 1, 0), .38, 'tea'); LB.stick(m, (.2405, 0, .25), (1, 0, 0), .38, 'tea'); LB.stick(m, (-.2405, 0, .25), (-1, 0, 0), .30, 'southampton'); LB.stick(m, (0, -.2405, .25), (0, -1, 0), .26, 'number'); return m
# ---- halls
def lift_gate():                                                       # electric lift: carved surround, folding brass gate, lit cage behind it
    m = Mesh(); w, h = .62, 2.1; m.box((0, -w, 0), (.012, w, h), 'mahogany'); [m.box((.012, -w+.12+k*.42, .9), (.02, -w+.40+k*.42, 1.95), 'mirror') for k in range(3)]; [rb(m, (0, s*(w+.07)-.07, 0), (.12, s*(w+.07)+.07, h+.02), 'oak', .015) for s in (-1, 1)]; rb(m, (0, -w-.14, h), (.14, w+.14, h+.12), 'oak', .02); rb(m, (.0, -.16, h+.12), (.05, .16, h+.22), 'oak', .02) if 0 else None
    for y in np.linspace(-w+.03, w-.03, 13): m.cyl((.075, y, .03), (.075, y, h-.02), .009, 'brass', 6)
    for i, y in enumerate(np.linspace(-w+.03, w-.03, 13)[:-1]):
        for z in np.arange(.15, h-.2, .32): m.tube([(.075, y, z), (.075, y+.0967, z+.16), (.075, y, z+.32)], .0045, 'brass', 4)
    rb(m, (.05, -w, 0), (.10, w, .025), 'brass', .004); rb(m, (.05, -w, h-.03), (.10, w, h), 'brass', .004); m.lathe([(0, 0), (.09, .01), (.11, .05), (.10, .06)], 'lamp_dim', (.055, 0, h-.12), 18) if 0 else None; rb(m, (.10, w+.03, 1.05), (.13, w+.11, 1.25), 'brass', .006); m.cyl((.13, w+.07, 1.18), (.14, w+.07, 1.18), .014, 'china', 12); m.cyl((.13, w+.07, 1.11), (.14, w+.07, 1.11), .014, 'black', 12); return m
def letter_box(): m = Mesh(); rb(m, (0, -.17, 0), (.14, .17, .62), 'brass', .02); rb(m, (.138, -.12, .46), (.145, .12, .49), 'black', .002); rb(m, (.138, -.13, .1), (.146, .13, .36), 'china', .003); [m.cyl((.14, .13*s, .55), (.146, .13*s, .55), .008, 'steel', 8) for s in (-1, 1)]; rb(m, (0, -.19, .62), (.16, .19, .65), 'brass', .01); return m
def fountain(): m = Mesh(); rb(m, (0, -.26, 0), (.05, .26, .85), 'marble', .02); m.lathe([(.03, -.12), (.10, -.06), (.20, .02), (.21, .05), (.17, .04), (0, -.02)], 'marble', (.12, 0, .22), 26); m.tube([(.05, 0, .52), (.12, 0, .54), (.15, 0, .48)], .014, 'brass', 10); m.lathe([(0, 0), (.03, 0), (.02, .03), (0, .035)], 'brass', (.10, 0, .55), 12); m.tube(ring((.05, 0, .62), .12), .012, 'gilt', 6, closed=True); m.lathe([(0, 0), (.028, 0), (.035, .07), (.031, .07), (.02, .01)], 'silver', (.13, .14, .27), 14); return m
# ---- Turkish bath
def moor_lamp():                                                       # pierced bronze lamp on chains; origin at the ceiling
    m = Mesh(); m.lathe([(.07, 0), (.06, -.03), (.0, -.05)][::-1], 'bronze', n=20); [m.tube([(.0, 0, -.04), (.15*np.cos(a), .15*np.sin(a), -.38)], .005, 'bronze', 5) for a in (0, PI2, 2*PI2, 3*PI2)]; m.lathe([(0, -.86), (.02, -.82), (.05, -.76), (.14, -.66), (.16, -.56)], 'bronze', n=16); m.lathe([(.158, -.56), (.158, -.44)], 'lamp_dim', n=16); [m.box((.158*np.cos(a)-.008, .158*np.sin(a)-.008, -.57), (.158*np.cos(a)+.008, .158*np.sin(a)+.008, -.43), 'bronze') for a in np.linspace(0, 2*PI, 16, endpoint=False)]; m.lathe([(.17, -.44), (.17, -.42), (.12, -.36), (.03, -.30), (0, -.27)], 'bronze', n=16); return m
PI2 = PI/2
def massage_slab(): m = Mesh(); [rb(m, (x-.12, -.30, 0), (x+.12, .30, .70), 'marble', .02) for x in (-.62, .62)]; rb(m, (-1.0, -.38, .70), (1.0, .38, .78), 'marble', .02); cushion(m, (-.96, -.2, .775), (-.70, .2, .85), 'linen'); b = Mesh(); cushion(b, (-.2, -.26, 0), (.2, .26, .07), 'linen'); m.add(b, rotz(.1), (.6, 0, .78)); m.lathe([(0, .0), (.10, 0), (.13, .16), (.12, .16), (.09, .02), (0, .02)], 'copper', (.1, .22, .78), 20); return m
# ---- hospital
def hosp_bed():
    m = Mesh(); [m.tube([(x, -.42, 0), (x, -.42, H), (x, -.36, H+.06), (x, .36, H+.06), (x, .42, H), (x, .42, 0)], .017, 'paint_white', 8) for x, H in ((-.98, 1.05), (.98, .85))]; [m.cyl((x, y, .5), (x, y, H+.05), .008, 'paint_white', 6) for x, H in ((-.98, 1.05), (.98, .85)) for y in np.linspace(-.3, .3, 5)]; [m.cyl((-.98, y, .42), (.98, y, .42), .018, 'paint_white', 8) for y in (-.40, .40)]
    __import__('bedding').bedding(m, -.95, .95, -.385, .385, .43, .15, 'blanket', True, (.16, .16), sd=7, clear=.018); rb(m, (.99, -.12, .6), (1.0, .12, .85), 'paper', .001); return m
def med_cabinet():
    m = Mesh(); rb(m, (-.20, -.5, .0), (-.18, .5, 1.85), 'paint_white'); [rb(m, (-.2, s*.49-.015, 0), (.2, s*.49+.015, 1.85), 'paint_white', .005) for s in (-1, 1)]; [rb(m, (-.2, -.5, z), (.2, .5, z+.02), 'paint_white', .005) for z in (.08, .72, 1.08, 1.44, 1.83)]; rb(m, (.18, -.48, .10), (.2, .48, .72), 'paint_white', .01); m.quad((.198, -.47, .74), (.198, .47, .74), (.198, .47, 1.83), (.198, -.47, 1.83), 'crystal'); [rb(m, (.19, y-.015, .74), (.205, y+.015, 1.83), 'paint_white', .004) for y in (-.47, 0, .47)]; r = q_(7)
    for z in (.74, 1.10, 1.46):
        for y in np.arange(-.42, .43, .085): h = r.uniform(.10, .24); m.lathe([(0, 0), (.028, 0), (.03, .01), (.03, h*.7), (.012, h*.8), (.012, h), (0, h)], ('bottle', 'china', 'copper', 'glassy', 'bottle')[r.integers(5)], (r.uniform(-.1, .08), y, z), 10)
    rb(m, (.205, .04, 1.2), (.215, .06, 1.3), 'brass', .003); m.box((.2005, -.06, .36), (.2015, .06, .40), 'enamel_red'); m.box((.2005, -.02, .32), (.2015, .02, .44), 'enamel_red'); return m
def exam_table(): m = Mesh(); [m.tube([(x, s*.27, 0), (x, s*.27, .72)], .018, 'paint_white', 8) for x in (-.75, .1, .75) for s in (-1, 1)]; [m.cyl((-.75, s*.27, .25), (.75, s*.27, .25), .012, 'paint_white', 6) for s in (-1, 1)]; rb(m, (-.9, -.32, .72), (.35, .32, .76), 'paint_white'); cushion(m, (-.55, -.31, .75), (.9, .31, .84), 'leather_brown'); q = Mesh(); cushion(q, (-.45, -.31, 0), (0, .31, .09), 'leather_brown'); m.add(q, roty(.5), (-.52, 0, .76)); return m
# ---- galley and pantries
def oven():                                                            # baker's ovens: brick front with iron doors
    m = Mesh(); rb(m, (-.55, -1.25, 0), (.50, 1.25, 2.05), 'brick', .01); rb(m, (.49, -1.28, 0), (.54, 1.28, .10), 'iron'); rb(m, (.49, -1.28, 1.98), (.56, 1.28, 2.08), 'iron')
    for y in (-.8, 0, .8):
        for z, h in ((1.15, .55), (.45, .45)): rb(m, (.50, y-.36, z), (.55, y+.36, z+h), 'iron', .015); m.tube([(.55, y-.2, z+h*.55), (.60, y-.2, z+h*.55), (.60, y+.2, z+h*.55), (.55, y+.2, z+h*.55)], .011, 'steel', 6); [m.cyl((.55, y-.33, z+q*h), (.57, y-.33, z+q*h), .025, 'steel', 10) for q in (.2, .8)]
        rb(m, (.50, y-.18, .16), (.535, y+.18, .36), 'iron', .01); m.box((.535, y-.12, .24), (.537, y+.12, .27), 'fire_dim'); dial(m, (.5, y+.25, 1.84), .055)
    m.col = [(-.55, -1.25, 0, .56, 1.25, 2.05)]; return m
def sink(): m = Mesh(); [rb(m, (x-.03, y-.03, 0), (x+.03, y+.03, .45), 'pine') for x in (-.25, .25) for y in (-.85, 0, .85)]; [(rb(m, (-.32, y-.42, .45), (.32, y+.42, .50), 'steel'), [rb(m, a, b, 'steel', .008) for a, b in (((-.32, y-.42, .5), (-.28, y+.42, .9)), ((.28, y-.42, .5), (.32, y+.42, .9)), ((-.28, y-.42, .5), (.28, y-.38, .9)), ((-.28, y+.38, .5), (.28, y+.42, .9)))]) for y in (-.44, .44)]; m.box((-.28, .06, .80), (.28, .82, .802), 'glassy'); rb(m, (-.36, -.9, .9), (-.30, .9, 1.25), 'tile_white', .004); [(m.tube([(-.30, y, 1.08), (-.16, y, 1.12), (-.12, y, 1.02)], .014, 'brass', 8), m.cyl((-.22, y-.04, 1.15), (-.22, y+.04, 1.15), .008, 'brass', 6)) for y in (-.55, -.33, .33, .55)]; return m
def kettles():                                                         # steam-jacketed copper boilers
    m = Mesh()
    for y in (-.55, .55): m.lathe([(0, .30), (.18, .32), (.36, .48), (.42, .72), (.42, .92), (.45, .94), (.45, .97), (.40, .97)], 'copper', (0, y, 0), 32); m.lathe([(.44, .97), (.40, 1.03), (.20, 1.12), (.03, 1.15), (.03, 1.19), (0, 1.20)], 'copper', (0, y, 0), 32); [m.tube([(.30*np.cos(a), y+.30*np.sin(a), .42), (.36*np.cos(a), y+.36*np.sin(a), 0)], .025, 'iron', 8) for a in (.6, 2.2, 3.8, 5.4)]; m.tube([(.38, y, .52), (.50, y, .52), (.50, y, .44)], .020, 'brass', 8); m.cyl((.46, y-.05, .57), (.46, y+.05, .57), .008, 'brass', 6); m.tube([(-.42, y, .75), (-.55, y, .75), (-.55, y, 1.6)], .022, 'steel_white', 8)
    m.tube([(-.55, -.9, 1.6), (-.55, .9, 1.6)], .03, 'steel_white', 8); return m
def mixer(): m = Mesh(); rb(m, (-.35, -.45, 0), (.35, .45, .10), 'iron', .02); [rb(m, (-.10, s*.42-.04, .1), (.10, s*.42+.04, 1.0), 'steel_grey', .02) for s in (-1, 1)]; a = np.linspace(PI, 2*PI, 15); m.grid([[(.30*np.cos(t), y, .92+.34*np.sin(t)) for t in a] for y in (-.36, .36)], 'steel', flip=True); m.grid([[(.29*np.cos(t), y, .92+.33*np.sin(t)) for t in a] for y in (-.36, .36)], 'steel'); [m.quads([[(0, s*.36, .92), (.30*np.cos(p), s*.36, .92+.34*np.sin(p)), (.30*np.cos(q), s*.36, .92+.34*np.sin(q)), (0, s*.36, .92)][::k] for p, q in zip(a[:-1], a[1:]) for k in (1, -1)], 'steel') for s in (-1, 1)]; cushion(m, (-.22, -.33, .72), (.22, .33, .95), 'crust'); m.cyl((0, -.5, .92), (0, .62, .92), .025, 'steel', 10); gear(m, (0, .52, .92), .24, .04, 24, 'iron', 'y'); m.cyl((0, -.62, .4), (0, -.46, .4), .16, 'iron', 20); return m
def plate_rack(): m = Mesh(); [rb(m, (0, s*.68-.015, 0), (.28, s*.68+.015, .75), 'pine', .004) for s in (-1, 1)]; [[rb(m, (x, -.68, z), (x+.02, .68, z+.03), 'pine', .003) for x in (.02, .24)] for z in (.02, .38)]; [(m.lathe([(0, 0), (.08, .003), (.13, .018), (.13, .022), (.08, .008)], 'china', n=20)) for _ in ()]; p = Mesh(); p.lathe([(0, .004), (.07, 0), (.125, .016), (.125, .019), (.07, .006), (0, .008)], 'china', n=18); [m.add(p, rotx(PI/2), (.14, y, z+.155)) for z in (.02, .38) for y in np.arange(-.62, .63, .048)]; rb(m, (0, -.72, .75), (.3, .72, .78), 'pine'); return m
def hot_press(): m = Mesh(); rb(m, (-.38, -1.0, .08), (.36, 1.0, .88), 'steel', .01); rb(m, (-.42, -1.04, .88), (.42, 1.04, .93), 'steel', .012); [rb(m, (.355, y-.32, .16), (.375+.01*(i % 2), y+.32, .80), 'steel', .008) for i, y in enumerate((-.65, 0, .65))]; [m.cyl((.39, y+.24, .42), (.39, y+.24, .56), .010, 'brass', 8) for y in (-.65, 0, .65)]; [rb(m, (x-.04, y-.04, 0), (x+.04, y+.04, .08), 'iron') for x in (-.3, .3) for y in (-.9, .9)]; [m.lathe([(0, 0), (.12, 0), (.15, .12), (.155, .13), (.0, .20), (.0, .21)], 'silver', (0, y, .93), 24) for y in (-.7, -.3)]; return m
def ice_box(): m = Mesh(); rb(m, (-.35, -.65, .06), (.33, .65, 1.75), 'oak', .015); [rb(m, (.32, y-.29, z), (.365, y+.29, z+h), 'oak', .012) for y in (-.32, .32) for z, h in ((.14, .86), (1.06, .60))]; [(rb(m, (.36, y+.18, z), (.39, y+.27, z+.05), 'brass', .006), [rb(m, (.355, y-.31, z+q), (.375, y-.2, z+q+.03), 'brass', .004) for q in (-.2, .2)]) for y in (-.32, .32) for z in (.55, 1.34)]; rb(m, (-.38, -.69, 1.75), (.38, .69, 1.80), 'oak', .015); rb(m, (-.33, -.63, 0), (.29, .63, .06), 'black'); return m
# ---- offices, post, crew
def key_board():
    m = Mesh(); rb(m, (0, -.5, 0), (.03, .5, .75), 'mahogany', .008); r = q_(13)
    for z in np.linspace(.66, .10, 6):
        for y in np.linspace(-.44, .44, 12):
            m.cyl((.03, y, z), (.05, y, z), .004, 'brass', 5); m.box((.0301, y-.014, z+.012), (.031, y+.014, z+.026), 'china')
            if r.random() < .8: m.tube([(.046, y+.009*np.cos(t), z-.012+.012*np.sin(t)) for t in np.linspace(0, 2*PI, 8)[:-1]], .002, 'steel', 4, closed=True); m.box((.044, y-.002, z-.062), (.048, y+.002, z-.022), 'steel'); m.box((.044, y, z-.062), (.048, y+.012, z-.05), 'steel')
    return m
def typewriter():
    m = Mesh(); slab(m, [(-.16, -.19, .10), (-.02, -.19, .10), (-.02, .19, .10), (-.16, .19, .10)], [(-.18, -.20, 0), (.18, -.20, 0), (.18, .20, 0), (-.18, .20, 0)], 'black') if 0 else rb(m, (-.18, -.20, .0), (.18, .20, .03), 'black', .01); rb(m, (-.16, -.18, .03), (.0, .18, .15), 'black', .02); m.cyl((-.10, -.24, .20), (-.10, .24, .20), .022, 'black', 16); [m.cyl((-.10, s*.24, .20), (-.10, s*.27, .20), .026, 'black', 14) for s in (-1, 1)]; m.tube([(-.10, .22, .22), (-.02, .27, .24)], .006, 'steel', 6); m.box((-.135, -.13, .20), (-.13, .13, .42), 'paper')
    for i in range(4): [m.lathe([(0, 0), (.010, 0), (.011, .003), (0, .004)], 'china', (.02+.038*i, y+.009*i, .10-.02*i), 10) or m.cyl((.02+.038*i, y+.009*i, .03), (.02+.038*i, y+.009*i, .10-.02*i), .002, 'steel', 4) for y in np.linspace(-.155, .13, 10)]
    m.cyl((.165, -.09, .03), (.165, .09, .03), .008, 'black', 8); return m
def grille():                                                          # office counter with brass grille
    m = Mesh(); rb(m, (-.28, -1.1, 0), (.22, 1.1, 1.0), 'mahogany', .015); rb(m, (-.32, -1.14, 1.0), (.30, 1.14, 1.05), 'marble_dark', .012); [rb(m, (.215, y-.24, .15), (.235, y+.24, .85), 'mahogany', .012) for y in (-.8, -.27, .27, .8)]; [m.cyl((.05, y, 1.05), (.05, y, 1.95), .018, 'brass', 10) for y in (-1.08, -.36, .36, 1.08)]; [m.cyl((.05, -1.08, z), (.05, 1.08, z), .014, 'brass', 8) for z in (1.93,)]; m.cyl((.05, -1.08, 1.42), (.05, -.36, 1.42), .010, 'brass', 8); m.cyl((.05, .36, 1.42), (.05, 1.08, 1.42), .010, 'brass', 8)
    for y in np.arange(-1.02, 1.05, .06): m.cyl((.05, y, 1.05 if abs(y) > .36 else 1.45), (.05, y, 1.93), .005, 'brass', 5)
    m.cyl((.05, -.36, 1.45), (.05, .36, 1.45), .010, 'brass', 8); m.lathe([(0, 0), (.03, 0), (.035, .02), (.01, .05), (0, .055)], 'brass', (.2, .5, 1.05), 14); m.col = [(-.32, -1.14, 0, .30, 1.14, 1.05), (.02, -1.1, 1.05, .08, 1.1, 1.95)]; return m
def sort_table():
    m = Mesh(); rb(m, (-.5, -1.2, .82), (.5, 1.2, .87), 'pine'); [rb(m, (x-.04, y-.04, 0), (x+.04, y+.04, .82), 'pine') for x in (-.42, .42) for y in (-1.1, 1.1)]; [rb(m, a, b, 'pine', .004) for a, b in (((-.5, -1.2, .87), (-.48, 1.2, .97)), ((.48, -1.2, .87), (.5, 1.2, .97)), ((-.5, -1.2, .87), (.5, -1.18, .97)), ((-.5, 1.18, .87), (.5, 1.2, .97)))]; r = q_(6); b = Mesh(); b.box((-.06, -.09, 0), (.06, .09, .004), 'paper'); c = Mesh(); c.box((-.055, -.08, 0), (.055, .08, .003), 'china')
    for i in range(110): m.add(b if i % 3 else c, rotz(r.uniform(0, 6.28))@rotx(r.uniform(-.12, .12)), (r.normal(0, .14), r.normal((-.5, .45)[i % 2], .22), .885+.0011*i*(.4 if i < 40 else .8)))
    for y in (-.95, .92): [m.add(b, None, (-.3, y, .872+.0042*k)) for k in range(18)]; m.tube([(-.36, y, .95), (-.24, y, .95)], .003, 'rope', 4)
    return m
def clothesline():                                                     # washing on a line between two hooks, against the wall
    m = Mesh(); P = [(.10, y, -.10*np.cos(y/1.05*PI/2)) for y in np.linspace(-1.05, 1.05, 13)]; m.tube(P, .004, 'rope', 5); [m.tube([(0, s*1.05, .04), (.10, s*1.05, 0)], .007, 'iron', 6) for s in (-1, 1)]
    for y, w, h, mat in ((-.72, .36, .55, 'linen'), (-.22, .42, .70, 'blanket'), (.28, .30, .42, 'linen'), (.70, .34, .62, 'canvas')): cloth(m, (.10, y-w/2), (.10, y+w/2), -.10-h, -.09, mat, .016, 3, (1, 0), 18)
    return m
def concertina(): m = Mesh(); [m.lathe([(0, 0), (.09, 0), (.09, .035), (0, .035)], 'mahogany', (0, 0, z), 6) for z in (0, .12)]; m.lathe([(.085, .035), (.075, .045), (.086, .055), (.075, .065), (.086, .075), (.075, .085), (.086, .095), (.075, .105), (.085, .12)], 'leather_red', n=6); return m.add(Mesh()) or m
# ---- personal things
def shaving_set(): m = Mesh(); m.lathe([(0, 0), (.035, 0), (.04, .06), (.036, .06), (.03, .01), (0, .01)], 'china', (0, 0, 0), 18); m.lathe([(.012, .02), (.016, .07), (.010, .09), (.02, .12), (0, .125)], 'mahogany', (.01, 0, 0), 12); m.tube([(.07, -.07, .008), (.07, .02, .008)], .007, 'mahogany', 6); rb(m, (.066, .0, .004), (.072, .10, .02), 'steel', .001); rb(m, (-.08, .05, 0), (-.02, .13, .03), 'silver', .008); return m
def jewel_box(): m = Mesh(); rb(m, (-.09, -.13, 0), (.09, .13, .08), 'walnut', .006); q = Mesh(); rb(q, (0, -.13, 0), (.18, .13, .03), 'walnut', .006); q.box((.01, -.12, -.001), (.17, .12, 0), 'velvet_red'); m.add(q, roty(-1.9), (-.09, 0, .085)); m.box((-.08, -.12, .08), (.08, .12, .081), 'velvet_red'); m.tube([(.04*np.cos(t)-.01, .07*np.sin(t), .086) for t in np.linspace(0, 2*PI, 22)[:-1]], .004, 'china', 6, closed=True); m.lathe([(.008, 0), (.011, .003), (.008, .006)], 'gilt', (.05, -.08, .082), 12); return m
def slippers(): m = Mesh(); [(cushion(m, (-.13, s*.07-.045, 0), (.13, s*.07+.045, .025), 'leather_brown'), cushion(m, (.0, s*.07-.048, .01), (.135, s*.07+.048, .075), 'velvet_red')) for s in (-1, 1)]; return m
def pipe_set(): m = Mesh(); m.lathe([(0, 0), (.045, 0), (.045, .09), (.05, .095), (.04, .11), (0, .115)], 'copper', (0, -.06, 0), 18); m.tube([(.0, .05, .02), (.02, .10, .02), (.03, .15, .03)], [.007, .006, .008], 'black', 7); m.lathe([(0, 0), (.016, .004), (.019, .035), (.014, .036), (0, .02)], 'mahogany', (0, .04, 0), 14); rb(m, (.05, -.02, 0), (.085, .03, .012), 'enamel_red', .002); return m
def toy_top(): m = Mesh(); t = Mesh(); t.lathe([(0, 0), (.006, .01), (.05, .05), (.055, .06), (.045, .07), (.012, .078), (.008, .13), (0, .135)], 'enamel_red', n=22); t.lathe([(.0515, .052), (.0565, .06), (.0515, .064)], 'gold', n=22); m.add(t, roty(.95), (0, 0, .045)); return m
def doll(): m = Mesh(); m.lathe([(.09, 0), (.07, .08), (.035, .16), (.045, .22), (.02, .245)], 'curtain_red', n=18); m.lathe([(0, .235), (.035, .25), (.045, .285), (.035, .32), (0, .335)], 'porcelain', n=16); m.lathe([(.047, .28), (.049, .31), (.03, .34), (0, .345)], 'leather_brown', (-.008, 0, 0), 16); [m.tube([(0, s*.04, .215), (.03, s*.075, .16), (.06, s*.06, .12)], [.014, .012, .010], 'curtain_red', 7) for s in (-1, 1)]; return m
def pram(): m = Mesh(); a = np.linspace(PI, 2*PI, 13); m.grid([[(.38*np.cos(t), y, .78+.30*np.sin(t)*1.0) for t in a] for y in (-.19, .19)], 'black', flip=True); m.grid([[(.37*np.cos(t), y, .78+.29*np.sin(t)) for t in a] for y in (-.19, .19)], 'linen'); [m.quads([[(0, s*.19, .78), (.38*np.cos(p), s*.19, .78+.30*np.sin(p)), (.38*np.cos(q), s*.19, .78+.30*np.sin(q)), (0, s*.19, .78)][::k] for p, q in zip(a[:-1], a[1:]) for k in (1, -1)], 'black') for s in (-1, 1)]; h = np.linspace(PI/2, PI, 8); [m.grid([[(-.02+.36*np.cos(t)*k, y, .78+.36*np.sin(t)*k) for t in h] for y in (-.2, .2)], 'canvas') for k in (1,)]; [(m.tube(ring((0, 0, 0), .24, 25)[0:0] or [(x+R*np.cos(t), s*.23, R+R*np.sin(t)) for t in np.linspace(0, 2*PI, 25)[:-1]], .010, 'black', 6, closed=True), [m.tube([(x, s*.23, R), (x+R*np.cos(t), s*.23, R+R*np.sin(t))], .003, 'steel', 4) for t in np.linspace(0, 2*PI, 10)[:-1]]) for x, R in ((-.28, .24), (.30, .18)) for s in (-1, 1)]; [m.cyl((x, -.24, R), (x, .24, R), .008, 'steel', 6) for x, R in ((-.28, .24), (.30, .18))]; [m.tube([(-.28, s*.16, .24), (0, s*.17, .42), (.30, s*.16, .18)], .010, 'steel', 6) for s in (-1, 1)]; m.tube([(-.34, -.19, .78), (-.62, -.19, .98), (-.62, .19, .98), (-.34, .19, .78)], .011, 'steel', 7); cushion(m, (-.30, -.17, .62), (.30, .17, .76), 'linen'); return m
def bath_mat(): m = Mesh(); rb(m, (-.28, -.42, 0), (.28, .42, .018), 'cork', .004); return m
def shelf_glass(): m = Mesh(); rb(m, (0, -.3, 0), (.13, .3, .012), 'glassy', .003); [m.tube([(0, s*.24, -.04), (.11, s*.24, -.005)], .006, 'brass', 6) for s in (-1, 1)]; m.add(shaving_set(), None, (.07, -.17, .012)); m.lathe([(0, 0), (.03, 0), (.032, .09), (.029, .09), (.026, .01), (0, .01)], 'crystal', (.06, .08, .012), 14); [m.tube([(.06, .08, .02), (.075, .08+e*.03, .14)], .004, 'china', 5) for e in (-1, 1)]; m.lathe([(0, 0), (.022, 0), (.022, .08), (.008, .1), (.01, .13), (0, .13)], 'bottle', (.06, .2, .012), 12); return m
def chess(): m = Mesh(); [m.box((-.16+.04*i, -.16+.04*j, 0), (-.12+.04*i, -.12+.04*j, .012), 'black' if (i+j) % 2 else 'china') for i in range(8) for j in range(8)]; r = q_(9); [m.lathe([(0, 0), (.012, 0), (.005, .012), (.006, .025+.02*r.random()), (.009, .035+.02*r.random()), (0, .06)], 'mahogany' if k < 9 else 'pine', (-.14+.04*r.integers(8), -.14+.04*r.integers(8), .012), 8) for k in range(18)]; return m
def dplate(): m = Mesh(); m.lathe([(0, .003), (.07, 0), (.085, .004), (.125, .02), (.125, .024), (.08, .009), (0, .009)], 'china', n=28); m.lathe([(.1105, .0185), (.1155, .0213), (.1165, .0213)], 'gilt', n=28); cushion(m, (-.035, -.05, .009), (.035, .05, .05), 'linen', n=6); return m
def wine(): m = Mesh(); m.lathe([(0, 0), (.032, .001), (.006, .008), (.005, .075), (.022, .092), (.034, .125), (.033, .165), (.0315, .165), (.032, .126), (.02, .096), (0, .09)], 'crystal', n=16); return m
LIB = dict(wine=(wine, .16, .0001, (.08, .08), 1), phones=(phones, 0, 0, (.34, 1.5), 0), flag_locker=(flag_locker, 0, 0, (.4, 1.64), 1), wtd_panel=(wtd_panel, 0, 0, (.15, .62), 0), chart_table=(chart_table, 0, 0, (1.08, 1.72), 1), barometer=(barometer, 0, 0, (.08, .3), 0), voice_pipes=(voice_pipes, 0, 0, (.16, .4), 0),
    crate_stack=(crate_stack, 0, 0, (2.3, 2.7), 1), crate_stack2=(L(crate_stack, 5, 1.7, 2.1, 1.5), 0, 0, (1.8, 2.2), 1), cask_row=(cask_row, 0, 0, (2.05, 3.2), 1), bales=(bales, 0, 0, (2.2, 2.5), 1), tea_chest=(tea_chest, 28, .11, (.5, .5), 1),
    lift_gate=(lift_gate, 0, 0, (.16, 1.55), 0), letter_box=(letter_box, 0, 0, (.18, .4), 0), fountain=(fountain, 0, 0, (.36, .54), 0), moor_lamp=(moor_lamp, 0, 0, (.34, .34), 0), massage_slab=(massage_slab, 0, 0, (2.02, .78), 1),
    hosp_bed=(hosp_bed, 0, 0, (2.02, .9), 1), med_cabinet=(med_cabinet, 0, 0, (.42, 1.02), 1), exam_table=(exam_table, 0, 0, (1.85, .66), 1), oven=(oven, 0, 0, (1.12, 2.6), 1), sink=(sink, 0, 0, (.72, 1.82), 1), kettles=(kettles, 0, 0, (1.12, 2.05), 1), mixer=(mixer, 0, 0, (.75, 1.3), 1), plate_rack=(plate_rack, 0, 0, (.32, 1.46), 0), hot_press=(hot_press, 0, 0, (.86, 2.1), 1), ice_box=(ice_box, 0, 0, (.8, 1.4), 1),
    key_board=(key_board, 0, 0, (.07, 1.02), 0), typewriter=(typewriter, 12, .01, (.38, .56), 1), grille=(grille, 0, 0, (.64, 2.3), 1), sort_table=(sort_table, 0, 0, (1.02, 2.42), 1), clothesline=(clothesline, 0, 0, (.2, 2.15), 0), concertina=(concertina, 1.4, .003, (.2, .2), 1),
    shaving_set=(shaving_set, .5, .0003, (.18, .22), 1), jewel_box=(jewel_box, 1.2, .004, (.3, .28), 1), pipe_set=(pipe_set, .4, .0004, (.16, .3), 1), toy_top=(toy_top, .2, .0004, (.16, .14), 1), doll=(doll, .3, .0015, (.2, .22), 1), pram=(pram, 14, .08, (1.05, .5), 1), bath_mat=(bath_mat, 0, 0, (.58, .86), 0), shelf_glass=(shelf_glass, 0, 0, (.15, .62), 0), chess=(chess, .9, .001, (.34, .34), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    for n, (f, mass, vol, fp, col) in LIB.items():
        m = f(); P, N, U, M = m.arrays(); lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0); ok = hi[0]-lo[0] <= fp[0]+.12 and hi[1]-lo[1] <= fp[1]+.12
        print(f"{n:14s} {len(P):6d} tris  size {np.round(hi-lo, 2)} lo {np.round(lo, 2)} {'' if ok else 'FOOTPRINT '+str(fp)} {'NAN' if not np.isfinite(P).all() else ''}")
