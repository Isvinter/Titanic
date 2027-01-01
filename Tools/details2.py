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
# ---- Turkish bath
# ---- hospital
def hosp_bed():
    m = Mesh(); [m.tube([(x, -.42, 0), (x, -.42, H), (x, -.36, H+.06), (x, .36, H+.06), (x, .42, H), (x, .42, 0)], .017, 'paint_white', 8) for x, H in ((-.98, 1.05), (.98, .85))]; [m.cyl((x, y, .5), (x, y, H+.05), .008, 'paint_white', 6) for x, H in ((-.98, 1.05), (.98, .85)) for y in np.linspace(-.3, .3, 5)]; [m.cyl((-.98, y, .42), (.98, y, .42), .018, 'paint_white', 8) for y in (-.40, .40)]
    __import__('bedding').bedding(m, -.95, .95, -.385, .385, .43, .15, 'blanket', True, (.16, .16), sd=7, clear=.018); rb(m, (.99, -.12, .6), (1.0, .12, .85), 'paper', .001); return m
# ---- galley and pantries
def plate_rack(): m = Mesh(); [rb(m, (0, s*.68-.015, 0), (.28, s*.68+.015, .75), 'pine', .004) for s in (-1, 1)]; [[rb(m, (x, -.68, z), (x+.02, .68, z+.03), 'pine', .003) for x in (.02, .24)] for z in (.02, .38)]; [(m.lathe([(0, 0), (.08, .003), (.13, .018), (.13, .022), (.08, .008)], 'china', n=20)) for _ in ()]; p = Mesh(); p.lathe([(0, .004), (.07, 0), (.125, .016), (.125, .019), (.07, .006), (0, .008)], 'china', n=18); [m.add(p, rotx(PI/2), (.14, y, z+.155)) for z in (.02, .38) for y in np.arange(-.62, .63, .048)]; rb(m, (0, -.72, .75), (.3, .72, .78), 'pine'); return m
# ---- offices, post, crew
# ---- personal things
def wine(): m = Mesh(); m.lathe([(0, 0), (.032, .001), (.006, .008), (.005, .075), (.022, .092), (.034, .125), (.033, .165), (.0315, .165), (.032, .126), (.02, .096), (0, .09)], 'crystal', n=16); return m
LIB = dict(wtd_panel=(wtd_panel, 0, 0, (.15, .62), 0), crate_stack=(crate_stack, 0, 0, (2.3, 2.7), 1), crate_stack2=(L(crate_stack, 5, 1.7, 2.1, 1.5), 0, 0, (1.8, 2.2), 1), cask_row=(cask_row, 0, 0, (2.05, 3.2), 1), bales=(bales, 0, 0, (2.2, 2.5), 1), hosp_bed=(hosp_bed, 0, 0, (2.02, .9), 1), plate_rack=(plate_rack, 0, 0, (.32, 1.46), 0))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    for n, (f, mass, vol, fp, col) in LIB.items():
        m = f(); P, N, U, M = m.arrays(); lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0); ok = hi[0]-lo[0] <= fp[0]+.12 and hi[1]-lo[1] <= fp[1]+.12
        print(f"{n:14s} {len(P):6d} tris  size {np.round(hi-lo, 2)} lo {np.round(lo, 2)} {'' if ok else 'FOOTPRINT '+str(fp)} {'NAN' if not np.isfinite(P).all() else ''}")
