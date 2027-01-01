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
def wtd_panel():                                                       # bell push and lever for the watertight doors
    m = Mesh(); rb(m, (0, -.3, 0), (.04, .3, .55), 'mahogany', .01); d = Mesh(); d.lathe([(.12, 0), (.13, .02), (.1, .05), (.03, .06), (0, .06)], 'brass', n=28); m.add(d, roty(PI/2), (.04, -.1, .3)); m.tube([(.09, -.1, .3), (.13, -.1, .44)], .012, 'brass', 8); m.lathe([(0, -.02), (.022, 0), (0, .022)], 'black', (.135, -.1, .455), 12)
    g = Mesh(); g.lathe([(.075, 0), (.08, .03), (.05, .07), (0, .08)], 'brass', n=24); m.add(g, roty(PI/2), (.04, .16, .38)); rb(m, (.04, .06, .12), (.046, .26, .24), 'china', .001); rb(m, (.04, -.24, .07), (.046, .02, .13), 'enamel_red', .001); return m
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
# ---- halls
def lift_gate():                                                       # electric lift: carved surround, folding brass gate, lit cage behind it
    m = Mesh(); w, h = .62, 2.1; m.box((0, -w, 0), (.012, w, h), 'mahogany'); [m.box((.012, -w+.12+k*.42, .9), (.02, -w+.40+k*.42, 1.95), 'mirror') for k in range(3)]; [rb(m, (0, s*(w+.07)-.07, 0), (.12, s*(w+.07)+.07, h+.02), 'oak', .015) for s in (-1, 1)]; rb(m, (0, -w-.14, h), (.14, w+.14, h+.12), 'oak', .02); rb(m, (.0, -.16, h+.12), (.05, .16, h+.22), 'oak', .02) if 0 else None
    for y in np.linspace(-w+.03, w-.03, 13): m.cyl((.075, y, .03), (.075, y, h-.02), .009, 'brass', 6)
    for i, y in enumerate(np.linspace(-w+.03, w-.03, 13)[:-1]):
        for z in np.arange(.15, h-.2, .32): m.tube([(.075, y, z), (.075, y+.0967, z+.16), (.075, y, z+.32)], .0045, 'brass', 4)
    rb(m, (.05, -w, 0), (.10, w, .025), 'brass', .004); rb(m, (.05, -w, h-.03), (.10, w, h), 'brass', .004); m.lathe([(0, 0), (.09, .01), (.11, .05), (.10, .06)], 'lamp_dim', (.055, 0, h-.12), 18) if 0 else None; rb(m, (.10, w+.03, 1.05), (.13, w+.11, 1.25), 'brass', .006); m.cyl((.13, w+.07, 1.18), (.14, w+.07, 1.18), .014, 'china', 12); m.cyl((.13, w+.07, 1.11), (.14, w+.07, 1.11), .014, 'black', 12); return m
# ---- Turkish bath
# ---- hospital
def hosp_bed():
    m = Mesh(); [m.tube([(x, -.42, 0), (x, -.42, H), (x, -.36, H+.06), (x, .36, H+.06), (x, .42, H), (x, .42, 0)], .017, 'paint_white', 8) for x, H in ((-.98, 1.05), (.98, .85))]; [m.cyl((x, y, .5), (x, y, H+.05), .008, 'paint_white', 6) for x, H in ((-.98, 1.05), (.98, .85)) for y in np.linspace(-.3, .3, 5)]; [m.cyl((-.98, y, .42), (.98, y, .42), .018, 'paint_white', 8) for y in (-.40, .40)]
    __import__('bedding').bedding(m, -.95, .95, -.385, .385, .43, .15, 'blanket', True, (.16, .16), sd=7, clear=.018); rb(m, (.99, -.12, .6), (1.0, .12, .85), 'paper', .001); return m
# ---- galley and pantries
def plate_rack(): m = Mesh(); [rb(m, (0, s*.68-.015, 0), (.28, s*.68+.015, .75), 'pine', .004) for s in (-1, 1)]; [[rb(m, (x, -.68, z), (x+.02, .68, z+.03), 'pine', .003) for x in (.02, .24)] for z in (.02, .38)]; [(m.lathe([(0, 0), (.08, .003), (.13, .018), (.13, .022), (.08, .008)], 'china', n=20)) for _ in ()]; p = Mesh(); p.lathe([(0, .004), (.07, 0), (.125, .016), (.125, .019), (.07, .006), (0, .008)], 'china', n=18); [m.add(p, rotx(PI/2), (.14, y, z+.155)) for z in (.02, .38) for y in np.arange(-.62, .63, .048)]; rb(m, (0, -.72, .75), (.3, .72, .78), 'pine'); return m
# ---- offices, post, crew
def key_board():
    m = Mesh(); rb(m, (0, -.5, 0), (.03, .5, .75), 'mahogany', .008); r = q_(13)
    for z in np.linspace(.66, .10, 6):
        for y in np.linspace(-.44, .44, 12):
            m.cyl((.03, y, z), (.05, y, z), .004, 'brass', 5); m.box((.0301, y-.014, z+.012), (.031, y+.014, z+.026), 'china')
            if r.random() < .8: m.tube([(.046, y+.009*np.cos(t), z-.012+.012*np.sin(t)) for t in np.linspace(0, 2*PI, 8)[:-1]], .002, 'steel', 4, closed=True); m.box((.044, y-.002, z-.062), (.048, y+.002, z-.022), 'steel'); m.box((.044, y, z-.062), (.048, y+.012, z-.05), 'steel')
    return m
# ---- personal things
def shaving_set(): m = Mesh(); m.lathe([(0, 0), (.035, 0), (.04, .06), (.036, .06), (.03, .01), (0, .01)], 'china', (0, 0, 0), 18); m.lathe([(.012, .02), (.016, .07), (.010, .09), (.02, .12), (0, .125)], 'mahogany', (.01, 0, 0), 12); m.tube([(.07, -.07, .008), (.07, .02, .008)], .007, 'mahogany', 6); rb(m, (.066, .0, .004), (.072, .10, .02), 'steel', .001); rb(m, (-.08, .05, 0), (-.02, .13, .03), 'silver', .008); return m
def shelf_glass(): m = Mesh(); rb(m, (0, -.3, 0), (.13, .3, .012), 'glassy', .003); [m.tube([(0, s*.24, -.04), (.11, s*.24, -.005)], .006, 'brass', 6) for s in (-1, 1)]; m.add(shaving_set(), None, (.07, -.17, .012)); m.lathe([(0, 0), (.03, 0), (.032, .09), (.029, .09), (.026, .01), (0, .01)], 'crystal', (.06, .08, .012), 14); [m.tube([(.06, .08, .02), (.075, .08+e*.03, .14)], .004, 'china', 5) for e in (-1, 1)]; m.lathe([(0, 0), (.022, 0), (.022, .08), (.008, .1), (.01, .13), (0, .13)], 'bottle', (.06, .2, .012), 12); return m
def chess(): m = Mesh(); [m.box((-.16+.04*i, -.16+.04*j, 0), (-.12+.04*i, -.12+.04*j, .012), 'black' if (i+j) % 2 else 'china') for i in range(8) for j in range(8)]; r = q_(9); [m.lathe([(0, 0), (.012, 0), (.005, .012), (.006, .025+.02*r.random()), (.009, .035+.02*r.random()), (0, .06)], 'mahogany' if k < 9 else 'pine', (-.14+.04*r.integers(8), -.14+.04*r.integers(8), .012), 8) for k in range(18)]; return m
def wine(): m = Mesh(); m.lathe([(0, 0), (.032, .001), (.006, .008), (.005, .075), (.022, .092), (.034, .125), (.033, .165), (.0315, .165), (.032, .126), (.02, .096), (0, .09)], 'crystal', n=16); return m
LIB = dict(wtd_panel=(wtd_panel, 0, 0, (.15, .62), 0), crate_stack=(crate_stack, 0, 0, (2.3, 2.7), 1), crate_stack2=(L(crate_stack, 5, 1.7, 2.1, 1.5), 0, 0, (1.8, 2.2), 1), cask_row=(cask_row, 0, 0, (2.05, 3.2), 1), bales=(bales, 0, 0, (2.2, 2.5), 1), lift_gate=(lift_gate, 0, 0, (.16, 1.55), 0), hosp_bed=(hosp_bed, 0, 0, (2.02, .9), 1), plate_rack=(plate_rack, 0, 0, (.32, 1.46), 0), key_board=(key_board, 0, 0, (.07, 1.02), 0), shelf_glass=(shelf_glass, 0, 0, (.15, .62), 0), chess=(chess, .9, .001, (.34, .34), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    for n, (f, mass, vol, fp, col) in LIB.items():
        m = f(); P, N, U, M = m.arrays(); lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0); ok = hi[0]-lo[0] <= fp[0]+.12 and hi[1]-lo[1] <= fp[1]+.12
        print(f"{n:14s} {len(P):6d} tris  size {np.round(hi-lo, 2)} lo {np.round(lo, 2)} {'' if ok else 'FOOTPRINT '+str(fp)} {'NAN' if not np.isfinite(P).all() else ''}")
