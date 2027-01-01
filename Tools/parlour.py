"""Things people left lying in saloons and cabins: instruments, camera, pipes, parasols; folding screens, towel horses, the operator's headphones. Origin on the floor or table, back towards -x."""
import numpy as np
from meshlib import *
from props import rb
from smalls import sl, UP, M1
from fittings import ringt
from topside import plate
from scipy.interpolate import PchipInterpolator as pc
from labels import stick
PI = np.pi; lin = np.linspace; r_ = np.random.default_rng; F = lambda f, *a, **k: (lambda: f(*a, **k)); B, W = 'brass', 'mahogany'
def both(m, G, mat, U=None): m.grid(G, mat, U=U); m.grid(G, mat, U=U, flip=True)
# ---- strings
OUT = [(0, 0), (.0015, .030), (.006, .055), (.018, .080), (.045, .0985), (.078, .1035), (.108, .0985), (.130, .088), (.1385, .0835), (.143, .0715), (.155, .0610), (.175, .0550), (.192, .0545), (.210, .0575), (.226, .0660), (.2335, .0765), (.239, .0745), (.255, .0800), (.282, .0840), (.306, .0800), (.330, .0640), (.346, .0420), (.3535, .0200), (.355, 0)]
def fiddle(k=1., rib=.031, cello=False):                               # lies on its back, tail at x = 0, scroll towards +x; k scales a violin
    m = Mesh(); X, Y = np.array(OUT).T; s = lin(0, 1, 141); L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X), np.diff(Y)))]); L /= L[-1]; ox, oy = pc(L, X)(s)*k, pc(L, Y)(s)*k; T, E = W, 'black'; z0, z1 = .004*k, .004*k+rib; r = lin(-1, 1, 23)
    def skin(z, h, up, over=.0028):                                    # arched table or back with an overhanging edge
        cx = .178*k; w = lambda i, a: (oy[i]+over*k*min(1, oy[i]/(.02*k)))*a; G = [[(ox[i]+(ox[i]-cx)*over*k/(.18*k), w(i, a), z+(h*np.clip(1-abs(a)**2.4, 0, 1)**1.2*np.sin(PI*np.clip(ox[i]/(.355*k), .0, 1))**.45)*(1 if up else -1)) for a in r] for i in range(len(s))]; m.grid(G, T, flip=up)
        e = [(p[0][0], p[0][1]) for p in G]+[(p[-1][0], p[-1][1]) for p in G[::-1]]; m.tube([(a, b, z) for a, b in e], .0022*k, T, 7, closed=True)
    skin(z1, .0150*k, True); skin(z0, .004*k, False); [m.grid([[(a, q*b, z0) for a, b in zip(ox, oy)], [(a, q*b, z1) for a, b in zip(ox, oy)]], T, flip=q > 0) for q in (-1, 1)]
    zt = lambda x, y: z1+.0150*k*np.clip(1-abs(y/np.interp(x, ox, oy))**2.4, 0, 1)**1.2*np.sin(PI*x/(.355*k))**.45+.0004*k
    for q in (-1, 1):                                                  # f-holes
        P = [(.196, .0215), (.192, .0245), (.186, .0245), (.180, .0265), (.168, .0320), (.155, .0370), (.148, .0410), (.141, .0400), (.139, .0360)]; m.tube([(a*k, q*b*k, zt(a*k, b*k)) for a, b in P], [.0012*k, .0016*k, .0011*k, .0015*k, .0021*k, .0015*k, .0011*k, .0016*k, .0012*k], E, 7); [m.disc((a*k, q*b*k, zt(a*k, b*k)+.0008*k), c*k, E, 14) for a, b, c in ((.1945, .0195, .0036), (.1405, .0385, .0044))]
    zn = z1+.006*k; nx = .355*k; ex = nx+.130*k; zb = z1+.0150*k; H = .033*k; br = .163*k
    G = [[(x, .0117*k*np.sin(a)*w, z+.0140*k*(np.cos(a))-.004*k) for a in lin(-PI*.5, PI*.5, 11)] for x, w, z in ((br+.06*k, 1.75, zb+.012*k), (nx, 1.30, zn+.012*k), (ex, 1.0, zn+.0085*k))]; m.grid(G, E, flip=True); m.quads([[G[0][0], G[0][-1], G[-1][-1], G[-1][0]], [G[0][-1], G[0][0], G[-1][0], G[-1][-1]]], E); m.tris([[G[0][5], G[0][i+1], G[0][i]] for i in range(10)], E)      # fingerboard
    m.tube([(nx-.012*k, 0, z1-.010*k), (nx+.012*k, 0, zn-.004*k), (nx+.05*k, 0, zn-.001*k), (ex, 0, zn-.001*k), (ex+.02*k, 0, zn-.004*k)], [.018*k, .0135*k, .0108*k, .0100*k, .0100*k], T, 18); m.tube([(ex, -.012*k, zn+.0075*k), (ex, .012*k, zn+.0075*k)], .0024*k, E, 8)
    c = (ex+.085*k, zn-.020*k); [rb(m, *[tuple(min(a, b) if j == 0 else max(a, b) for a, b in zip((ex+.008*k, q*.0118*k, zn-.017*k), (ex+.070*k, q*.0068*k, zn+.003*k))) for j in (0, 1)], T, .002*k) for q in (-1, 1)]; rb(m, (ex+.008*k, -.0075*k, zn-.018*k), (ex+.072*k, .0075*k, zn-.012*k), T, .002*k); t = lin(0, 3.6*PI, 70); m.tube([(c[0]-.0+(.0150*k*(1-u/(4.4*PI)))*np.cos(PI*.75-u), 0, c[1]+.004*k+(.0150*k*(1-u/(4.4*PI)))*np.sin(PI*.75-u)) for u in t], [.0072*k*(1-.55*u/(3.6*PI)) for u in t], T, 10); m.cyl((c[0], -.0165*k, c[1]+.004*k), (c[0], .0165*k, c[1]+.004*k), .0052*k, T, 12)
    for j in range(4): q = 1 if j % 2 else -1; x = ex+(.016+.0145*j)*k; m.cyl((x, -q*.010*k, zn-.005*k), (x, q*.026*k, zn-.005*k), .0032*k, E, 9); g = Mesh(); g.add(M1(lambda a: sl(a, [(0, 0), (.0080, .003), (.0088, .009), (.004, .016), (0, .017)], E, n=14, k=14)), np.diag([k, .42*k, k])); m.add(g, rotx(-q*PI/2), (x, q*.026*k, zn-.005*k))
    plate(m, [(br, -.021*k, zb-.001*k), (br, .021*k, zb-.001*k), (br, .0185*k, zb+H*.75), (br, 0, zb+H*.98), (br, -.0185*k, zb+H*.75)], .0036*k, 'oak'); G = [[(x*k, w*k*a, zz+.0035*k*(1-a*a)) for a in lin(-1, 1, 9)] for x, w, zz in ((.004, .0075, z1+.004*k), (.05, .0125, zb+.006*k), (.105, .0215, zb+.013*k), (.113, .020, zb+.013*k))]; both(m, G, E)
    for j in range(4): u = (j-1.5)/1.5; m.tube([(.108*k, u*.0135*k, zb+.0165*k), (br, u*.0165*k, zb+H*(.985-.21*u*u)), (ex, u*.0080*k, zn+.0100*k), (ex+(.016+.0145*(3-j if j > 1 else j))*k, u*.004*k, zn-.003*k)], (.00045+.00012*j)*k**.6, 'steel', 5)
    if not cello: G = [[(.022+.030*np.cos(a)*q, -.045+.030*np.sin(a)*q, zt(.03, .045)+.008+.005*q*q) for a in lin(0, 2*PI, 25)] for q in (0, .5, .9, 1)]; both(m, G, E); m.cyl((.006, -.040, z1-.012), (.006, -.040, z1+.012), .0025, 'steel', 7)
    else: m.cyl((0, 0, z0+rib*.5), (-.06*k, 0, z0+rib*.5), .004*k, 'steel', 9); m.lathe([(0, 0), (.018*k, 0), (.014*k, .012*k), (0, .014*k)], E, (0, 0, 0), 14)
    return m
def bow(k=1.):                                                         # stick with its inward curve, hair, frog and screw; along x
    m = Mesh(); L = .73*k; u = lin(0, 1, 25); m.tube([(L*a, 0, .020*k-.016*k*np.sin(PI*a)**1.2) for a in u], [.0043*k-.0014*k*a for a in u], W, 9); m.quads([[(.03*k, -.005*k, .001), (L-.004*k, -.0045*k, .001), (L-.004*k, .0045*k, .001), (.03*k, .005*k, .001)][::e] for e in (1, -1)], 'linen'); rb(m, (.02*k, -.0055*k, .001), (.068*k, .0055*k, .019*k), 'black', .002); plate(m, [(L-.012*k, 0, .001), (L+.004*k, 0, .001), (L+.010*k, 0, .020*k), (L-.006*k, 0, .021*k)], .007*k, W); m.cyl((-.016*k, 0, .020*k), (0, 0, .020*k), .0046*k, B, 10); m.lathe([(0, 0), (.0025*k, .0006), (0, .001)], 'porcelain', (.044*k, -.0056*k, .010*k), 8); return m
def violin(): m = Mesh(); m.add(fiddle(), None, (-.18, 0, 0)); m.add(bow(), rotz(.10), (-.28, .135, .001)); return m
def cello():                                                           # leaning on a folding iron stand, bow hung on it
    m = Mesh(); k = 2.10; g = Mesh(); f = fiddle(k, .115, True); g.add(f, roty(-PI/2), (.06, 0, 0)); m.add(g, roty(-.16), (0, 0, .13)); K = 'iron'
    m.cyl((-.20, 0, .10), (-.20, 0, .98), .009, K, 10); [m.tube([(-.20, 0, .12), (-.16+.24*np.cos(a), .24*np.sin(a), .012)], .008, K, 9) for a in (0, PI*2/3, -PI*2/3)]; [m.tube([(-.20, 0, .20), (-.10, s*.14, .20), (.10, s*.15, .20), (.12, s*.15, .245)], .008, K, 9) for s in (-1, 1)]; m.tube([(-.20, 0, .97), (-.17, -.055, .97), (-.10, -.05, .97)], .007, K, 9); m.tube([(-.20, 0, .97), (-.17, .055, .97), (-.10, .05, .97)], .007, K, 9); m.add(bow(.96), roty(PI/2), (-.235, .03, .94)); return m
# ---- furniture that folds
def screen_():                                                         # four-leaf screen: mahogany frames with carved heads, silk panels in a gilt fillet, brass hinges
    m = Mesh(); P = [(-.12, -.76), (.12, -.38), (-.12, 0), (.12, .38), (-.12, .76)]; H = 1.62
    for i, (a, b) in enumerate(zip(P, P[1:])):
        a, b = A([*a, 0.]), A([*b, 0.]); d = norm(b-a); w = np.linalg.norm(b-a); n = A([d[1], -d[0], 0]); M = np.stack([n, d, A([0, 0, 1.])], 1); g = Mesh(); w0, w1 = .006, w-.006
        for y in (w0, w1-.036): rb(g, (-.012, y, .045), (.012, y+.036, H), W, .005); sl(g, [(0, 0), (.012, .004), (.016, .020), (.011, .035), (.013, .046)], W, (0, y+.018, 0), 16, 16)
        for z0, z1 in ((.12, .165), (.52, .56), (H-.05, H-.01)): rb(g, (-.010, w0+.03, z0), (.010, w1-.03, z1), W, .004)
        y = lin(w0, w1, 25); top = lambda q: H-.02+.075*np.sin(PI*(q-w0)/(w1-w0))**.8+.018*np.cos(4*PI*(q-w0)/(w1-w0)); [g.grid([[(s*.011, q, H-.045) for q in y], [(s*.011, q, top(q)) for q in y]], W, flip=s > 0) for s in (-1, 1)]; g.tube([(0, q, top(q)) for q in y], .013, W, 10); sl(g, [(0, 0), (.016, .008), (.021, .022), (.012, .038), (.016, .052), (0, .066)], W, (0, (w0+w1)/2, top((w0+w1)/2)+.006), 18, 18)
        for s in (-1, 1):
            Y = lin(w0+.036, w1-.036, 33); Z_ = lin(.56, H-.05, 7); g.grid([[(s*(.003+.0022*np.cos(q*2*PI/.052)*(1+.25*np.sin(z*9))), q, z) for q in Y] for z in Z_], 'velvet_green', flip=s > 0); rb(g, (min(0, s*.005), w0+.036, .165), (max(0, s*.005), w1-.036, .52), W, .002); rb(g, (min(s*.004, s*.009), w0+.075, .205), (max(s*.004, s*.009), w1-.075, .48), 'walnut', .003)
            for y0, y1, z0, z1 in ((w0+.036, w1-.036, .56, .566), (w0+.036, w1-.036, H-.056, H-.05), (w0+.036, w0+.042, .56, H-.05), (w1-.042, w1-.036, .56, H-.05)): rb(g, (min(s*.004, s*.009), y0, z0), (max(s*.004, s*.009), y1, z1), 'gilt', .001)
        m.add(g, M, a)
        if i: [m.cyl((a[0]+(.012 if a[0] > 0 else -.012), a[1], z-.035), (a[0]+(.012 if a[0] > 0 else -.012), a[1], z+.035), .005, B, 9) for z in (.30, .95, 1.45)]
    m.col = [(-.14, -.77, 0, .14, .77, 1.68)]; return m
def drape_(m, y0, y1, x, z, drop0, drop1, mat, sd=1, th=.004, waves=5, off=.015):         # cloth hung over a rail along y: falls on both sides, soft folds
    r = r_(sd); ph = r.uniform(0, 6, 4); u = lin(0, 1, 49); prof = [(-1, t) for t in lin(1, 0, 9)[:-1]]+[(np.sin(a), -.999) for a in lin(-PI/2, PI/2, 7)]+[(1, t) for t in lin(0, 1, 9)[1:]]
    def P(side, t, v):
        y = y0+(y1-y0)*v
        if t < 0: return (x+side*(off-.001), y, z+.014*np.sqrt(max(0, 1-side*side))+.002)
        d = drop0 if side < 0 else drop1; f = .012*t**.6*np.sin(waves*2*PI*v+ph[0]+side)+.006*t*np.sin(waves*4.3*PI*v+ph[1]); return (x+side*(off+.010*t)+f, y+(v-.5)*.02*t*np.sin(ph[2]), z-d*t-.006*np.sin(3*PI*v+ph[3])*t)
    G = [[P(a, b, v) for v in u] for a, b in prof]; Q = [[tuple(A(p)-[0, 0, th] if b < 0 else A(p)-[a*th, 0, 0]) for p in row] for row, (a, b) in zip(G, prof)]; m.grid(G, mat); m.grid(Q, mat, flip=True)
    for row, qrow in ((G[0], Q[0]), (G[-1], Q[-1])): m.tube([tuple((A(a)+b)/2) for a, b in zip(row, qrow)], th*.75, mat, 6)
def towel_horse():                                                     # turned mahogany horse with a bath towel and two huckaback towels
    m = Mesh()
    for y in (-.355, .355):
        for x0 in (-.11, .11): sl(m, [(.013, .03), (.016, .08), (.010, .12), (.012, .40), (.010, .70), (.015, .76), (.011, .80), (.014, .845), (.008, .865), (0, .872)], W, (x0, y, 0), 16, 40)
        rb(m, (-.135, y-.014, .018), (.135, y+.014, .050), W, .008); [m.lathe([(0, 0), (.015, .002), (.017, .012), (.010, .020)], W, (x0, y, 0), 14) for x0 in (-.11, .11)]; rb(m, (-.11, y-.008, .42), (.11, y+.008, .455), W, .005)
    for x, z in ((-.11, .83), (.11, .83), (0, .44), (0, .034)): m.cyl((x, -.355, z), (x, .355, z), .0095, W, 14)
    drape_(m, -.30, .27, .11, .83, .36, .44, 'linen', 2); drape_(m, -.28, -.02, -.11, .83, .30, .33, 'linen', 5, waves=2); drape_(m, .03, .29, -.11, .83, .26, .31, 'linen', 7, waves=2); m.col = [(-.13, -.37, 0, .13, .37, .85)]; return m
def drying_rack():                                                     # clothes horse of the crew and the laundry: two leaves of deal rails, washing over them
    m = Mesh(); L = 'pine'; H = 1.32; items = iter((('linen', .42, .38, 1), ('blanket', .55, .48, 2), ('linen', .30, .36, 3), ('canvas', .34, .30, 4), ('linen', .40, .42, 5), ('blanket_red', .36, .36, 6)))
    for s in (-1, 1):
        g = Mesh(); [rb(g, (-.012, y-.019, 0), (.012, y+.019, H), L, .003) for y in (-.60, .60)]; [g.cyl((0, -.60, z), (0, .60, z), .0115, L, 12) for z in (.22, .58, .94, H-.03)]
        for z, spans in ((H-.03, ((-.55, .02), (.08, .55))), (.94 if s > 0 else .58, ((-.46, .30),))):
            for a, b in spans: mat, d0, d1, sd = next(items); drape_(g, a, b, 0, z, d0, d1, mat, sd+(0 if s > 0 else 9), waves=4, off=.030)
        m.add(g, roty(s*.17), (-.225*s, 0, 0))
    [m.cyl((-.006, y-.012, H-.03), (-.006, y+.012, H-.03), .010, 'iron', 10) for y in (-.60, .60)]; [m.tube([(-.13, y, .56), (0, y, .53), (.13, y, .56)], .003, 'rope', 6) for y in (-.62, .62)]; m.col = [(-.24, -.62, 0, .24, .62, 1.33)]; return m
def concertina():                                                      # English concertina: fretted ends, buttons, six-sided bellows with gilt papers, thumb straps
    m = Mesh(); n = 6; hexa = lambda r, z: [(r*np.cos(a), r*np.sin(a), z) for a in np.arange(n)*PI/3+PI/6]; r = .088
    def ring(r0, z0, r1, z1, mat): a, b = hexa(r0, z0), hexa(r1, z1); m.quads([[a[i], a[(i+1) % n], b[(i+1) % n], b[i]] for i in range(n)], mat)
    for z, s in ((0, -1), (.122, 1)):
        ring(r, z, r, z+.034, W); c = hexa(r, z+.034); m.tris([[(0, 0, z+.034), c[i], c[(i+1) % n]] for i in range(n)], W); c = hexa(r, z); m.tris([[(0, 0, z), c[(i+1) % n], c[i]] for i in range(n)], W); [m.tube([*hexa(r-.004, h), hexa(r-.004, h)[0]], .0035, W, 7) for h in (z+.003, z+.031)]; [m.tube([*hexa(r+.0004, h), hexa(r+.0004, h)[0]], .0010, 'satin', 5) for h in (z+.012, z+.022)]
    zt = .156; [m.disc((x, y, zt+.0006), q, 'black', 12) for q, P in ((.0055, [(.055*np.cos(a), .055*np.sin(a)) for a in np.arange(6)*PI/3]), (.0035, [(.040*np.cos(a), .040*np.sin(a)) for a in np.arange(12)*PI/6+.2]), (.0028, [(.066*np.cos(a), .066*np.sin(a)) for a in np.arange(18)*PI/9+.1])) for x, y in P]; [m.lathe([(.0028, 0), (.0028, .003), (0, .0042)], 'porcelain', (x, y, zt), 10) for x in (-.016, -.005, .006, .017) for y in (-.022, -.010, .012, .024)]
    m.tube([(-.046, .012, zt), (-.050, .004, zt+.018), (-.046, -.012, zt+.020), (-.044, -.024, zt)], .004, 'leather_brown', 8); rb(m, (.036, -.024, zt), (.046, .020, zt+.010), B, .003); k = 6; h = (.122-.034)/k
    for i in range(k): z = .034+i*h; ring(r-.012, z, r-.001, z+h/2, 'leather_red'); ring(r-.001, z+h/2, r-.012, z+h, 'leather_red'); m.tube([*hexa(r-.001, z+h/2), hexa(r-.001, z+h/2)[0]], .0014, 'gilt', 5)
    return m
def parasol():                                                         # rolled silk parasol lying down: folded gores with a lace edge, ribs' tips, ferrule, carved crook
    m = Mesh(); g = Mesh(); sl(g, [(.0025, -.105), (.0040, -.10), (.0045, -.01), (.0090, .0), (.0090, .008), (.0055, .014)], B, n=14, k=18); a = lin(0, 2*PI, 97); prof = pc([0, .06, .25, .45, .52, .60, .625], [.007, .013, .023, .027, .021, .025, .028]); tw = lambda z: 2.2*z
    G = [[(prof(z)*(1+.26*np.cos(8*(t+tw(z)))+.10*np.cos(16*(t+tw(z))+1))*np.cos(t), prof(z)*(1+.26*np.cos(8*(t+tw(z)))+.10*np.cos(16*(t+tw(z))+1))*np.sin(t), z) for t in a] for z in lin(.008, .60, 24)]; g.grid(G, 'linen', closed=True); E = [[(p[0]*q, p[1]*q, z+.004*np.sin(24*t)) for p, t in zip(G[-1], a)] for q, z in ((1.02, .598), (1.12, .615), (1.18, .628))]; both(g, E, 'linen'); ringt(g, (0, 0, .50), .0265, .0028, 'satin', 25, 2)
    [g.lathe([(0, 0), (.0024, .001), (.0024, .010), (0, .012)], B, (.026*np.cos(t), .026*np.sin(t), .626), 7) for t in np.arange(8)*PI/4]; g.cyl((0, 0, .55), (0, 0, .80), .0055, 'satin', 12); sl(g, [(.0056, .79), (.0085, .794), (.0085, .806), (.0062, .81)], 'silver', n=14, k=10); g.tube([(0, 0, .80), (0, 0, .85), (.004, 0, .880), (.020, 0, .898), (.040, 0, .892), (.046, 0, .872)], [.0062, .0066, .0070, .0072, .0068, .0055], 'satin', 12); g.tube([(.004, 0, .806), (.016, .004, .77), (.012, .010, .72), (.020, .012, .66)], .0016, 'satin', 6)
    m.add(g, rotx(-PI/2)@rotz(PI/2), (0, -.40, .034)); return m
def kodak():                                                           # folding pocket camera set up on its bed: leathered body, bellows, brass shutter
    m = Mesh(); K = 'leather_black'; rb(m, (-.045, -.085, 0), (-.008, .085, .128), K, .012); [rb(m, (x0, -.0865, z0), (x1, .0865, z1), 'silver', .0008) for x0, x1, z0, z1 in ((-.0462, -.0068, .0005, .004), (-.0462, -.0068, .124, .1285))]; rb(m, (-.010, -.066, .010), (-.005, .066, .118), 'black', .002); rb(m, (-.008, -.056, .001), (.098, .056, .007), W, .002); rb(m, (-.008, -.054, -.0002), (.096, .054, .002), K, .001); [m.box((0, y-.0015, .007), (.092, y+.0015, .0095), B) for y in (-.030, .030)]
    n = 9; sq = lambda w, h, x: [(x, -w, .064-h), (x, w, .064-h), (x, w, .064+h), (x, -w, .064+h)]; X = lin(-.006, .072, 2*n+1); S = [sq((.050-.0245*(i/(2*n)))*(1 if i % 2 else .90), (.049-.024*(i/(2*n)))*(1 if i % 2 else .90), x) for i, x in enumerate(X)]; [m.quads([[a[i], a[(i+1) % 4], b[(i+1) % 4], b[i]] for i in range(4)], 'leather_red') for a, b in zip(S, S[1:])]
    rb(m, (.070, -.030, .030), (.077, .030, .100), 'black', .002); [m.cyl((.074, s*.034, .008), (.074, s*.034, .100), .0022, 'silver', 7) for s in (-1, 1)]; rb(m, (.066, -.037, .007), (.082, .037, .012), 'silver', .002); g = Mesh(); sl(g, [(.026, 0), (.026, .006), (.021, .009), (.016, .009), (.0145, .016), (.0115, .016), (.0105, .008), (0, .007)], B, n=34, k=26); g.disc((0, 0, .0085), .0104, 'port_in', 22); m.add(g, TOX, (.077, 0, .066)); [m.cyl((.078, 0, .066+s*.024), (.088, 0, .066+s*.024), .0045, B, 9) for s in (-1, 1)]; m.cyl((.080, -.026, .072), (.080, -.036, .078), .002, B, 6); sl(m, [(0, .012), (.004, .013), (.006, .020), (0, .026)], 'black', (.086, .040, 0), 10, 10)
    rb(m, (.076, .006, .098), (.092, .022, .113), 'black', .002); m.disc((.084, .014, .1134), .0052, 'glassy', 12); m.cyl((-.046, .0, .062), (-.0445, 0, .062), .006, 'enamel_red', 12); m.tube([(-.034, -.088, .040), (-.030, -.097, .064), (-.034, -.088, .090)], .004, K, 8); m.lathe([(0, 0), (.009, 0), (.009, .004), (0, .005)], 'silver', (-.027, .062, .128), 14); m.lathe([(0, 0), (.004, 0), (.005, .006), (0, .007)], B, (-.027, -.052, .128), 9); return m
TOX = roty(PI/2)
def cigar_box():                                                       # cedar box, lid thrown back, paper edging, two layers of banded Havanas
    m = Mesh(); C = 'oak'; [rb(m, a, b, C, .001) for a, b in (((-.07, -.11, 0), (.07, .11, .005)), ((-.07, -.11, 0), (-.065, .11, .048)), ((.065, -.11, 0), (.07, .11, .048)), ((-.07, -.11, 0), (.07, -.105, .048)), ((-.07, .105, 0), (.07, .11, .048)))]; g = Mesh(); rb(g, (0, -.11, 0), (.14, .11, .005), C, .001); stick(g, (.070, 0, 0), (0, 0, -1), .085, 'burgee', up=(1, 0, 0), h=.050); g.tube([(.004, -.108, .0025), (.137, -.108, .0025), (.137, .108, .0025), (.004, .108, .0025)], .0016, 'gilt', 6); m.add(g, roty(-1.88), (-.068, 0, .049)); m.tube([(-.068, -.108, .0475), (.068, -.108, .0475), (.068, .108, .0475), (-.068, .108, .0475), (-.068, -.108, .0475)], .0031, 'paper', 6); r = r_(5)
    for j, z in enumerate((.013, .029)):
        for i in range(8):
            if j and i in (2, 5, 6): continue
            x = -.056+.016*i; o = r.uniform(-.004, .004); c = Mesh(); sl(c, [(0, 0), (.0035, .001), (.0068, .012), (.0077, .05), (.0076, .12), (.0060, .150), (.0030, .160), (0, .162)], 'hide_tan', n=14, k=26); sl(c, [(.0079, .108), (.0081, .110), (.0081, .124), (.0079, .126)], 'enamel_red', n=14, k=6); m.add(c, rotx(-PI/2), (x, -.081+o, z))
    m.lathe([(0, 0), (.0078, .001), (.0078, .022), (0, .024)], B, (.085, -.06, 0), 14); return m
def pipe_set():                                                        # briar in its rest, a second pipe, copper tobacco jar with its lid, box of matches
    m = Mesh()
    def pipe(c, M, bowl=W):
        g = Mesh(); sl(g, [(0, -.020), (.010, -.018), (.0165, -.008), (.0185, .008), (.0180, .022), (.0165, .0265), (.0135, .0270), (.0110, .024), (.0100, .004), (0, 0)], bowl, n=26, k=36); g.disc((0, 0, .012), .0105, 'coal', 14); g.tube([(-.010, 0, -.008), (-.030, 0, -.004), (-.052, 0, .002)], [.0085, .0062, .0056], bowl, 14); g.tube([(-.050, 0, .0015), (-.056, 0, .003)], .0063, 'silver', 14); g.tube([(-.055, 0, .003), (-.080, 0, .009), (-.105, 0, .012), (-.122, 0, .009)], [.0056, .0046, .0040, .0042], 'black', 12); m.add(g, M, c)
    pipe((.062, .065, .040), rotz(-.4)@roty(.10)); rb(m, (.020, .035, 0), (.075, .100, .010), 'oak', .003); m.tube([(.050, .046, .008), (.048, .054, .024), (.056, .076, .024), (.056, .084, .008)], .003, B, 7); pipe((.040, .125, .019), rotz(2.2)@rotx(1.2), 'satin')
    sl(m, [(0, 0), (.044, 0), (.047, .004), (.046, .012), (.043, .020), (.043, .078), (.046, .084), (.048, .090), (.046, .094), (.036, .104), (.016, .110), (.007, .113), (.007, .118), (.011, .124), (.009, .131), (0, .134)], 'copper', (0, -.06, 0), 40, 54); ringt(m, (0, -.06, .050), .0435, .0016, B, 41, 2); rb(m, (-.045, .02, 0), (-.005, .072, .014), 'paper', .001); rb(m, (-.0455, .024, .001), (-.0045, .068, .013), 'enamel_red', .0005); m.cyl((-.030, .05, .0155), (.010, .062, .0155), .0011, 'pine', 5); return m
# ---- Marconi room
def headphones():                                                      # two receivers on a sprung steel band, plaited cord to its plug
    m = Mesh(); K = 'black'; a = lin(-PI*.52, PI*.52, 27)
    for s in (-1, 1): g = Mesh(); sl(g, [(0, 0), (.026, 0), (.031, .003), (.033, .010), (.033, .020), (.030, .024), (.024, .025), (.011, .019), (.006, .010), (0, .010)], K, n=34, k=34); sl(g, [(0, -.012), (.022, -.012), (.0255, -.009), (.0265, -.001), (.0265, .002)], B, n=30, k=16); m.add(g, rotx(s*PI/2), (0, s*.082, .034)); m.tube([(0, s*.094, .034), (.012, s*.098, .040), (.020, s*.096, .044)], .003, 'steel', 7)
    for o in (-.006, .006): both(m, [[(.014+.118*np.cos(t)+.0, .096*np.sin(t), .044+o+q) for t in a] for q in (-.0035, .0035)], 'steel')
    m.tube([(.133, -.012, .038), (.133, .012, .038)], .0065, 'leather_brown', 8); t = lin(0, 1, 60); [m.tube([(-.015-.15*u+.0022*np.cos(50*u+p), s*.082*(1-u)**1.5+.05*np.sin(5*u)*u+.0022*np.sin(50*u+p), .012*(1-u)+.0045) for u in t], .0018, 'rope', 5) for s, p in ((-1, 0), (1, 2))]; m.cyl((-.165, -.05, .006), (-.205, -.056, .006), .0055, K, 10); m.cyl((-.205, -.056, .006), (-.225, -.059, .006), .0028, B, 8); return m
def pneu_tube():                                                       # end of the pneumatic tube from the enquiry office: brass pipe, flap, wire basket with a carrier
    m = Mesh(); P = [(.10, 0, 1.42), (.10, 0, .62), (.105, 0, .52), (.125, 0, .43), (.165, 0, .365)]; m.tube(P, .040, B, 28); [m.add(M1(lambda g: sl(g, [(.040, 0), (.056, 0), (.057, .003), (.057, .015), (.056, .018), (.040, .018)], B, n=30, k=14)), None, (.10, 0, z)) for z in (.70, .72, 1.40)]; [m.lathe([(.005, 0), (.005, .006), (0, .009)], B, (.10+.048*np.cos(a), .048*np.sin(a), .738), 6) for a in np.arange(6)*PI/3]
    for z in (.84, 1.22): rb(m, (0, -.05, z-.03), (.010, .05, z+.03), B, .003); m.tube([(.008, 0, z), (.060, 0, z)], .009, B, 10); ringt(m, (.10, 0, z), .043, .005, B, 29, 2)
    d = norm(A(P[-1])-P[-2]); e = A(P[-1]); M = np.stack([norm(np.cross([0, 1., 0], d)), A([0, 1., 0]), d], 1); m.add(M1(lambda g: sl(g, [(.040, -.02), (.050, -.018), (.050, -.006), (.044, 0)], B, n=30, k=10)), M, e); g = Mesh(); g.lathe([(0, 0), (.048, 0), (.048, .004), (0, .005)], B, n=30); g.cyl((-.048, -.02, .002), (-.048, .02, .002), .005, B, 9); m.add(g, M@roty(-.9), e+d*.02+M[:, 0]*-.020)
    Y = lin(-.10, .10, 9); K = 'steel'; [m.tube([(.02, y, .26), (.03, y, .02), (.26, y, .02), (.30, y, .13)], .0018, K, 5) for y in Y]; [m.tube([(x0, -.10, z0), (x0, .10, z0)], .0022, K, 6) for x0, z0 in ((.026, .16), (.030, .02), (.11, .02), (.19, .02), (.26, .02))]; m.tube([(.02, -.10, .26), (.02, .10, .26), (.30, .10, .13), (.30, -.10, .13), (.02, -.10, .26)], .0035, K, 7); g = Mesh(); sl(g, [(0, 0), (.030, .002), (.034, .010), (.034, .016), (.028, .018), (.028, .112), (.034, .114), (.034, .122), (.030, .128), (0, .130)], 'leather_brown', n=26, k=30); [ringt(g, (0, 0, z), .0335, .0025, 'felt', 27, 2) for z in (.013, .118)]; m.add(g, rotx(-PI/2)@rotz(.3), (.15, -.06, .058)); return m
LIB = dict(violin=(violin, .5, .002, (.5, .22), 1), cello=(cello, 3.2, .03, (.4, .46), 1), screen=(screen_, 9, .02, (.32, 1.56), 1), towel_horse=(towel_horse, 3, .006, (.28, .76), 1), drying_rack=(drying_rack, 6, .01, (.52, 1.28), 1), concertina=(concertina, 1.4, .003, (.2, .2), 1), parasol=(parasol, .4, .001, (.12, 1.05), 1), kodak=(kodak, .9, .001, (.15, .18), 1), cigar_box=(cigar_box, .5, .0008, (.24, .24), 1), pipe_set=(pipe_set, .4, .0004, (.16, .3), 1), headphones=(headphones, .5, .0003, (.30, .22), 1), pneu_tube=(pneu_tube, 0, 0, (.30, .24), 0))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    import time
    for k, v in LIB.items(): t = time.time(); m = v[0](); T = m.arrays()[0]; assert np.isfinite(T).all(), k; print(f'{k:15s}{len(T):7d} tris lo {T.reshape(-1, 3).min(0).round(3)} hi {T.reshape(-1, 3).max(0).round(3)} foot {v[3]} {time.time()-t:.1f} s')
