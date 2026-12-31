"""Cabinet work: framed and panelled doors, drawers with bail handles, moulded cornices and plinths, marble tops with real basins; the common furniture of cabins and public rooms built from them. Origin on the floor, back towards -x, front +x."""
import numpy as np
from meshlib import *
from props import rb
PI = np.pi; lin = np.linspace; r_ = np.random.default_rng; F = lambda f, *a, **k: (lambda: f(*a, **k))
def grained(g, axis, shift=(0., 0.)):                                  # lay the grain (texture u) of everything in g along axis 0, 1 or 2
    for i, (P, N) in enumerate(zip(g.P, g.N)):
        d = abs(N.mean(1)).argmax(1); U = np.zeros(P.shape[:2]+(2,))
        for k in range(3):
            w = d == k; u = axis if k != axis else (k+1) % 3; v = next(j for j in (2, 1, 0) if j not in (k, u)); U[w] = np.stack([P[w][..., u]+shift[0], P[w][..., v]+shift[1]], -1)
        g.U[i] = U
    return g
class Joiner:                                                          # boards of one cabinet; every board is cut from another part of the plank
    def __init__(s, wood, sd=1): s.m, s.w, s.q = Mesh(), wood, r_(sd)
    def b(s, lo, hi, ax=2, r=.003, wood=None): g = Mesh(); rb(g, lo, hi, wood or s.w, r); s.m.add(grained(g, ax, s.q.uniform(0, 1.5, 2))); return s
    def mould(s, prof, x0, x1, y0, y1, wood=None, back=False):          # profile [(out, z)] run round the front and both sides, mitred
        P = [[(x0-(o if back else 0), y0-o, z), (x1+o, y0-o, z), (x1+o, y1+o, z), (x0-(o if back else 0), y1+o, z)] for o, z in prof]; g = Mesh(); k = [0, 1, 2, 3, 0] if back else [0, 1, 2, 3]
        for a, b in zip(k[:-1], k[1:]): Q = A([[p[a], p[b]] for p in P], float); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(A(prof, float), axis=0).T))]); W = np.linalg.norm(Q[0, 1]-Q[0, 0]); g.grid(Q, wood or s.w, U=[[(0, l), (W, l)] for l in L])
        s.m.add(g); return s
    def cap(s, x0, x1, y0, y1, z, up=1, wood=None): g = Mesh(); g.quads([[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)][::up]], wood or s.w); s.m.add(grained(g, 1, s.q.uniform(0, 1.5, 2))); return s
    def door(s, y0, y1, z0, z1, x, fr=.065, t=.020, field='raised', wood=None, inlay=False, rail=None):      # stiles, rails, bead and a raised field, mirror or pane; face at x+t
        w = wood or s.w; rail = rail or fr; s.b((x, y0, z0), (x+t, y0+fr, z1), 2, wood=w); s.b((x, y1-fr, z0), (x+t, y1, z1), 2, wood=w); s.b((x, y0+fr, z0), (x+t, y1-fr, z0+rail), 1, .0015, w); s.b((x, y0+fr, z1-rail), (x+t, y1-fr, z1), 1, .0015, w); a, b, c, d = y0+fr, y1-fr, z0+rail, z1-rail; f = x+t*.35; R = lambda e, xx: [(xx, a+e, c+e), (xx, b-e, c+e), (xx, b-e, d-e), (xx, a+e, d-e)]
        s.m.tube([(x+t*.72, *p[1:]) for p in R(.002, 0)], .0042, w, 6, closed=True)
        if field in ('mirror', 'crystal', 'glassy'):
            o, i = R(0, f), R(.014, f+.004); s.m.quads([[o[k], o[(k+1) % 4], i[(k+1) % 4], i[k]] for k in range(4)], field); s.m.quads([i], field)
        else:
            g = Mesh(); e = min(.038, .22*min(b-a, d-c)); L = [R(0, f), R(.010, f), R(.010+e, x+t*.82), R(.014+e, x+t*.86)]
            for o, i in zip(L[:-1], L[1:]): g.quads([[o[k], o[(k+1) % 4], i[(k+1) % 4], i[k]] for k in range(4)], w)
            g.quads([L[-1]], w); s.m.add(grained(g, 2, s.q.uniform(0, 1.5, 2)))
        if inlay: s.line(y0+fr*.5, y1-fr*.5, z0+rail*.5, z1-rail*.5, x+t)
        return s
    def line(s, y0, y1, z0, z1, x, mt='satin', w=.0028):                 # inlaid stringing with a small square at each corner
        for lo, hi in (((x-.002, y0, z0), (x+.0004, y1, z0+w)), ((x-.002, y0, z1-w), (x+.0004, y1, z1)), ((x-.002, y0, z0), (x+.0004, y0+w, z1)), ((x-.002, y1-w, z0), (x+.0004, y1, z1))): s.m.box(lo, hi, mt)
        return s
    def drawer(s, y0, y1, z0, z1, x, t=.016, handle='bail', wood=None, inlay=False):
        s.b((x, y0, z0), (x+t, y1, z1), 1, .0025, wood); s.m.tube([(x+t, y, z) for y, z in ((y0+.007, z0+.007), (y1-.007, z0+.007), (y1-.007, z1-.007), (y0+.007, z1-.007))], .0028, wood or s.w, 6, closed=True); W = y1-y0; zc = (z0+z1)/2
        if inlay: s.line(y0+.018, y1-.018, z0+.018, z1-.018, x+t)
        for y in ((y0+W*.22, y0+W*.78) if W > .55 else ((y0+y1)/2,)): bail(s.m, (x+t, y, zc)) if handle == 'bail' else knob(s.m, (x+t, y, zc))
        return s
def knob(m, c, r=.013, mat='brass'): g = Mesh(); g.lathe([(r*1.25, 0), (r*1.25, .002), (r*.55, .005), (r*.5, .012), (r*.9, .017), (r*1.05, .023), (r*.8, .029), (0, .031)], mat, n=16); m.add(g, roty(PI/2), c)
def bail(m, c, w=.075, mat='brass'):                                    # pierced plates and a swinging handle
    x, y, z = c; t = lin(0, PI, 13)
    for s in (-1, 1): g = Mesh(); g.lathe([(.013, 0), (.013, .002), (.008, .004), (.006, .011), (.009, .014), (.006, .018), (0, .019)], mat, n=12); m.add(g, roty(PI/2), (x, y+s*w/2, z+.006))
    m.tube([(x+.015+.006*np.sin(v), y-w/2*np.cos(v), z+.004-.024*np.sin(v)**.7) for v in t], [.0028+.0016*np.sin(v)**2 for v in t], mat, 8)
def lock(m, c, mat='brass'): x, y, z = c; g = Mesh(); g.lathe([(.011, 0), (.011, .0015), (0, .002)], mat, n=14); m.add(g, np.diag([1, 1, 1.6])@roty(PI/2), c); m.box((x+.0015, y-.0015, z-.006), (x+.0024, y+.0015, z+.004), 'black')
def turned(m, x, y, h, r, wood, n=18, foot=True):                      # smooth baluster leg
    from scipy.interpolate import PchipInterpolator as pc
    Z = [0, .015, .035, .06, .085, .11, .30, .52, .60, .63, .66, .69, .72, .76, .80]; R = [.50, .72, .78, .55, .82, .52, .72, 1.02, .98, .62, 1.0, 1.0, .60, .95, .95]; z = np.unique(np.concatenate([lin(0, .8, 45), Z])); q = pc(Z, R)(z); m.lathe([(r*a, h*b) for a, b in zip(q, z)], wood, (x, y, 0), n); g = Mesh(); rb(g, (x-r, y-r, h*.79), (x+r, y+r, h), wood, .003); m.add(grained(g, 2))
def tapered(m, x, y, h, r, wood, spade=True):                          # square tapered leg with spade foot and stringing
    Z = [(0, .42), (.10, .60), (.105, .44), (1., 1.)] if spade else [(0, .5), (1, 1.)]; c = lambda k: [(x-r*k, y-r*k), (x+r*k, y-r*k), (x+r*k, y+r*k), (x-r*k, y+r*k)]; g = Mesh()
    for (a, ka), (b, kb) in zip(Z[:-1], Z[1:]): P, Q = c(ka), c(kb); g.quads([[(*P[i], a*h), (*P[(i+1) % 4], a*h), (*Q[(i+1) % 4], b*h), (*Q[i], b*h)] for i in range(4)], wood)
    m.add(grained(g, 2))
def cabriole(m, a, R, h, wood, r=.026, x0=0., y0=0.):                  # sprung foot of a pedestal table: from the column out to R in direction a
    t = lin(0, 1, 23); rad = .035+(R-.035)*(t**.9); z = h*(1-t)**1.6*(1+.55*t)+.022*np.exp(-((t-1)/.10)**2)-.002; d = A([np.cos(a), np.sin(a)]); m.tube([(x0+q*d[0], y0+q*d[1], v) for q, v in zip(rad, z)], r*(1.15-.62*t+.30*np.exp(-((t-1)/.07)**2)), wood, 12)
def slab_top(m, x0, x1, y0, y1, z0, z1, mat, holes=(), r=.17, prof=None):       # stone or wooden top with a moulded edge and round holes (centre x, y)
    prof = prof or [(-.010, z0), (-.004, z0+.002), (.000, z0+(z1-z0)*.35), (-.003, z0+(z1-z0)*.5), (.004, z0+(z1-z0)*.62), (.005, z1-.005), (.001, z1)]; J = Joiner(mat); J.mould(prof, x0, x1, y0, y1, back=True); m.add(J.m); e = prof[-1][0]; X0, X1, Y0, Y1 = x0-e, x1+e, y0-e, y1+e; m.quads([[(X0, Y0, z0), (X0, Y1, z0), (X1, Y1, z0), (X1, Y0, z0)]], mat) if not len(holes) else None; cuts = [Y0]+[(a[1]+b[1])/2 for a, b in zip(holes[:-1], holes[1:])]+[Y1]
    if not len(holes): m.quads([[(X0, Y0, z1), (X1, Y0, z1), (X1, Y1, z1), (X0, Y1, z1)]], mat); return
    for (cx, cy), a, b in zip(holes, cuts[:-1], cuts[1:]):
        an = np.unique(np.concatenate([lin(-PI, PI, 49), [np.arctan2(v-cy, u-cx) for u in (X0, X1) for v in (a, b)]])); c, s = np.cos(an), np.sin(an); k = np.minimum(np.where(c > 0, X1-cx, cx-X0)/np.maximum(abs(c), 1e-9), np.where(s > 0, b-cy, cy-a)/np.maximum(abs(s), 1e-9)); O = np.stack([cx+k*c, cy+k*s], 1); I = np.stack([cx+r*c, cy+r*s], 1)
        for zz, up in ((z1, 1), (z0, -1)): m.quads([[(*I[i], zz), (*O[i], zz), (*O[i+1], zz), (*I[i+1], zz)][::up] for i in range(len(an)-1)], mat)
def tap(m, x, y, z, name=None, h=.075, reach=.085, mat='nickel'):      # pillar tap with a cross handle, spout towards +x
    m.lathe([(.019, 0), (.019, .004), (.011, .008), (.010, h*.55), (.014, h*.62), (.014, h*.80), (.009, h*.88), (.008, h+.012), (0, h+.012)], mat, (x, y, z), 14); m.tube([(x+.006, y, z+h*.70), (x+reach*.55, y, z+h*.78), (x+reach*.92, y, z+h*.66), (x+reach, y, z+h*.40)], [.0095, .0090, .0085, .0088], mat, 10)
    for a in (0.4, .4+PI/2): c, s = .024*np.cos(a), .024*np.sin(a); m.tube([(x-c, y-s, z+h+.016), (x, y, z+h+.017), (x+c, y+s, z+h+.016)], [.0055, .0040, .0055], mat, 8)
    m.lathe([(.008, h+.010), (.009, h+.020), (.005, h+.026), (0, h+.027)], 'porcelain', (x, y, z), 10)
def bowl(m, x, y, z, r=.17, d=.125):                                   # basin let into the slab
    u = lin(0, 1, 15); m.lathe(([(0, -d)]+[(r*(.16+.84*np.sin(v*PI/2)**.75), -d+d*(1-np.cos(v*PI/2))**.9) for v in u[1:]]+[(r+.004, .003), (r+.010, .0035), (r+.012, .0)])[::-1], 'porcelain', (x, y, z), 40); m.lathe([(0, 0), (.019, 0), (.022, .003), (0, .003)][1:], 'nickel', (x, y, z-d), 16); m.disc((x, y, z-d+.0031), .013, 'black', 12); m.tube([(x-r*.80, y, z-.012), (x-r*.72, y, z+.004), (x-r*.55, y, z-.050)], .0012, 'nickel', 5)
def mirror(J, y0, y1, z0, z1, x, fr=.045, crest=True, wood=None):      # framed glass hung or standing, bevelled; crest with a low arch
    J.door(y0, y1, z0, z1, x, fr, .026, 'mirror', wood, True); w = y1-y0; c = (y0+y1)/2
    if crest: y = lin(y0-.004, y1+.004, 25); h = .012+.055*np.cos((y-c)/w*PI)**2; g = Mesh(); g.quads([[(x+.024, a, z1-.002), (x+.024, b, z1-.002), (x+.024, b, z1+hb), (x+.024, a, z1+ha)] for a, b, ha, hb in zip(y[:-1], y[1:], h[:-1], h[1:])], wood or J.w); J.m.add(grained(g, 1)); J.m.quads([[(x+.004, a, z1+ha), (x+.024, a, z1+ha), (x+.024, b, z1+hb), (x+.004, b, z1+hb)] for a, b, ha, hb in zip(y[:-1], y[1:], h[:-1], h[1:])], wood or J.w); J.m.tube([(x+.024, a, z1+b) for a, b in zip(y, h)], .005, wood or J.w, 7)
CORN = [(0, 0), (.006, .004), (.006, .014), (.012, .020), (.022, .040), (.040, .055), (.046, .060), (.046, .076), (.040, .082)]; BASE = [(.014, 0), (.014, .062), (.010, .070), (.004, .076), (0, .080)]
at = lambda prof, z, k=1.: [(o*k, z+v*k) for o, v in prof]
def wardrobe(w=1.0, wood='mahogany'):                                  # hanging cupboard with mirror door, drawer below, moulded cornice
    J = Joiner(wood, int(w*10)); h = 1.96; x0, x1 = -.28, .235; J.b((x0, -w/2, .07), (x1, -w/2+.022, h), 2); J.b((x0, w/2-.022, .07), (x1, w/2, h), 2); J.b((x0, -w/2+.02, .07), (x0+.012, w/2-.02, h), 2); J.b((x0, -w/2+.02, .36), (x1, w/2-.02, .385), 1); J.b((x0, -w/2+.02, .08), (x1-.01, w/2-.02, .10), 1); J.b((x0, -w/2+.02, h-.05), (x1+.002, w/2-.02, h), 1)
    J.mould(BASE, x0, x1+.018, -w/2, w/2); J.cap(x0, x1+.018, -w/2, w/2, .08); J.mould(at(CORN, h-.004), x0, x1+.012, -w/2, w/2); J.cap(x0, x1+.052, -w/2-.040, w/2+.040, h+.078); J.b((x1-.012, -w/2+.02, .10), (x1-.004, w/2-.02, h-.04), 2)      # dust board behind the doors
    J.drawer(-w/2+.012, w/2-.012, .100, .352, x1, .020, inlay=w > .8); n = 2 if w > .8 else 1
    for i in range(n): a, b = -w/2+.008+(w-.016)*i/n+.002, -w/2+.008+(w-.016)*(i+1)/n-.002; J.door(a, b, .392, h-.012, x1, .075 if n > 1 else .085, .022, 'mirror' if i == n-1 else 'raised', None, w > .8, .09); y = b-.022 if i == 0 and n > 1 else a+.022; knob(J.m, (x1+.022, y, 1.08), .011); lock(J.m, (x1+.022, y, 1.02)); [J.m.cyl((x1+.012, (a if i == 0 and n > 1 else b), z-.03), (x1+.012, (a if i == 0 and n > 1 else b), z+.03), .0045, 'brass', 8) for z in (.60, 1.70)]
    J.m.col = [(x0, -w/2-.02, 0, x1+.03, w/2+.02, 2.03)]; return J.m
def washstand(wood='mahogany', double=True):                           # cupboard with marble top, one or two basins let in, framed mirror
    w = .90 if double else .60; J = Joiner(wood, int(w*10)); m = J.m; x0, x1 = -.245, .205; J.b((x0, -w/2, .07), (x1, -w/2+.02, .80), 2); J.b((x0, w/2-.02, .07), (x1, w/2, .80), 2); J.b((x0, -w/2+.02, .10), (x0+.01, w/2-.02, .80), 2); J.b((x1-.012, -w/2+.02, .10), (x1-.004, w/2-.02, .80), 2); J.mould(BASE, x0, x1+.014, -w/2, w/2); J.cap(x0, x1+.014, -w/2, w/2, .08)
    n = 2; J.b((x1-.004, -w/2+.012, .755), (x1+.018, w/2-.012, .800), 1)
    for i in range(n): a, b = -w/2+.010+(w-.02)*i/n+.0015, -w/2+.010+(w-.02)*(i+1)/n-.0015; J.door(a, b, .092, .750, x1, .055, .020, 'raised', None, double); knob(m, (x1+.020, b-.026 if i == 0 else a+.026, .50), .010)
    H = [(.015, -.22), (.015, .22)] if double else [(.015, 0)]; slab_top(m, x0-.003, .245, -w/2-.012, w/2+.012, .802, .835, 'marble', H, .165); [(bowl(m, x, y, .835, .165), tap(m, -.195, y-.055, .835), tap(m, -.195, y+.055, .835)) for x, y in H]
    y = lin(-w/2, w/2, 33); hh = .16+.05*np.cos(y/w*PI)**2; m.quads([[(-.222, a, .835), (-.222, b, .835), (-.222, b, .835+q), (-.222, a, .835+p)] for a, b, p, q in zip(y[:-1], y[1:], hh[:-1], hh[1:])], 'marble'); m.quads([[(-.247, a, .835+p), (-.222, a, .835+p), (-.222, b, .835+q), (-.247, b, .835+q)] for a, b, p, q in zip(y[:-1], y[1:], hh[:-1], hh[1:])], 'marble'); m.box((-.247, -w/2, .835), (-.2221, w/2, .995), 'marble', '+x')
    mirror(J, -w/2+.03, w/2-.03, 1.10, 1.80, -.247, .042); [m.lathe([(0, 0), (.012, 0), (.009, .006), (.007, .030), (0, .030)], 'nickel', (-.235, s*(w/2-.07), 1.055), 10) for s in (-1, 1)]; rb(m, (-.247, -w/2+.05, 1.040), (-.145, w/2-.05, 1.048), 'glassy', .002); m.tube([(-.247, -w/2+.055, 1.075), (-.148, -w/2+.055, 1.075), (-.148, w/2-.055, 1.075), (-.247, w/2-.055, 1.075)], .0035, 'nickel', 7)
    for s in ((-1, 1) if double else (1,)): m.lathe([(0, .003), (.026, .001), (.030, .006), (.034, .085), (.0325, .085), (.028, .010), (0, .008)], 'glassy', (-.196, s*(w/2-.13), 1.048), 16); m.tube([(-.196, s*(w/2-.13), 1.056), (-.176, s*(w/2-.145), 1.165)], .0035, 'china', 6)       # tooth glass
    m.col = [(-.25, -w/2, 0, .245, w/2, .835), (-.25, -w/2, .83, -.215, w/2, 1.86)]; return m
def bedside(wood='mahogany'):                                          # night table: drawer, cupboard, marble top, tapered legs
    J = Joiner(wood, 4); m = J.m; [tapered(m, x, y, .20, .020, wood) for x in (-.155, .150) for y in (-.165, .165)]; J.b((-.18, -.19, .19), (.165, -.172, .655), 2); J.b((-.18, .172, .19), (.165, .19, .655), 2); J.b((-.18, -.175, .19), (.160, .175, .205), 1); J.b((-.18, -.175, .19), (-.17, .175, .655), 2); J.b((.155, -.175, .20), (.160, .175, .655), 2)
    J.drawer(-.183, .183, .518, .648, .160, inlay=True); J.door(-.183, .183, .198, .508, .160, .050, .018, 'raised', None, True); knob(m, (.178, .155, .36), .009); slab_top(m, -.192, .190, -.205, .205, .657, .682, 'marble'); m.col = [(-.19, -.2, 0, .19, .2, .682)]; return m
def desk(wood='mahogany'):                                             # pedestal desk with tooled leather top
    J = Joiner(wood, 6); m = J.m
    for s in (-1, 1):
        a, b = sorted((s*.575, s*.250)); J.b((-.27, a, .06), (.250, a+.018, .70), 2); J.b((-.27, b-.018, .06), (.250, b, .70), 2); J.b((-.27, a+.015, .06), (-.258, b-.015, .70), 2); J.b((.238, a+.015, .06), (.246, b-.015, .70), 2); J.mould(at(BASE, 0, .85), -.27, .262, a, b, back=True)
        for z0, z1 in ((.085, .285), (.292, .470), (.477, .580)): J.drawer(a+.010, b-.010, z0, z1, .246, handle='bail'); lock(m, (.262, (a+b)/2, z1-.022))
    J.b((-.27, -.575, .588), (.246, .575, .700), 1); [J.drawer(a, b, .592, .694, .246) for a, b in ((-.565, -.255), (-.248, .248), (.255, .565))]; J.b((-.24, -.252, .10), (-.228, .252, .60), 1)
    slab_top(m, -.295, .295, -.600, .600, .700, .733, wood); m.quads([[(-.235, -.545, .7336), (.235, -.545, .7336), (.235, .545, .7336), (-.235, .545, .7336)]], 'leather_green'); [m.tube([(sx*e, sy*f, .7340) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .0011, 'gilt', 5, closed=True) for e, f in ((.224, .534), (.216, .526))]
    m.col = [(-.29, -.6, .58, .29, .6, .734), (-.27, -.58, 0, .26, -.25, .60), (-.27, .25, 0, .26, .58, .60)]; return m
def dressing_table(wood='mahogany'):                                   # three drawers, turned legs, triple glass with arched tops
    J = Joiner(wood, 8); m = J.m; [turned(m, x, y, .62, .024, wood) for x in (-.205, .195) for y in (-.475, .475)]; J.b((-.215, -.485, .605), (-.195, .485, .725), 1); [J.b((-.21, s*.485-.010, .605), (.20, s*.485+.010, .725), 0) for s in (-1, 1)]; J.b((-.20, -.48, .605), (.200, .48, .615), 1); J.b((.190, -.48, .61), (.200, .48, .725), 1)
    [J.drawer(a, b, .612, .718, .200, inlay=True) for a, b in ((-.468, -.170), (-.163, .163), (.170, .468))]; slab_top(m, -.235, .235, -.512, .512, .725, .752, wood); m.tube([(-.20, -.47, .14), (0, -.47, .16), (.19, -.47, .14)], [.007, .012, .007], wood, 8); m.tube([(-.20, .47, .14), (0, .47, .16), (.19, .47, .14)], [.007, .012, .007], wood, 8); m.tube([(0, -.47, .16), (0, 0, .165), (0, .47, .16)], [.008, .014, .008], wood, 8)
    def glass(w, h): K = Joiner(wood, int(w*50)); mirror(K, -w/2, w/2, 0, h, -.013, .032); K.m.box((-.0135, -w/2, 0), (-.0125, w/2, h), wood); return K.m
    m.add(glass(.46, .70), None, (-.195, 0, .757)); [m.add(glass(.25, .60), rotz(-s*.5), (-.195+.060, s*.350, .757)) for s in (-1, 1)]; [m.cyl((-.185, s*.236, z), (-.185, s*.236, z+.05), .005, 'brass', 8) for s in (-1, 1) for z in (.85, 1.25)]; m.col = [(-.235, -.51, .60, .235, .51, .752), (-.23, -.5, 0, -.18, .5, .6), (-.235, -.47, .75, -.10, .47, 1.40)]; return m
def sideboard(w=2.2, wood='oak'):                                      # carved oak buffet: four doors, drawers, mirrored back with shelf on columns, wine and plate
    from library import flask
    J = Joiner(wood, 5); m = J.m; q = r_(int(w*10)); x0, x1 = -.28, .245; n = max(2, round(w/.55)); J.b((x0, -w/2, .07), (x1, -w/2+.03, .915), 2); J.b((x0, w/2-.03, .07), (x1, w/2, .915), 2); J.b((x1-.010, -w/2+.02, .08), (x1-.002, w/2-.02, .915), 2); J.b((x0, -w/2+.02, .08), (x0+.012, w/2-.02, .915), 2); J.mould(BASE, x0, x1+.022, -w/2, w/2); J.cap(x0, x1+.022, -w/2, w/2, .08)
    for i in range(n): a, b = -w/2+.012+(w-.024)*i/n+.004, -w/2+.012+(w-.024)*(i+1)/n-.004; J.door(a, b, .092, .700, x1, .070, .024); J.drawer(a, b, .712, .905, x1, .020); knob(m, (x1+.024, b-.034 if i % 2 == 0 else a+.034, .43), .012); c = (a+b)/2; [m.tube([(x1+.021, c+s*u, .43+v) for u, v in ((0, .10), (.045, .085), (.065, .03), (.035, 0), (.060, -.035), (.040, -.085), (0, -.10))], [.004, .006, .0065, .005, .006, .005, .003], wood, 7) for s in (-1, 1)]; g = Mesh(); g.lathe([(.022, 0), (.024, .004), (.016, .008), (.012, .006), (.007, .011), (0, .012)], wood, n=16); m.add(g, roty(PI/2), (x1+.019, c, .43))
    slab_top(m, x0-.012, .300, -w/2-.018, w/2+.018, .917, .955, 'marble'); J.b((x0, -w/2+.02, .955), (x0+.018, w/2-.02, 1.72), 2); k = 3; [J.door(-w/2+.05+(w-.10)*i/k+.004, -w/2+.05+(w-.10)*(i+1)/k-.004, 1.00, 1.42, x0+.014, .040, .020, 'mirror') for i in range(k)]
    J.b((x0, -w/2+.03, 1.445), (.02, w/2-.03, 1.470), 1, .006); [turned(m2 := Mesh(), 0, 0, .49, .022, wood) or m.add(m2, None, (-.005, y, .955)) for y in (-w/2+.065, -w/6, w/6, w/2-.065)]; [J.door(-w/2+.05+(w-.10)*i/k+.004, -w/2+.05+(w-.10)*(i+1)/k-.004, 1.475, 1.70, x0+.014, .040, .020) for i in range(k)]; J.mould(at(CORN, 1.70, .9), x0, x0+.05, -w/2+.02, w/2-.02); J.cap(x0, x0+.09, -w/2-.02, w/2+.02, 1.772)
    S = ('bordeaux', 'champagne', 'hock', 'port'); G = [flask(s) for s in S]
    for i in range(7): y = -w/2+.24+(w-.48)*i/6; (m.add(G[i % 4], rotz(q.uniform(-.4, .4)), (-.10+.05*q.random(), y, .955)) if i % 2 else [m.lathe([(0, 0), (.055, 0), (.120, .014), (.122, .018), (.118, .019), (.055, .006), (0, .006)], 'china', (-.02, y, .955+.009*e), 28) for e in range(1+int(q.integers(4)))])
    m.add(G[0], rotz(.2), (-.13, -w/6+.20, 1.470)); [m.lathe([(0, 0), (.040, 0), (.050, .03), (.046, .07), (.030, .10), (.034, .115), (.028, .115), (.024, .10), (0, .09)], 'silver', (-.13, y, 1.470), 22) for y in (-w/2+.35, .10, w/2-.30)]
    m.col = [(-.29, -w/2, 0, .30, w/2, .955), (-.29, -w/2, .95, -.24, w/2, 1.77), (-.28, -w/2, 1.44, .02, w/2, 1.47)]; return m
def table_round(r=.42, h=.73, wood='oak'):                             # pillar table on three sprung feet, moulded top
    m = Mesh(); from scipy.interpolate import PchipInterpolator as pc; Z = [.13, .16, .20, .24, .27, .30, .42, .52, .56, .60, .64, .70, h-.05, h-.03]; R = [.030, .046, .050, .034, .050, .030, .024, .038, .058, .058, .032, .026, .030, .060]; Z = [v*h/.77 for v in Z[:-2]]+Z[-2:]; z = lin(Z[0], Z[-1], 60); m.lathe([(0, .125), (.030, .125)]+list(zip(pc(Z, R)(z), z)), wood, n=26)
    [cabriole(m, a, r*.78, .20, wood, .024) for a in (PI/6, PI*5/6, PI*1.5)]; T = [(r*.55, h-.040), (r*.9, h-.034), (r-.020, h-.030), (r-.006, h-.026), (r, h-.018), (r-.001, h-.010), (r-.008, h-.007), (r-.010, h-.001), (r-.016, h)]; a = lin(0, 2*PI, 73); P = A([[(q*np.cos(t), q*np.sin(t), v) for t in a] for q, v in T]); m.grid(P, wood, closed=True); g = Mesh(); g.disc((0, 0, h), r-.016, wood, 72); m.add(grained(g, 1)); m.disc((0, 0, h-.040), r*.55, wood, 40, up=-1); rb(m, (-.10, -.10, h-.045), (.10, .10, h-.034), wood); m.tube([((r-.055)*np.cos(t), (r-.055)*np.sin(t), h-.0006) for t in a[:-1]], .0014, 'satin', 5, closed=True); return m
def table_sq(l=.85, w=.85, h=.73, wood='mahogany', baize=False):       # square table with moulded top, frieze and turned legs
    J = Joiner(wood, 9); m = J.m; [turned(m, x, y, h-.028, .027, wood) for x in (-l/2+.06, l/2-.06) for y in (-w/2+.06, w/2-.06)]
    for s in (-1, 1): J.b((-l/2+.06, s*(w/2-.050)-.010, h-.115), (l/2-.06, s*(w/2-.050)+.010, h-.028), 0); J.b((s*(l/2-.050)-.010, -w/2+.06, h-.115), (s*(l/2-.050)+.010, w/2-.06, h-.028), 1)
    slab_top(m, -l/2+.005, l/2-.005, -w/2+.005, w/2-.005, h-.028, h, wood)
    for e in ((.045,) if not baize else ()): [m.box(lo, hi, 'satin') for lo, hi in (((-l/2+e, -w/2+e, h-.001), (l/2-e, -w/2+e+.003, h+.0004)), ((-l/2+e, w/2-e-.003, h-.001), (l/2-e, w/2-e, h+.0004)), ((-l/2+e, -w/2+e, h-.001), (-l/2+e+.003, w/2-e, h+.0004)), ((l/2-e-.003, -w/2+e, h-.001), (l/2-e, w/2-e, h+.0004)))]
    if baize: m.quads([[(-l/2+.05, -w/2+.05, h+.0006), (l/2-.05, -w/2+.05, h+.0006), (l/2-.05, w/2-.05, h+.0006), (-l/2+.05, w/2-.05, h+.0006)]], 'velvet_green')
    return m
def sea_chest(sd=1):                                                   # sailor's and emigrant's box: dovetailed boards, iron straps, rope beckets, painted initials
    import labels as LB
    J = Joiner('pine', sd); m = J.m; q = r_(sd); [J.b((s*.232-.010, -.42, z0), (s*.232+.010, .42, z1), 1) for s in (-1, 1) for z0, z1 in ((.035, .155), (.157, .272), (.274, .385))]; [J.b((-.225, s*.412-.010, z0), (.225, s*.412+.010, z1), 0) for s in (-1, 1) for z0, z1 in ((.035, .155), (.157, .272), (.274, .385))]; J.b((-.235, -.415, .035), (.235, .415, .05), 1); J.mould([(.010, 0), (.010, .050), (.004, .058), (.0, .060)], -.242, .242, -.422, .422, back=True)
    [J.b((x0, -.436, .388), (x1, .436, .410), 1) for x0, x1 in ((-.256, -.086), (-.084, .086), (.088, .256))]; J.mould([(.002, .358), (.012, .362), (.012, .400), (.004, .408)], -.252, .252, -.432, .432, back=True)
    for y in (-.29, .29):
        for lo, hi in (((.243, y-.020, .06), (.247, y+.020, .356)), ((-.247, y-.020, .06), (-.243, y+.020, .356)), ((-.258, y-.020, .410), (.258, y+.020, .4135)), ((.264, y-.020, .364), (.268, y+.020, .412)), ((-.268, y-.020, .364), (-.264, y+.020, .412))): m.box(lo, hi, 'iron')
        [m.lathe([(.007, 0), (.005, .003), (0, .004)], 'iron', (x, y, .4135), 8) for x in (-.22, -.08, .08, .22)]
    rb(m, (.243, -.032, .27), (.250, .032, .355), 'iron', .002); rb(m, (.264, -.020, .325), (.270, .020, .408), 'iron', .002); m.tube([(.268, -.012, .335), (.282, -.010, .330), (.282, .010, .330), (.268, .012, .335)], .004, 'iron', 7); rb(m, (.262, -.022, .270), (.284, .022, .318), 'brass', .005)
    for s in (-1, 1): rb(m, (-.075, min(s*.422, s*.444), .235), (.075, max(s*.422, s*.444), .275), 'pine', .005); t = lin(0, PI, 15); m.tube([(-.055*np.cos(a), s*(.448+.012*np.sin(a)), .255-.085*np.sin(a)) for a in t], .011, 'rope', 8)
    LB.stick(m, (.2425, .0, .165), (1, 0, 0), .24, ('initials1', 'initials2', 'initials3')[sd % 3]); return m
def hatbox(sd=1):                                                      # pasteboard or leather hat box with strap, buckle and labels
    import labels as LB
    m = Mesh(); mt = ('hatbox', 'hide_tan', 'hide_dark')[sd % 3]; a = lin(0, 2*PI, 49); el = lambda r, z: [(r*.94*np.cos(t), r*np.sin(t), z) for t in a]; m.grid([el(.02, 0), el(.186, 0), el(.190, .004), el(.193, .10), el(.190, .175)], mt, closed=True); m.grid([el(.198, .150), el(.200, .152), el(.201, .205), el(.196, .213), el(.10, .222), el(.0, .225)], mt, closed=True); m.grid([el(.190, .1505), el(.198, .150)], mt, closed=True); [m.tube([(1.0*p[0], p[1], p[2]) for p in el(r, z)[:-1]], .0022, 'hide_dark' if sd % 3 != 2 else 'hide_tan', 6, closed=True) for r, z in ((.1935, .008), (.2015, .154), (.198, .211))]
    P = [(-.195, 0, .02), (-.198, 0, .12), (-.206, 0, .16), (-.206, 0, .205), (-.186, 0, .219), (-.06, 0, .230), (0, 0, .231), (.06, 0, .230), (.186, 0, .219), (.206, 0, .205), (.206, 0, .16), (.198, 0, .12), (.195, 0, .02)]; w = .014
    for f in (False, True): m.grid([[(x*.97, -w, z), (x*.97, w, z)] for x, _, z in P], 'hide_dark', flip=f)
    m.tube([(.200, -.019, .100), (.200, .019, .100), (.200, .019, .134), (.200, -.019, .134)], .0028, 'brass', 6, closed=True); m.tube([(.200, 0, .134), (.203, 0, .100)], .002, 'brass', 5); t = lin(0, PI, 13); m.tube([(0, -.055*np.cos(v), .232+.042*np.sin(v)**.7) for v in t], [.0055+.0025*np.sin(v) for v in t], 'hide_dark', 8); [m.lathe([(.012, 0), (.012, .003), (.006, .006), (0, .007)], 'brass', (0, s*.055, .229), 10) for s in (-1, 1)]
    LB.drape(m, (.10, .150, .09), (.55, .83, 0), .13, ('wanted', 'hotel1', 'hotel3')[sd % 3], reach=.3); return m
def carpetbag(sd=1):                                                   # travelling bag of carpet with leather bottom, brass frame and two handles
    m = Mesh(); q = r_(sd); ph = q.uniform(0, 6, 3); mt = ('bagcloth_red', 'bagcloth_green')[sd % 2]; a = lin(0, 2*PI, 65); G = []
    for t in lin(0, 1, 25):
        hx = .125*(1-t**3.2)**.5*(1+.10*np.sin(PI*t))+.013; hy = .245-.018*t**2; e = .55+.45*t; z = .002+.293*t; G.append([(hx*np.sign(np.cos(v))*abs(np.cos(v))**e*(1+.05*np.sin(5*v+ph[0])*np.sin(PI*t)), (hy+.012*np.sin(PI*t))*np.sign(np.sin(v))*abs(np.sin(v))**.42, z-.012*np.sin(3*v+ph[1])*np.sin(PI*t)*t) for v in a])
    G = A(G); L = np.cumsum(np.concatenate([[0], np.linalg.norm(np.diff(G[8], axis=0), axis=1)])); m.grid(G, mt, closed=True, U=[[(l, .30*t) for l in L] for t in lin(0, 1, 25)]); m.grid([[(x*1.015, y*1.008, z) for x, y, z in G[k]] for k in range(0, 5)], 'hide_dark', closed=True); m.grid([[(0, 0, .001) for _ in a], [(x, y, .001) for x, y, _ in G[0]]], 'hide_dark', closed=True, flip=True)
    m.tube([(s*x, y, .302+.0*y) for s, x, y in ((1, .012, -.225), (1, .012, .225), (-1, .012, .225), (-1, .012, -.225))], .007, 'brass', 8, closed=True); m.tube([(0, -.228, .310), (0, .228, .310)], .0055, 'brass', 8); rb(m, (-.016, -.022, .300), (.020, .022, .324), 'brass', .004)
    for s in (-1, 1): t = lin(0, PI, 15); lean = .03+.05*q.random(); m.tube([(s*(.018+lean*np.sin(v)), -.085*np.cos(v), .300+.105*np.sin(v)**.75) for v in t], [.0065+.003*np.sin(v) for v in t], 'hide_dark', 9); [m.lathe([(.014, 0), (.014, .003), (.008, .006), (0, .007)], 'brass', (s*.020, k*.085, .296), 10) for k in (-1, 1)]; [rb(m, (min(s*.0, s*.024), k*.085-.014, .245), (max(s*.0, s*.024), k*.085+.014, .300), 'hide_dark', .003) for k in (-1, 1)]
    return m
def petals(m, c, d, r, mat, q, layers=((4, .35, .30), (5, .62, .75), (6, .92, 1.25), (7, 1.15, 1.75))):      # rose: rings of cupped petals opening outwards; c centre, d direction
    d = norm(A(d, float)); a = norm(np.cross(d, [1., .2, .1] if abs(d[0]) < .8 else [0, 1., .2])); b = np.cross(d, a); M = np.stack([a, b, d], 1); g = Mesh(); g.lathe([(0, -.30*r), (.20*r, -.05*r), (.24*r, .25*r), (.15*r, .52*r), (0, .60*r)], mat, n=10)
    for n, k, op in layers:
        o = q.uniform(0, 6)
        for i in range(n):
            t0 = o+i*2*PI/n; w = 1.25*PI/n+.25; G = []
            for u in lin(0, 1, 7):
                rad = r*k*(.18+.82*np.sin(u*PI/2)**.8)*(1+.10*op*u**3); z = r*(1.15*u*(1.12-.42*op*u*.9)-.35+.10*(1-k)); G.append([(rad*np.cos(t0+w*v*(.45+.55*np.sin(PI*min(1, u*.85+.12)))), rad*np.sin(t0+w*v*(.45+.55*np.sin(PI*min(1, u*.85+.12)))), z-.10*r*v*v*u*op) for v in lin(-1, 1, 7)])
            g.grid(G, mat); g.grid(G, mat, flip=True)
    m.add(g, M, c)
def leaflet(m, p, d, l, w, q, droop=.5):                                # one curved leaf from p in direction d
    d = norm(A(d, float)); s = norm(np.cross(d, [0, 0, 1.])); n = np.cross(s, d); G = [[A(p)+d*l*u-A([0, 0, 1])*droop*l*u*u+s*w*v*np.sin(PI*min(1, u*.92+.06))**.8+n*w*.35*abs(v)*np.sin(PI*u) for v in (-1, -.5, 0, .5, 1)] for u in lin(0, 1, 9)]; m.grid(G, 'leaf'); m.grid(G, 'leaf', flip=True)
def flowers(sd=1):                                                     # table vase with roses, half-open buds and greenery
    m = Mesh(); q = r_(sd); silver = sd % 2; V = [(0, 0), (.040, 0), (.044, .004), (.036, .010), (.020, .022), (.018, .035), (.030, .060), (.038, .095), (.034, .130), (.026, .155), (.030, .172), (.041, .182), (.039, .183), (.027, .172), (.022, .155), (0, .150)] if silver else [(0, 0), (.036, 0), (.040, .005), (.052, .040), (.058, .080), (.050, .120), (.034, .148), (.030, .160), (.040, .176), (.038, .177), (.027, .160), (0, .150)]; L = np.cumsum([0]+[np.hypot(a[0]-b[0], a[1]-b[1]) for a, b in zip(V, V[1:])]); k = np.unique(np.concatenate([L, lin(0, L[-1], 60)])); V = list(zip(*[__import__('scipy.interpolate').interpolate.PchipInterpolator(L, A(V)[:, i])(k) for i in (0, 1)])); m.lathe(V, 'silver' if silver else 'china', n=32)
    C = (('petal_red', 'petal_pink'), ('petal_white', 'petal_yellow'), ('petal_pink', 'petal_white'))[sd % 3]
    for i in range(13):
        a, t = 2.4*i+q.uniform(-.3, .3), .12+.95*(i/12)**.75; d = A([np.cos(a)*np.sin(t), np.sin(a)*np.sin(t), np.cos(t)]); L = q.uniform(.135, .20)*(1.05-.12*t); e = A([0, 0, .155])+d*L; m.tube([(0, 0, .13), A([0, 0, .155])+d*.03, (A([0, 0, .165])+d*L*.55), e], .0020, 'stem', 5); r = q.uniform(.020, .029)
        if i % 4 == 3: petals(m, e, d, r*.72, C[i % 2], q, ((3, .35, .1), (4, .60, .15), (4, .78, .3)))
        else: petals(m, e, d, r, C[int(q.random() < .3)], q)
        [leaflet(m, e-d*r*.4, d*.4+A([np.cos(b), np.sin(b), .1]), r*1.0, r*.22, q, .2) for b in q.uniform(0, 6)+np.arange(4)*PI/2]
    for i in range(20): a = 2.4*i+q.uniform(-.4, .4); t = q.uniform(.5, 1.45); d = A([np.cos(a)*np.sin(t), np.sin(a)*np.sin(t), np.cos(t)]); p = A([0, 0, .160])+d*q.uniform(.02, .10); leaflet(m, p, d, q.uniform(.055, .095), q.uniform(.014, .022), q)
    return m
def lamp_crystal():                                                    # ceiling fitting of the public rooms: gilt ring with cast leaves, cut-glass bowl, three tiers of drops
    m = Mesh(); m.lathe([(.335, -.045), (.350, -.040), (.352, -.030), (.340, -.022), (.330, -.018), (.334, -.010), (.300, 0), (0, 0)], 'gilt', n=64); a = lin(0, 2*PI, 129); rr = lambda r, z, k: [(r*(1+.012*abs(np.cos(k*t/2)))*np.cos(t), r*(1+.012*abs(np.cos(k*t/2)))*np.sin(t), z) for t in a]
    m.grid([rr(.004, -.245, 32), rr(.06, -.238, 32), rr(.12, -.216, 32), rr(.18, -.180, 32), rr(.235, -.132, 32), rr(.28, -.080, 32), rr(.305, -.040, 32)], 'lamp', closed=True); m.lathe([(0, -.305), (.006, -.298), (.013, -.285), (.006, -.272), (.020, -.262), (.032, -.246), (.030, -.236), (0, -.232)], 'gilt', n=18)
    for i in range(32): t = i*2*PI/32; c, s = np.cos(t), np.sin(t); m.lathe([(0, -.012), (.009, -.008), (.011, 0), (.007, .008), (0, .010)], 'gilt', (.349*c, .349*s, -.036), 8)
    for r, z, n, h in ((.318, -.046, 44, .062), (.238, -.140, 32, .056), (.130, -.216, 20, .050)):
        m.tube([(r*np.cos(t), r*np.sin(t), z) for t in lin(0, 2*PI, 49)[:-1]], .0045, 'gilt', 6, closed=True)
        for t in lin(0, 2*PI, n, endpoint=False): c = (r*np.cos(t), r*np.sin(t), z); m.lathe([(0, -.018), (.0062, -.012), (0, -.005)], 'glassy', c, 6); m.lathe([(0, -h), (.0088, -h*.55), (.0040, -h*.36), (0, -.018)], 'glassy', c, 6)
    return m
def lamp_bowl():                                                       # cabin ceiling light: gilt gallery, ribbed opal bowl
    m = Mesh(); m.lathe([(.150, -.052), (.168, -.050), (.172, -.044), (.166, -.036), (.172, -.030), (.168, -.022), (.140, -.012), (.125, -.004), (.110, 0), (0, 0)], 'gilt', n=48); a = lin(0, 2*PI, 145); rr = lambda r, z: [(r*(1+.018*np.cos(24*t))*np.cos(t), r*(1+.018*np.cos(24*t))*np.sin(t), z) for t in a]; m.grid([rr(.004, -.175)]+[rr(.150*np.sin(u), -.050-.125*np.cos(u)) for u in lin(.14, PI/2, 11)], 'lamp', closed=True); m.lathe([(0, -.206), (.005, -.200), (.010, -.190), (.005, -.180), (.018, -.174), (.016, -.168), (0, -.166)], 'gilt', n=16); [m.lathe([(0, -.008), (.007, -.004), (.007, .004), (0, .008)], 'gilt', (.170*np.cos(t), .170*np.sin(t), -.044), 8) for t in np.arange(3)*2*PI/3]; return m
LIB = dict(wardrobe=(wardrobe, 0, 0, (.6, 1.06), 1), wardrobe1=(F(wardrobe, .7, 'oak'), 0, 0, (.6, .76), 1), washstand=(washstand, 0, 0, (.5, .95), 1), washstand1=(F(washstand, 'oak', False), 0, 0, (.5, .65), 1), bedside=(bedside, 0, 0, (.42, .46), 1), desk=(desk, 0, 0, (.62, 1.22), 1), dressing_table=(dressing_table, 0, 0, (.5, 1.06), 1), sideboard=(sideboard, 0, 0, (.62, 2.25), 1),
    table_tea=(F(table_round, .38, .7, 'mahogany'), 13, .022, (.78, .78), 1), table_card=(table_sq, 17, .03, (.85, .85), 1), sea_chest=(sea_chest, 26, .15, (.54, .98), 1), sea_chest2=(F(sea_chest, 2), 26, .15, (.54, .98), 1), hatbox=(F(hatbox, 0), 1.2, .028, (.42, .42), 1), hatbox2=(F(hatbox, 1), 1.2, .028, (.42, .42), 1), hatbox3=(F(hatbox, 2), 1.2, .028, (.42, .42), 1), carpetbag=(F(carpetbag, 1), 6, .035, (.3, .54), 1), carpetbag2=(F(carpetbag, 2), 6, .035, (.3, .54), 1),
    flowers=(flowers, .9, .0012, (.25, .25), 1), flowers2=(F(flowers, 2), .9, .0012, (.25, .25), 1), flowers3=(F(flowers, 3), .9, .0012, (.25, .25), 1), lamp_crystal=(lamp_crystal, 0, 0, (.7, .7), 0), lamp_bowl=(lamp_bowl, 0, 0, (.3, .3), 0))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    import time
    for k, v in LIB.items(): t = time.time(); T = v[0]().arrays()[0]; assert np.isfinite(T).all(), k; print(f'{k:16s}{len(T):7d} tris lo {T.reshape(-1, 3).min(0).round(2)} hi {T.reshape(-1, 3).max(0).round(2)} foot {v[3]} {time.time()-t:.1f} s')
