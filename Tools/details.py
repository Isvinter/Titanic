"""Second set of fittings: cabin and saloon details, luggage, galley, crew, engine-room and deck gear. Same conventions as props.py. Origin on the floor (or on the table top / at the wall), back towards -x."""
import numpy as np
from meshlib import *
from props import rb, cushion, legs, PI
q_ = np.random.default_rng
def _smooth(prof):                                                     # turned parts: rounded between corners, corners sharper than 50 degrees stay
    p = A(prof, float); n = len(p)
    if n < 4: return prof
    d = np.diff(p, axis=0); a = np.degrees(np.arctan2(d[:, 1], d[:, 0])); turn = np.abs((np.diff(a)+180) % 360-180); hard = np.concatenate([[True], (turn > 50) | (np.minimum(np.linalg.norm(d[:-1], axis=1), np.linalg.norm(d[1:], axis=1)) < .012), [True]]); T = np.zeros_like(p)
    for i in range(1, n-1): T[i] = 0 if hard[i] else (p[i+1]-p[i-1])/2
    out = [p[0]]
    for i in range(n-1):
        t0 = T[i] if not hard[i] else (d[i] if hard[i+1] else d[i]*1.5-T[i+1]*.5); t1 = T[i+1] if not hard[i+1] else (d[i] if hard[i] else d[i]*1.5-T[i]*.5); k = 1 if hard[i] and hard[i+1] else 4
        for u in np.linspace(0, 1, k+1)[1:]: h = (2*u**3-3*u**2+1, u**3-2*u**2+u, -2*u**3+3*u**2, u**3-u**2); out.append(h[0]*p[i]+h[1]*t0+h[2]*p[i+1]+h[3]*t1)
    out = A(out); out[:, 0] = np.maximum(out[:, 0], 0); return out
_lathe = Mesh.lathe
class Mesh(Mesh):
    def lathe(s, prof, m, c=(0, 0, 0), n=24, arc=(0, 2*np.pi)): return _lathe(s, _smooth(prof), m, c, n, arc)
def M_(f): m = Mesh(); f(m); return m
def cloth(m, P0, P1, h0, h1, mat, amp=.025, waves=7, dir=(1, 0), n=40):  # hanging cloth between two points, folds along dir
    P0, P1 = A(P0, float), A(P1, float); t = np.linspace(0, 1, n); G = []
    for z, a in ((h1, .55), (h0+(h1-h0)*.5, .85), (h0, 1.1)): G.append([(*(P0+(P1-P0)*u+A(dir)*amp*a*np.sin(u*waves*2*PI)), z) for u in t])
    m.grid(G, mat)
# ---- table-top things
def jug():                                                             # wash bowl with ewer
    m = Mesh(); m.lathe([(0, .005), (.09, 0), (.10, .02), (.17, .10), (.185, .105), (.165, .098), (.09, .03), (0, .025)], 'porcelain', n=28); m.lathe([(0, .03), (.06, .03), (.095, .11), (.09, .17), (.05, .24), (.045, .27), (.065, .31), (.055, .305), (.035, .27), (0, .26)], 'porcelain', n=24)
    m.tube([(0, .05, .27), (0, .12, .25), (0, .125, .18), (0, .09, .12)], .010, 'porcelain', 8); m.lathe([(.0915, .15), (.093, .155), (.0915, .16)], 'gilt', n=24); return m
def carafe(glasses=2, cap=False):                                      # water bottle with tumblers; in small cabins one stands upside down on its neck
    m = Mesh(); m.lathe([(0, .002), (.045, 0), (.060, .006), (.067, .030), (.066, .060), (.055, .095), (.034, .125), (.022, .145), (.0195, .170), (.0205, .195), (.026, .204), (.024, .205), (.018, .194), (.017, .170), (.019, .146), (.031, .124), (.052, .094), (.062, .060), (.063, .030), (.056, .010), (0, .008)], 'crystal', n=32)
    if cap: m.lathe([(.036, .150), (.0315, .238), (.027, .244), (0, .244)], 'crystal', n=24)
    else: m.lathe([(0, .200), (.016, .200), (.0175, .208), (.012, .214), (.022, .232), (.018, .252), (0, .260)], 'crystal', n=12)
    [m.lathe([(0, .001), (.027, 0), (.029, .004), (.036, .100), (.034, .100), (.027, .010), (0, .009)], 'crystal', (x, y, 0), 20) for x, y in ((.02, .12), (-.05, -.10))[:glasses]]; return m
def books(n=4, sd=1):                                                  # a pile lying on a table, the top one sometimes askew
    from library import lying, BIND
    m = Mesh(); r = q_(sd); z = 0
    for i in range(n): t, h, d = r.uniform(.020, .042), r.uniform(.18, .23), r.uniform(.12, .155); g = lying(t, h, d, BIND[r.integers(6)], r); z += t+.0005; m.add(g, rotz(r.uniform(-.3, .3))@A([[1, 0, 0], [0, 1, 0], [0, 0, 1.]]), (d/2, -h/2, z))
    return m
def bottle(kind='bordeaux'): from library import flask; return flask(kind, 24)
def cooler(): m = Mesh(); m.lathe([(0, 0), (.07, 0), (.075, .01), (.095, .20), (.105, .205), (.09, .20), (.07, .02), (0, .02)], 'silver', n=24); m.add(bottle(), roty(.25)@rotz(.4), (-.02, .01, .05)); return m
def glasses(): return M_(lambda m: [m.lathe([(0, 0), (.032, .002), (.006, .008), (.005, .07), (.03, .10), (.032, .15), (.029, .15), (.027, .10), (0, .08)], 'crystal', (x, y, 0), 16) for x, y in ((0, 0), (.08, .06), (.05, -.09))])
def ashtray(): m = Mesh(); m.lathe([(0, .004), (.05, 0), (.065, .03), (.055, .03), (.045, .008), (0, .01)], 'crystal', n=20); m.tube([(.0, .02, .03), (.03, .085, .036)], .008, 'leather_red', 8); return m
def cards():
    m = Mesh(); r = q_(4)
    for i in range(18): b = Mesh(); b.box((-.031, -.044, 0), (.031, .044, .0006), 'paper'); a = r.uniform(0, 6.28); R_ = .02 if i < 6 else r.uniform(.1, .3); t = r.uniform(0, 6.28); m.add(b, rotz(a), (R_*np.cos(t), R_*np.sin(t), .0007*(i+1)))
    return m
def plates(): return M_(lambda m: [m.lathe([(0, .004), (.07, .0), (.125, .016), (.125, .019), (.07, .006), (0, .008)], 'china', (0, 0, .0075*i), 24) for i in range(12)])
def cups(): return M_(lambda m: [m.lathe([(0, 0), (.026, 0), (.042, .055), (.039, .055), (.022, .006), (0, .006)], 'china', (x, y, z), 14) for x in (-.09, 0, .09) for y in (-.14, -.05, .05, .14) for z in (0, .03)])
# ---- luggage and clothes
def boots():
    m = Mesh()
    for y in (-.07, .06):
        G = []
        for z, x0, x1, w in ((.0, -.09, .19, .042), (.03, -.09, .19, .045), (.06, -.085, .14, .042), (.10, -.08, .04, .038), (.18, -.085, .035, .042), (.25, -.09, .045, .048)): a = np.linspace(0, 2*PI, 21); G.append([((x0+x1)/2+(x1-x0)/2*np.sign(np.cos(t))*abs(np.cos(t))**.8, y+w*np.sin(t), z) for t in a])
        m.grid(G, 'leather_brown', closed=True); m.box((-.09, y-.04, 0), (-.03, y+.04, .025), 'black')
    return m
def coat(sd=1):                                                        # coat on a wall hook; origin at the hook
    m = Mesh(); mt = ('black', 'blanket', 'canvas', 'velvet_green')[sd % 4]; a = np.linspace(-PI/2, PI/2, 24); G = [[(.02+d*(.55+.45*np.cos(t))*(1+.10*np.sin(9*t+z*3)), w*np.sin(t), -z) for t in a] for z, w, d in ((-.02, .05, .05), (.0, .075, .06), (.03, .13, .07), (.06, .175, .08), (.10, .20, .095), (.18, .205, .11), (.30, .20, .12), (.45, .195, .122), (.65, .21, .13), (.85, .23, .14), (1.05, .25, .15))]
    m.grid(G, mt, flip=True); [m.tube([(.06, s*.14, -.05), (.07, s*.185, -.10), (.085, s*.215, -.20), (.10, s*.225, -.35), (.115, s*.215, -.50), (.125, s*.20, -.62)], [.035, .052, .054, .050, .046, .044], mt, 12) for s in (-1, 1)]; m.tube([(.0, 0, .03), (.05, 0, .02), (.06, 0, .06)], .006, 'brass', 6); return m
def oilskin(): m = coat(1); m.mats = ['gold' if k == 'blanket' else k for k in m.mats]; return m
def bowler():                                                          # stiff felt, rolled brim, silk band
    m = Mesh(); a = np.linspace(0, 2*PI, 41); P = [(.150, .020), (.156, .024), (.160, .018), (.152, .010), (.130, .004), (.104, .003), (.100, .010)]+[(.100*np.cos(t)**.55, .030+.098*np.sin(t)**.9) for t in np.linspace(0, PI/2-.02, 13)]+[(.0, .128)]
    m.grid([[(r*1.12*np.cos(t), r*.92*np.sin(t), z+(.013*np.cos(2*t)*(r-.10)/.05 if r > .10 else 0)) for t in a] for r, z in P], 'felt', closed=True); m.grid([[(r*1.12*np.cos(t), r*.92*np.sin(t), z) for t in a] for r, z in ((.1016, .006), (.1022, .030), (.1006, .031))], 'black', closed=True); return m
def teddy():
    m = Mesh(); E = lambda c, r, mt='blanket': m.grid([[A(c)+A(r)*A([np.cos(u)*np.cos(v), np.cos(u)*np.sin(v), np.sin(u)]) for v in np.linspace(0, 2*PI, 17)] for u in np.linspace(-PI/2, PI/2, 9)], mt, closed=True)
    E((0, 0, .10), (.075, .075, .095)); E((.01, 0, .235), (.06, .062, .058)); [E((0, s*.05, .285), (.015, .025, .025)) for s in (-1, 1)]; E((.06, 0, .225), (.03, .028, .024), 'canvas'); E((.088, 0, .232), (.008, .010, .007), 'black'); [E((.055, s*.025, .25), (.008, .008, .008), 'black') for s in (-1, 1)]; [E((.09, s*.06, .035), (.075, .032, .034)) for s in (-1, 1)]; [E((.04, s*.095, .14), (.045, .028, .055)) for s in (-1, 1)]; return m
def basket(fill=None):
    m = Mesh(); a = np.linspace(0, 2*PI, 33); m.grid([[(r*1.15*np.cos(t), r*.85*np.sin(t), z) for t in a] for r, z in ((0, .01), (.17, 0), (.23, .24), (.245, .25), (.22, .24), (.16, .02), (0, .02))], 'wicker', closed=True); m.tube([(0, .20*np.cos(t), .24+.22*np.sin(t)) for t in np.linspace(0, PI, 13)], .012, 'wicker', 8); r = q_(5)
    if fill: [m.lathe([(0, 0), (.028, .012), (.038, .04), (.028, .07), (0, .08)], fill, (r.uniform(-.16, .16), r.uniform(-.12, .12), .14+r.uniform(0, .06)), 10) for _ in range(22)]
    return m
# ---- cabin and saloon furniture
def stool(top='velvet_red', wood='mahogany'): m = Mesh(); legs(m, .40, .34, .40, .018, wood, .03); rb(m, (-.17, -.2, .38), (.17, .2, .42), wood); cushion(m, (-.16, -.19, .41), (.16, .19, .48), top); return m
def rug(l=1.9, w=1.0, mat='carpet_blue'): m = Mesh(); rb(m, (-l/2, -w/2, .002), (l/2, w/2, .012), mat, .004); [rb(m, a, b, 'velvet_red', .002) for a, b in (((-l/2+.08, -w/2+.08, .010), (l/2-.08, -w/2+.13, .0135)), ((-l/2+.08, w/2-.13, .010), (l/2-.08, w/2-.08, .0135)), ((-l/2+.08, -w/2+.08, .010), (-l/2+.13, w/2-.08, .0135)), ((l/2-.13, -w/2+.08, .010), (l/2-.08, w/2-.08, .0135)))]; [m.tube([(s*l/2, y, .006), (s*(l/2+.05), y+.008, .004)], .004, 'linen', 4) for s in (-1, 1) for y in np.linspace(-w/2+.02, w/2-.02, 24)]; return m
def towels(): m = Mesh(); [m.tube([(0, s*.26, 0), (.07, s*.26, 0)], .006, 'brass', 6) for s in (-1, 1)]; m.tube([(.07, -.28, 0), (.07, .28, 0)], .008, 'brass', 8); [rb(m, (.055, y-.10, -h), (.085, y+.10, .012), 'linen', .012) for y, h in ((-.12, .48), (.12, .40))]; return m
def coat_stand(): m = Mesh(); m.lathe([(.03, 0), (.022, .5), (.026, 1.0), (.018, 1.7), (.03, 1.74), (0, 1.80)], 'mahogany', n=14); [m.tube([(.22*np.cos(a), .22*np.sin(a), .01), (.12*np.cos(a), .12*np.sin(a), .10), (0, 0, .26)], .014, 'mahogany', 8) for a in np.arange(4)*PI/2]; [m.tube([(0, 0, z), (.12*np.cos(a), .12*np.sin(a), z+.03), (.17*np.cos(a), .17*np.sin(a), z+.12)], .009, 'brass', 6) for z in (1.45, 1.62) for a in np.arange(3)*2*PI/3+z]; c = __import__('details6').coat('wool_grey', 'black', 1.0, 'wool_black'); m.add(c, None, (.06, 0, 1.58)); c = bowler(); m.add(c, None, (0, 0, 1.76)); m.col = [(-.2, -.2, 0, .2, .2, .12), (-.14, -.2, .12, .2, .2, 1.85)]; return m
def fern(R=.42, h=.95, sd=2, pot='bronze', kentia=False):              # jardiniere or tub with arching fronds
    m = Mesh(); r = q_(sd); m.lathe([(0, 0), (.13, 0), (.15, .03), (.17, .22), (.19, .30), (.175, .30), (.155, .26), (0, .255)] if kentia else [(0, 0), (.15, 0), (.13, .03), (.045, .07), (.035, .45), (.06, .52), (.16, .60), (.18, .74), (.165, .74), (.14, .70), (0, .70)], pot, n=24); z0 = .26 if kentia else .70; N = 15 if kentia else 26
    for i in range(N):
        a = i*2.4+r.uniform(-.2, .2); t = (i+.5)/N; d = A([np.cos(a), np.sin(a), 0]); L = R*(1.0+.35*r.random())*(.65+.5*t)*(.74 if kentia else 1); H = (h*(1.15-.55*t) if kentia else .32*(1.2-t)); u = np.linspace(0, 1, 13); P = [A([0, 0, z0])+d*(L*(k**1.25))+A([0, 0, H*(1.9*k-1.25*k*k) if kentia else H*(2.1*k-2.4*k*k)]) for k in u]; m.tube(P, [.007*(1-.7*k) if kentia else .0035 for k in u], 'leaf', 5, caps=False); S = np.cross(d, [0, 0, 1.]); Q = []
        for j in range(2 if not kentia else 4, 13):
            for s in (-1, 1):
                for o in ((0, .5) if kentia else (0, .33, .66)):
                    if j == 12 and o: continue
                    p = P[j]*(1-o)+P[min(12, j+1)]*o; k = u[j]+o/12; ll = (.24 if kentia else .085)*np.sin(PI*min(1, k*.92+.06))**.7; w = .016 if kentia else .010; f = (P[min(12, j+1)]-P[j-1]); f = f/np.linalg.norm(f); e = p+(S*s*.80+f*.6-A([0, 0, .32 if kentia else .15]))*ll; mid = (p+e)/2+A([0, 0, .015]); Q.append([p, mid+f*w, e, mid-f*w] if s > 0 else [p, mid-f*w, e, mid+f*w])
        m.quads(Q, 'leaf')
    m.col = [(-.17, -.17, 0, .17, .17, z0+.04), (-.10, -.10, z0, .10, .10, z0+(h*.55 if kentia else .25))]; return m
def statue(): m = Mesh(); rb(m, (-.2, -.2, 0), (.2, .2, .08), 'marble_dark'); m.lathe([(.16, .08), (.13, .14), (.12, .80), (.15, .86), (.18, .88), (.18, .92), (0, .92)], 'marble_dark', n=24); m.lathe([(0, .92), (.10, .92), (.10, .94), (.04, .97), (.035, 1.01), (.08, 1.05), (.15, 1.15), (.17, 1.28), (.14, 1.38), (.11, 1.42), (.12, 1.45), (.17, 1.48), (.165, 1.49), (.10, 1.45), (0, 1.44)], 'marble', n=32); [m.tube([(0, s*.16, 1.22), (0, s*.23, 1.28), (0, s*.22, 1.38), (0, s*.13, 1.41)], .014, 'marble', 8) for s in (-1, 1)]; return m
def clock_dial(m, c, r): P = [(c[0], c[1]+r*np.cos(a), c[2]+r*np.sin(a)) for a in np.linspace(0, 2*PI, 41)]; uv = lambda p: (.5-(p[1]-c[1])/(2*r), .5-(p[2]-c[2])/(2*r)); m.tris([[c, a, b] for a, b in zip(P, P[1:])], 'clockface', None, [[uv(c), uv(a), uv(b)] for a, b in zip(P, P[1:])])   # face towards +x, hands by the material
def wall_clock(): m = Mesh(); m.lathe([(0, 0), (.20, 0), (.21, .03), (.19, .06), (.165, .055)], 'mahogany', n=40); m.lathe([(.171, .054), (.168, .062), (.160, .052)][::-1], 'brass', n=40); o = Mesh(); o.add(m, roty(PI/2)); clock_dial(o, (.050, 0, 0), .168); return o
def notice(): m = Mesh(); rb(m, (0, -.35, 0), (.03, .35, .55), 'oak', .008); m.box((.029, -.31, .04), (.032, .31, .51), 'cork'); r = q_(8); [m.box((.033, y, z), (.0335, y+.13, z+.17), 'paper') for y, z in ((-.28, .30), (-.10, .28), (.10, .31), (-.24, .08), (-.05, .07), (.13, .09))]; return m
def spittoon(): return M_(lambda m: m.lathe([(0, 0), (.09, 0), (.13, .04), (.12, .10), (.06, .13), (.12, .17), (.13, .175), (.05, .13), (.04, .06), (0, .05)], 'brass', n=24))
def bar():                                                             # smoke-room bar: panelled counter with a foot rail, back bar with mirrors, rows of bottles and glasses
    from library import flask, tumbler
    m = Mesh(); r = q_(11); W_ = 'mahogany'; rb(m, (.30, -1.1, 0), (.42, 1.1, 1.02), W_); rb(m, (.20, -1.17, 1.02), (.60, 1.17, 1.065), 'marble_dark', .012); rb(m, (.42, -1.12, 0), (.45, 1.12, .12), W_, .006); rb(m, (.42, -1.12, .93), (.46, 1.12, 1.02), W_, .012)
    for y in np.linspace(-1.08, 1.08, 6): rb(m, (.42, y-.035, .12), (.445, y+.035, .93), W_, .005); m.lathe([(0, 0), (.026, 0), (.030, .03), (.018, .07), (0, .08)], 'gilt', (.45, y, .84), 10)
    for y0, y1 in zip(np.linspace(-1.08, 1.08, 6)[:-1], np.linspace(-1.08, 1.08, 6)[1:]): rb(m, (.42, y0+.075, .20), (.434, y1-.075, .85), 'mahogany', .010); [m.tube([(.436, a, b) for a, b in ((y0+.10, .23), (y1-.10, .23), (y1-.10, .82), (y0+.10, .82))], .0035, 'gilt', 5, closed=True)]
    m.tube([(.62, -1.05, .16), (.62, 1.05, .16)], .02, 'brass', 10); [(m.tube([(.45, y, .10), (.55, y, .10), (.62, y, .16)], .011, 'brass', 7), m.lathe([(0, -.022), (.024, -.018), (.024, .018), (0, .022)], 'brass', (.62, y, .16), 12)) for y in (-1.0, -.33, .33, 1.0)]
    [rb(m, (-.42, -1.1, z), (-.18, 1.1, z+.03), W_) for z in (.0, .85, 1.25, 1.62, 2.0)]; [rb(m, (-.42, y-.02, 0), (-.18, y+.02, 2.03), W_) for y in (-1.1, -.37, .37, 1.1)]; rb(m, (-.44, -1.14, 2.03), (-.14, 1.14, 2.09), W_, .015); [m.box((-.18, -1.08, z+.006), (-.177, 1.08, z+.024), 'gilt') for z in (.85, 1.25, 1.62)]
    m.quad((-.41, -1.08, .9), (-.41, 1.08, .9), (-.41, 1.08, 2.0), (-.41, -1.08, 2.0), 'mirror')
    for y0, y1 in ((-1.08, -.39), (-.35, .35), (.39, 1.08)): rb(m, (-.20, y0+.005, .05), (-.185, y1-.005, .84), W_, .005); rb(m, (-.185, y0+.06, .12), (-.178, y1-.06, .77), W_, .006); m.cyl((-.185, y1-.03, .45), (-.160, y1-.03, .45), .010, 'brass', 10)
    S = ['bordeaux', 'champagne', 'whisky', 'port', 'gin', 'liqueur', 'hock', 'whisky', 'port']; i = 0; G = {k: flask(k) for k in set(S)}; T = {k: tumbler(k) for k in ('tumbler', 'wine', 'coupe', 'brandy')}
    for z in (.88, 1.28):
        for c in (-.72, 0, .72):
            k = [S[(i+j) % 9] for j in (0, 1)]; i += 2
            for j, y in enumerate(np.linspace(-.27, .27, 6)): [r.random() < (.93 if x < -.3 else .7) and m.add(G[k[j//3]], rotz(r.uniform(-.35, .35)), (x+r.uniform(-.008, .008), c+y, z)) for x in (-.36, -.245)]
    for c, k in ((-.72, 'wine'), (0, 'coupe'), (.72, 'brandy')): [r.random() < .92 and m.add(T[k], None, (x, c+y, 1.65)) for y in np.linspace(-.28, .28, 6) for x in (-.36, -.25)]
    [m.add(T['tumbler'], None, (.30+r.uniform(-.02, .02), y, 1.065)) for y in (-.95, -.86, -.78, .40)]; m.add(G['whisky'], None, (.33, .52, 1.065)); m.add(G['liqueur'], None, (.30, -.60, 1.065)); rb(m, (.25, .72, 1.065), (.45, .98, 1.075), 'silver', .004); [m.add(T['coupe'], None, (x, y, 1.075)) for x, y in ((.31, .79), (.39, .85), (.31, .91))]
    m.col = [(-.44, -1.14, 0, -.14, 1.14, 2.09), (.20, -1.17, 0, .62, 1.17, 1.065)]; return m
def cot(): m = Mesh(); rb(m, (-.55, -.32, .32), (.55, .32, .36), 'panel_white'); [m.tube([(x, y, .34), (x, y, .92)], .008, 'brass', 6) for x in np.linspace(-.55, .55, 12) for y in (-.32, .32)]; [m.tube([(x, y, .34), (x, y, .92)], .008, 'brass', 6) for y in np.linspace(-.32, .32, 7) for x in (-.55, .55)]; m.tube([(-.55, -.32, .92), (.55, -.32, .92), (.55, .32, .92), (-.55, .32, .92)], .013, 'brass', 8, closed=True); legs(m, .62, 1.08, .34, .018, 'panel_white', .02, False); cushion(m, (-.52, -.29, .36), (.52, .29, .47), 'linen'); cushion(m, (-.50, -.2, .45), (-.28, .2, .54), 'linen'); cushion(m, (-.2, -.30, .44), (.53, .30, .51), 'blanket'); return m
def screen_(): m = Mesh(); P = [(-.12, -.75), (.12, -.25), (-.12, .25), (.12, .75)]; [(m.quads([[(*a, .05), (*b, .05), (*b, 1.65), (*a, 1.65)]], 'velvet_green'), m.quads([[(*b, .05), (*a, .05), (*a, 1.65), (*b, 1.65)]], 'velvet_green')) for a, b in zip(P, P[1:])]; [m.tube([(*p, 0), (*p, 1.72)], .016, 'mahogany', 8) for p in P]; [m.tube([(*a, z), (*b, z)], .013, 'mahogany', 6) for a, b in zip(P, P[1:]) for z in (.05, 1.65)]; return m
# ---- music
def _fiddle(L, W, D):
    m = Mesh(); a = np.linspace(0, 2*PI, 61); o = lambda t: (L*.5*np.sin(t), W*.5*np.cos(t)*(.80+.20*np.cos(2*t+PI)-.06*np.sin(t))*(1-.16*np.exp(-((np.sin(t)-.12)/.16)**2)*1.6)); O = [o(t) for t in a]; k = [(x*s, y*s, z) for s, z in ((0, D*1.12), (.6, D*1.1), (1, D)) for x, y in O]; n = len(O)
    m.grid([k[i*n:(i+1)*n] for i in (2, 1, 0)], 'oak', closed=True); m.grid([[(x, y, 0) for x, y in O], [(x, y, D) for x, y in O]], 'mahogany', closed=True); m.grid([[(0, 0, 0) for _ in O], [(x, y, 0) for x, y in O]], 'mahogany', closed=True); rb(m, (L*.18, -W*.055, D*1.05), (L*1.12, W*.055, D*1.3), 'black', .003); m.tube([(L*1.12, 0, D*1.15), (L*1.24, 0, D*1.1), (L*1.28, 0, D*.9), (L*1.24, 0, D*.82)], W*.035, 'mahogany', 8); rb(m, (-L*.06, -W*.12, D*1.1), (-L*.05, W*.12, D*1.65), 'pine', .001); [m.tube([(-L*.36, y, D*1.25), (-L*.055, y*1.3, D*1.66), (L*1.10, y*.6, D*1.34)], .0008+W*.0012, 'steel', 4) for y in np.linspace(-W*.06, W*.06, 4)]; return m
def violin(): return _fiddle(.355, .205, .038)
def cello(): m = Mesh(); f = _fiddle(.75, .44, .12); m.add(f, roty(-PI/2+.18)@rotz(0), (-.02, 0, .52)); m.cyl((.06, 0, 0), (.0, 0, .18), .005, 'steel', 6); return m
# ---- galley
def pots(): m = Mesh(); [(m.lathe([(0, 0), (r, 0), (r, h), (r-.008, h), (r-.01, .01), (0, .01)], 'copper', (x, y, 0), 26), m.lathe([(r+.006, h), (r+.006, h+.012), (0, h+.03)], 'copper', (x, y, 0), 26), m.lathe([(0, h+.03), (.015, h+.045), (0, h+.06)], 'iron', (x, y, 0), 8), [m.tube([(x, y+s*r, h*.75), (x, y+s*(r+.045), h*.8), (x+.05, y+s*(r+.045), h*.8), (x+.06, y+s*r, h*.75)], .007, 'iron', 6) for s in (-1, 1)]) for x, y, r, h in ((0, -.28, .17, .30), (.02, .12, .13, .22), (-.02, .42, .10, .15))]; return m
def pan_rack(): m = Mesh(); m.tube([(.06, -.75, 0), (.06, .75, 0)], .013, 'steel', 8); [m.tube([(0, y, 0), (.06, y, 0)], .010, 'steel', 6) for y in (-.7, .7)]; [(m.add(M_(lambda b, r=r: (b.lathe([(0, 0), (r*.85, 0), (r, .06), (r-.006, .06), (r*.83, .006), (0, .006)], 'copper', n=24), b.tube([(r, 0, .05), (r+.22, 0, .075)], .008, 'iron', 6))), roty(PI/2), (.05, y, -.08-.22)), ) for y, r in zip((-.58, -.27, .02, .27, .52), (.14, .12, .11, .10, .09))]; return m
def ladles(): m = Mesh(); m.tube([(.04, -.4, 0), (.04, .4, 0)], .008, 'steel', 6); [(m.tube([(.045, y, .01), (.05, y, -.32)], .005, 'steel', 6), m.lathe([(0, -.37), (.035, -.36), (.045, -.32), (.042, -.32), (.03, -.355), (0, -.36)], 'steel', (.05, y, 0), 14)) for y in (-.3, -.1, .1, .3)]; return m
def block(): m = Mesh(); rb(m, (-.35, -.35, .45), (.35, .35, .82), 'pine', .02); legs(m, .66, .66, .46, .045, 'pine', .06, False); rb(m, (.02, -.2, .82), (.05, .04, .825), 'steel', .001); m.tube([(.035, .04, .83), (.035, .16, .83)], .012, 'mahogany', 8); return m
def urn(): m = Mesh(); m.lathe([(0, 0), (.16, 0), (.16, .03), (.08, .06), (.17, .16), (.19, .42), (.15, .52), (.06, .56), (.02, .60), (.03, .63), (0, .65)], 'copper', n=28); m.tube([(.18, 0, .16), (.25, 0, .16), (.25, 0, .11)], .012, 'brass', 8); [m.tube([(0, s*.18, .30), (0, s*.25, .34), (0, s*.25, .42), (0, s*.18, .44)], .010, 'brass', 8) for s in (-1, 1)]; return m
def carcass(): m = Mesh(); m.tube([(0, 0, 0), (.02, 0, -.10), (0, 0, -.16)], .008, 'steel', 6); a = np.linspace(0, 2*PI, 21); m.grid([[(r*1.0*np.cos(t)*(1+.15*np.cos(2*t)), r*.62*np.sin(t), z) for t in a] for r, z in ((.02, -1.35), (.09, -1.30), (.12, -1.15), (.21, -1.0), (.22, -.7), (.17, -.45), (.12, -.3), (.05, -.16), (.02, -.12))], 'meat', closed=True); m.grid([[(r*1.02*np.cos(t)*(1+.15*np.cos(2*t)), r*.65*np.sin(t), z) for t in a[6:15]] for r, z in ((.12, -1.15), (.21, -1.0), (.22, -.7), (.17, -.45), (.12, -.3))], 'linen'); return m
def scale(): m = Mesh(); rb(m, (-.12, -.22, 0), (.12, .22, .05), 'iron'); m.lathe([(.03, .05), (.015, .1), (.015, .34), (0, .38)], 'brass', n=12); m.tube([(0, -.2, .32), (0, 0, .35), (0, .2, .32)], .008, 'brass', 8); [(m.lathe([(0, .13), (.08, .135), (.11, .16), (.105, .16), (.078, .14), (0, .137)], 'brass', (0, s*.2, 0), 20), [m.tube([(0, s*.2, .32), (.1*np.cos(a), s*.2+.1*np.sin(a), .16)], .002, 'brass', 4) for a in (0, 2.1, 4.2)]) for s in (-1, 1)]; return m
def bread(): r = q_(6); return M_(lambda m: ([rb(m, (-.25, -.42, z), (.25, .42, z+.02), 'pine') for z in (.25, .65, 1.05, 1.45)], [m.tube([(x, y, 0), (x, y, 1.6)], .016, 'steel_white', 8) for x in (-.24, .24) for y in (-.41, .41)], [cushion(m, (x-.10, y-.055, z+.02), (x+.10, y+.055, z+.13), 'crust', n=8) for z in (.25, .65, 1.05, 1.45) for x in (-.12, .12) for y in np.arange(-.33, .36, .13) if r.random() < .8]))
# ---- crew, corridors, safety
def fire_buckets(): m = Mesh(); rb(m, (0, -.62, .06), (.03, .62, .12), 'pine'); [(m.lathe([(0, -.20), (.09, -.20), (.13, .04), (.136, .045), (.124, .04), (.085, -.18), (0, -.18)], 'enamel_red', (.17, y, 0), 18), m.tube([(.17, y+.13*np.cos(t), .04+.12*np.sin(t)) for t in np.linspace(0, PI, 9)], .005, 'iron', 5), m.tube([(.03, y, .15), (.17, y, .165), (.18, y, .19)], .008, 'iron', 6)) for y in (-.42, 0, .42)]; return m
def hose(): m = Mesh(); rb(m, (0, -.36, 0), (.20, .36, .80), 'mahogany'); m.quad((.202, -.30, .06), (.202, .30, .06), (.202, .30, .74), (.202, -.30, .74), 'glassy'); [m.tube([(.21, .06*0+r*np.cos(t), .38+r*np.sin(t)) for t in np.linspace(0, 2*PI, 33)], .014, 'canvas', 6, closed=True) for r in (.10, .135, .17, .205)]; m.tube([(.21, .20, .20), (.23, .24, .62)], [.022, .012], 'brass', 10); return m
def lifebuoy(): m = Mesh(); a = np.linspace(0, 2*PI, 49); m.grid([[(.05+.055*np.sin(u), (.30+.075*np.cos(u))*np.cos(t), (.30+.075*np.cos(u))*np.sin(t)) for t in a] for u in np.linspace(0, 2*PI, 17)], 'linen', closed=True); [m.tube([(.05+.058*np.sin(u), (.30+.078*np.cos(u))*np.cos(t0+d), (.30+.078*np.cos(u))*np.sin(t0+d)) for u in np.linspace(0, 2*PI, 14)], .014, 'blanket_red', 5, closed=True) for t0 in np.arange(4)*PI/2+PI/4 for d in (-.05, 0, .05)]; m.tube([(.05, .39*np.cos(t)*(1+.03*np.cos(4*t)), .39*np.sin(t)*(1+.03*np.cos(4*t))) for t in a], .008, 'rope', 6, closed=True); return m
def lantern(): m = Mesh(); m.lathe([(0, 0), (.08, 0), (.085, .04), (.05, .06)], 'brass', n=18); m.lathe([(.05, .06), (.07, .12), (.05, .20)], 'lamp_dim', n=16); m.lathe([(.055, .20), (.07, .22), (.03, .27), (0, .28)], 'brass', n=18); [m.tube([(.075*np.cos(a), .075*np.sin(a), .05), (.08*np.cos(a), .08*np.sin(a), .13), (.06*np.cos(a), .06*np.sin(a), .22)], .003, 'brass', 5) for a in np.arange(4)*PI/2]; m.tube([(0, .07*np.cos(t), .25+.12*np.sin(t)) for t in np.linspace(0, PI, 11)], .004, 'brass', 5); return m
def mess(): m = Mesh(); [(m.lathe([(0, .003), (.09, 0), (.115, .02), (.11, .02), (.085, .006), (0, .008)], 'steel_white', (x, y, 0), 20), m.lathe([(0, 0), (.036, 0), (.04, .085), (.037, .085), (.034, .006), (0, .006)], 'steel_white', (x-.04*np.sign(x), y+.16, 0), 14), m.box((x-.08, y-.15, 0), (x+.08, y-.142, .003), 'steel')) for x in (-.18, .18) for y in (-.55, 0, .55)]; m.lathe([(0, 0), (.10, 0), (.12, .10), (.115, .10), (.095, .01), (0, .01)], 'steel_white', (0, .28, 0), 20); return m
def laundry(): m = Mesh(); a = basket(); m.add(a, np.diag([1.5, 1.6, 1.8])); cushion(m, (-.26, -.24, .30), (.26, .24, .52), 'linen'); return m
def broom(): m = Mesh(); m.tube([(-.05, 0, .12), (-.28, 0, 1.45)], .013, 'pine', 8); rb(m, (-.09, -.16, .06), (-.01, .16, .11), 'pine'); [m.tube([(-.08+.02*i, y, .06), (-.09+.03*i, y*1.08, 0)], .006, 'rope', 4) for i in range(4) for y in np.linspace(-.15, .15, 14)]; return m
# ---- machinery spaces
def gauges(): m = Mesh(); rb(m, (0, -.7, 0), (.03, .7, .75), 'steel_grey', .008); D = [(-.45, .52, .13), (-.12, .54, .13), (.20, .54, .13), (.50, .54, .10), (-.42, .20, .10), (-.12, .20, .10), (.18, .20, .10), (.48, .22, .11)]; [m.add(M_(lambda b, r=r, k=k: (b.lathe([(r, 0), (r, .04), (r*.9, .05), (r*.88, .042)], 'brass', n=24), b.disc((0, 0, .04), r*.9, 'porcelain', 24), b.add(M_(lambda c: c.box((-.003, -.02, .041), (.003, r*.72, .043), 'black')), rotz(k*.7)), [b.add(M_(lambda c: c.box((-.002, r*.72, .041), (.002, r*.84, .0425), 'black')), rotz(j*.5+.6)) for j in range(11)])), rotx(0)@roty(PI/2), (.03, y, z)) for k, (y, z, r) in enumerate(D)]; [m.tube([(.02, y, z-r), (.02, y, -.1)], .008, 'copper', 6) for y, z, r in D]; return m
def valve(): m = Mesh(); m.lathe([(.16, 0), (.16, .03), (.06, .05), (.05, .75), (.09, .80), (.09, .86), (.02, .90), (.018, 1.02), (0, 1.02)], 'steel_grey', n=18); a = np.linspace(0, 2*PI, 33); m.tube([(.21*np.cos(t), .21*np.sin(t), 1.0) for t in a], .014, 'blanket_red', 8, closed=True); [m.tube([(0, 0, 1.0), (.21*np.cos(t), .21*np.sin(t), 1.0)], .009, 'blanket_red', 6) for t in np.arange(5)*2*PI/5]; return m
def workbench():
    m = Mesh(); rb(m, (-.38, -1.1, .80), (.38, 1.1, .87), 'pine'); [rb(m, (x-.04, y-.04, 0), (x+.04, y+.04, .80), 'pine') for x in (-.32, .32) for y in (-1.0, 1.0)]; rb(m, (-.34, -1.0, .22), (.34, 1.0, .25), 'pine'); rb(m, (.12, .55, .87), (.30, .75, .97), 'iron', .02); rb(m, (.30, .52, .93), (.35, .78, 1.03), 'iron', .01); rb(m, (.40, .52, .93), (.44, .78, 1.03), 'iron', .01); m.cyl((.26, .65, .93), (.56, .65, .93), .015, 'steel', 8); m.cyl((.54, .57, .93), (.54, .73, .93), .007, 'steel', 6)
    rb(m, (-.38, -1.1, .87), (-.35, 1.1, 1.55), 'pine'); r = q_(12)
    for i, y in enumerate(np.linspace(-.95, .95, 12)): h = r.uniform(.16, .34); m.tube([(-.335, y, 1.48), (-.335, y, 1.48-h)], .009, 'steel' if i % 3 else 'mahogany', 6); rb(m, (-.35, y-.03, 1.48-h-.05), (-.32, y+.03, 1.48-h), 'iron', .005)
    [rb(m, (x, y, .87), (x+.05, y+.22, .89), 'steel', .004) for x, y in ((0, -.7), (.1, -.3), (-.1, .1))]; return m
def fire_irons(): m = Mesh(); rb(m, (0, -.5, 1.2), (.10, .5, 1.25), 'iron'); [(m.tube([(.07, y, 2.2), (.12, y, .06)], .012, 'iron', 6), e) for y in np.linspace(-.42, .42, 6) for e in [rb(m, (.08, y-.07, 0), (.14, y+.07, .06), 'iron', .006)]]; return m
def oilcan(): m = Mesh(); m.lathe([(0, 0), (.06, 0), (.065, .02), (.05, .10), (.015, .13), (0, .13)], 'copper', n=16); m.tube([(0, 0, .12), (.05, 0, .20), (.17, 0, .25)], [.010, .006, .003], 'copper', 6); m.tube([(-.05, 0, .10), (-.10, 0, .09), (-.09, 0, .03), (-.06, 0, .02)], .005, 'copper', 6); return m
def condenser(): m = Mesh(); m.cyl((-2.4, 0, 1.75), (2.4, 0, 1.75), 1.35, 'steel_grey', 40); [m.lathe([(1.35, 0), (1.45, 0), (1.45, .06), (1.35, .06)], 'steel_grey', n=40) if 0 else m.cyl((x-.04, 0, 1.75), (x+.04, 0, 1.75), 1.45, 'steel_grey', 40) for x in (-2.4, -1.2, 0, 1.2, 2.4)]; [m.cyl((s*2.44, 1.38*np.cos(a), 1.75+1.38*np.sin(a)), (s*2.50, 1.38*np.cos(a), 1.75+1.38*np.sin(a)), .03, 'steel', 6) for s in (-1, 1) for a in np.arange(24)*PI/12]; [rb(m, (x-.2, -1.0, 0), (x+.2, 1.0, .75), 'steel_grey', .03) for x in (-1.6, 1.6)]; m.cyl((-.8, 0, 3.0), (-.8, 0, 4.2), .5, 'steel_white', 28); m.tube([(1.4, 0, 3.0), (1.4, 0, 3.5), (1.4, .8, 3.9), (1.4, 1.6, 3.9)], .22, 'steel_white', 18); return m
# ---- open decks
def rope_coil(): m = Mesh(); r = q_(3); [m.tube([((R_+.004*np.sin(5*t))*np.cos(t), (R_+.004*np.cos(4*t))*np.sin(t), .02+.036*k) for t in np.linspace(0, 2*PI, 33)], .019, 'rope', 7, closed=True) for k in range(5) for R_ in ((.30, .26, .22) if k < 4 else (.28, .24))]; m.tube([(.22, 0, .18), (.38, .10, .06), (.55, .06, .02), (.72, .16, .02)], .019, 'rope', 7); return m
def mushroom(): m = Mesh(); m.lathe([(.20, 0), (.20, .04), (.15, .05), (.15, .52)], 'paint_white', n=26); m.lathe([(0, .44), (.29, .44), (.31, .47), (.28, .56), (.15, .63), (0, .65)], 'paint_white', n=26); m.lathe([(0, .65), (.03, .66), (.02, .72), (0, .73)], 'brass', n=10); return m
def bell(): m = Mesh(); m.tube([(0, -.32, 0), (0, -.32, 1.25), (0, 0, 1.45), (0, .32, 1.25), (0, .32, 0)], .035, 'steel_white', 10); m.lathe([(.21, .72), (.20, .75), (.14, .86), (.115, 1.0), (.08, 1.09), (0, 1.11)], 'brass', n=28); m.lathe([(0, .74), (.16, .75), (.12, .9), (0, 1.0)], 'black', n=20); m.cyl((0, 0, 1.10), (0, 0, 1.40), .02, 'brass', 8); m.tube([(0, 0, .74), (0, 0, .5), (.02, 0, .42)], .009, 'rope', 6); return m
def fairlead(): m = Mesh(); rb(m, (-.16, -.6, 0), (.16, .6, .08), 'iron', .02); [m.lathe([(.12, .08), (.10, .12), (.10, .30), (.13, .34), (0, .36)], 'iron', (0, y, 0), 20) for y in (-.36, 0, .36)]; return m
def deck_lamp(): m = Mesh(); m.tube([(0, 0, 0), (.10, 0, .02), (.16, 0, -.03)], .012, 'brass', 8); m.lathe([(0, .0), (.10, -.01), (.12, -.05), (.10, -.05)], 'brass', (.16, 0, -.03), 18); m.lathe([(0, -.17), (.045, -.16), (.06, -.10), (.055, -.05)], 'lamp', (.16, 0, -.03), 14); return m
def quoits(): m = Mesh(); [m.tube([(.10*np.cos(t)+x, .10*np.sin(t)+y, .014+z) for t in np.linspace(0, 2*PI, 21)], .012, 'rope', 6, closed=True) for x, y, z in ((0, 0, 0), (.02, .01, .025), (-.03, .3, 0), (.35, .1, 0), (.5, -.25, 0))]; return m
def atlas(m, a, b, c, d, mat, u0, v0, u1, v1): m.quads([[a, b, c, d]], mat, U=[[(u1, v1), (u0, v1), (u0, v0), (u1, v0)]]); return m
def sign(i):                                                           # enamelled plate, text from the atlas in gen_tex.py (4 columns, 18 rows)
    m = Mesh(); rb(m, (0, -.25, 0), (.014, .25, .11), 'brass', .003); c, r = i % 4, i//4; return atlas(m, (.0145, -.243, .006), (.0145, .243, .006), (.0145, .243, .104), (.0145, -.243, .104), 'signs', (c+.01)/4, (r+.03)/18, (c+.99)/4, (r+.97)/18)
def picture(i, w, h, fr='gilt', t=.07):                                # framed picture: cell of the 4x4 atlas
    m = Mesh(); [rb(m, a, b, fr, .012) for a, b in (((-.01, -w/2, 0), (.035, w/2, t)), ((-.01, -w/2, h-t), (.035, w/2, h)), ((-.01, -w/2, 0), (.035, -w/2+t, h)), ((-.01, w/2-t, 0), (.035, w/2, h)))]; c, r = i % 4, i//4; k = t*.9
    return atlas(m, (.012, -w/2+k, k), (.012, w/2-k, k), (.012, w/2-k, h-k), (.012, -w/2+k, h-k), 'prints', (c+.004)/4, (r+.004)/4, (c+.996)/4, (r+.996)/4)
import signs as SG
def door_no(): m = Mesh(); m.lathe([(0, 0), (.03, 0), (.028, .004), (0, .005)], 'porcelain', n=16); o = Mesh(); o.add(m, roty(PI/2)); return o
# ---- machinery of the ship's ends, gymnasium, squash court
def slab(m, top, bot, mat):                                            # convex plate, faces turned outwards
    t, b = A(top, float), A(bot, float); c = (t.mean(0)+b.mean(0))/2; n = len(t)
    for q in [t, b]+[A([t[i], t[(i+1) % n], b[(i+1) % n], b[i]]) for i in range(n)]:
        if len(q) == 3: q = A([q[0], q[1], (q[1]+q[2])/2, q[2]])
        m.quad(*(q if np.dot(np.cross(q[2]-q[0], q[3]-q[1]), q.mean(0)-c) > 0 else q[::-1]), mat)
def gear(m, c, r, w, n, mat='steel', ax='z', a0=0, a1=2*PI, r0=None):   # toothed wheel or sector
    g = Mesh(); r0 = r-.09 if r0 is None else r0; full = a1-a0 > 6.2; A_ = np.linspace(a0, a1, 2*n+1); R = lambda i: r if i % 2 else r-.045
    for i in range(2*n):
        p = lambda a, q, z: (q*np.cos(a), q*np.sin(a), z); a, b = A_[i], A_[i+1]; q = R(i)
        g.quads([[p(a, r0, w), p(a, q, w), p(b, q, w), p(b, r0, w)], [p(a, r0, 0), p(b, r0, 0), p(b, q, 0), p(a, q, 0)], [p(a, q, 0), p(b, q, 0), p(b, q, w), p(a, q, w)], [p(b, r0, 0), p(a, r0, 0), p(a, r0, w), p(b, r0, w)]], mat)
        q2 = R(i+1); lo, hi = min(q, q2), max(q, q2); s = [p(b, lo, 0), p(b, hi, 0), p(b, hi, w), p(b, lo, w)]; g.quads([s if q > q2 else s[::-1]], mat)
    if full:
        for t in np.linspace(0, 2*PI, 6, endpoint=False): g.tube([(0, 0, w/2), (r0*np.cos(t), r0*np.sin(t), w/2)], w*.22, mat, 8)
        g.cyl((0, 0, -.03), (0, 0, w+.03), .12*min(1.5, r/.5), mat, 18)
    m.add(g, {'z': None, 'x': roty(PI/2), 'y': rotx(PI/2)}[ax], c)
def steam_engine(m, x0, y0, n=3, s=1.):                                # small vertical engine, crankshaft along x
    f = lambda x, y, z: (x0+x*s, y0+y*s, z*s); L_ = .62*n
    rb(m, f(-.1, -.5, 0), f(L_+.1, .5, .22), 'steel_grey', .03); m.cyl(f(-.35, 0, .5), f(L_+.35, 0, .5), .055*s, 'steel', 14)
    for i in range(n):
        x = .31+i*.62; [m.tube([f(x-.2, y, .2), f(x-.16, y*.55, 1.15)], .035*s, 'steel_grey', 8) for y in (-.42, .42)]; [m.tube([f(x+.2, y, .2), f(x+.16, y*.55, 1.15)], .035*s, 'steel_grey', 8) for y in (-.42, .42)]
        rb(m, f(x-.26, -.27, 1.13), f(x+.26, .27, 1.2), 'steel_grey', .01); m.lathe([(.2*s, 0), (.235*s, .03), (.235*s, .5*s), (.26*s, .52*s), (.26*s, .57*s), (.1*s, .62*s), (0, .62*s)], 'enamel_green', f(x, 0, 1.2), 24); a = i*2*PI/n; c = f(x, .13*np.cos(a), .5+.13*np.sin(a))
        m.cyl((c[0]-.06*s, c[1], c[2]), (c[0]+.06*s, c[1], c[2]), .09*s, 'steel', 14); m.tube([c, f(x, 0, 1.05)], .03*s, 'steel', 8); m.cyl(f(x, 0, 1.0), f(x, 0, 1.22), .028*s, 'steel', 8); [m.cyl(f(x+dx, 0, .5), f(x+dx+.05, 0, .5), .19*s, 'steel_grey', 20) for dx in (-.14, .09)]
    m.tube([f(-.15, .33, 1.55), f(L_/2, .36, 1.62), f(L_+.15, .33, 1.55)], .06*s, 'copper', 10); m.lathe([(0, 0), (.14*s, 0), (.02*s, .04*s)], 'brass', f(L_+.2, .33, 1.6), 12)
def steering_engine():                                                 # quadrant on the rudder stock, two engines, spring buffers
    m = Mesh(); m.cyl((0, 0, 0), (0, 0, 1.55), .34, 'steel', 28); m.lathe([(.36, 0), (.78, 0), (.78, .12), (.5, .2), (.46, .75), (.36, .8)], 'steel_grey', n=36); m.lathe([(.35, 0), (.55, 0), (.55, .38), (.35, .38)], 'steel_grey', (0, 0, .92), 32)
    gear(m, (0, 0, 1.0), 3.3, .2, 34, 'steel', 'z', -.86, .86, 3.02)
    for a in (-.84, -.42, 0, .42, .84): c, s = np.cos(a), np.sin(a); n = A([-s, c, 0]); d = A([c, s, 0]); P = [d*.5-n*.12, d*3.04-n*.08, d*3.04+n*.08, d*.5+n*.12]; slab(m, [(*p[:2], 1.17) for p in P], [(*p[:2], 1.03) for p in P], 'steel_grey')
    for y in (-1.45, 1.45): gear(m, (3.36*np.cos(np.arcsin(y/3.6))+.02, y*1.02, .98), .33, .26, 12); m.cyl((3.36*np.cos(np.arcsin(y/3.6))+.02, y*1.02, 0), (3.36*np.cos(np.arcsin(y/3.6))+.02, y*1.02, 1.5), .07, 'steel', 14); steam_engine(m, 3.9, y*1.35, 3, .92)
    for y in (-1, 1): m.tube([(.2, y*.62, 1.1), (1.1, y*2.4, 1.1)], .05, 'steel', 10); [m.lathe([(.08, 0), (.11, .02), (.11, .05), (.08, .07)], 'iron', (.55+i*.05, y*(1.32+i*.10), 1.03), 14) for i in range(6)]
    [m.cyl((3.9, y, 1.9), (6.4, y, 1.9), .05, 'copper', 10) for y in (-.35, .35)]; o = Mesh(); o.add(m, None, (-2.9, 0, 0)); return o
def capstan_gear(h=2.45):                                              # below the forecastle: engine, worm and spur wheels, shafts to the capstans and cable holders
    m = Mesh(); rb(m, (-1.5, -2.7, 0), (1.3, 2.7, .16), 'steel_grey', .03)
    for y in (-1.6, 1.6): m.cyl((-.3, y, .1), (-.3, y, h), .15, 'steel', 20); gear(m, (-.3, y, .62), 1.02, .24, 34, 'steel_grey'); m.lathe([(.16, 0), (.42, 0), (.36, .3), (.2, .42), (.16, .42)], 'steel_grey', (-.3, y, .16), 24); m.lathe([(.16, 0), (.4, .02), (.4, .14), (.16, .2)], 'steel_grey', (-.3, y, h-.24), 24); gear(m, (.86, y*.86, .60), .24, .28, 10); m.cyl((.86, y*.86, .16), (.86, y*.86, 1.1), .06, 'steel', 12)
    steam_engine(m, -.95, 0, 3, .8); return m
def chain_pipe(h=2.45):                                                # anchor cable from the deck down into the locker
    m = Mesh(); m.lathe([(.26, 0), (.36, 0), (.36, .1), (.29, .18), (.26, .18)], 'steel_grey', n=24); m.lathe([(.26, 0), (.32, .1), (.36, .2), (.26, .2)], 'steel_grey', (0, 0, h-.2), 24)
    for i, z in enumerate(np.arange(.02, h+.1, .27)):
        t = np.linspace(0, 2*PI, 21)[:-1]; e = [(.10*np.cos(a), 0, .19*np.sin(a)) for a in t]; m.tube([(x, 0, z+w) if i % 2 else (0, x, z+w) for x, _, w in e], .038, 'iron', 8, closed=True)
    return m
def camel():                                                           # electric camel of the gymnasium: saddle on a rocking pedestal
    m = Mesh(); rb(m, (-.62, -.36, 0), (.62, .36, .1), 'iron', .02); rb(m, (-.34, -.2, .1), (.34, .2, .52), 'mahogany', .03); m.lathe([(.12, 0), (.1, .05), (.08, .3), (.13, .4)], 'steel', (0, 0, .5), 18); cushion(m, (-.42, -.2, .88), (.42, .2, 1.12), 'leather_brown'); cushion(m, (-.5, -.17, 1.05), (-.3, .17, 1.42), 'leather_brown'); cushion(m, (.32, -.15, 1.05), (.5, .15, 1.34), 'leather_brown')
    m.tube([(.40, -.22, 1.36), (.44, 0, 1.40), (.40, .22, 1.36)], .018, 'brass', 8); [m.tube([(.05, s*.19, 1.0), (.10, s*.28, .7), (.10, s*.28, .5)], .012, 'leather_brown', 6) for s in (-1, 1)]; [m.tube([(.04, s*.28, .49), (.10, s*.33, .46), (.16, s*.28, .49)], .010, 'steel', 6) for s in (-1, 1)]; m.lathe([(0, 0), (.05, 0), (.05, .03), (0, .04)], 'brass', (.36, 0, .52), 12); return m
def punchball():
    m = Mesh(); m.lathe([(0, 0), (.30, 0), (.30, .05), (.1, .11), (.05, .2), (0, .2)], 'iron', n=28); z = np.linspace(.18, .55, 60); m.tube([(.045*np.cos(i*.9), .045*np.sin(i*.9), h) for i, h in enumerate(z)], .008, 'steel', 6); m.cyl((0, 0, .5), (0, 0, 1.35), .014, 'steel', 10); t = np.linspace(-PI/2, PI/2, 13); m.lathe([(.15*np.cos(a), .19*np.sin(a)) for a in t], 'hide_tan', (0, 0, 1.52), 24); m.lathe([(.152, 0), (.157, .01), (.152, .02)], 'leather_brown', (0, 0, 1.51), 24); return m
def wallbars(w=.95, h=2.15): m = Mesh(); [rb(m, (0, s*w/2-.03, 0), (.1, s*w/2+.03, h), 'oak', .006) for s in (-1, 1)]; [m.cyl((.07, -w/2, z), (.07, w/2, z), .018, 'oak', 10, caps=False) for z in np.arange(.15, h-.05, .16)]; return m
def pulleys():                                                         # weight and pulley machine against the wall
    m = Mesh(); rb(m, (0, -.36, .05), (.04, .36, 2.05), 'mahogany', .008)
    for y in (-.22, .22): m.cyl((.10, y, .12), (.10, y, 1.95), .010, 'steel', 8); [rb(m, (.05, y-.09, .22+i*.065), (.15, y+.09, .28+i*.065), 'iron', .006) for i in range(6)]; m.cyl((.10, y-.015, 1.86), (.10, y+.015, 1.86), .06, 'brass', 18); m.tube([(.16, y, 1.86), (.17, y, 1.3), (.19, y*.9, 1.02)], .006, 'rope', 6); m.cyl((.19, y*.9-.06, 1.0), (.19, y*.9+.06, 1.0), .014, 'oak', 10)
    return m
def racedial():                                                        # dial for the cycle race, red and blue hand
    m = Mesh(); g = Mesh(); g.lathe([(0, .02), (.46, .02), (.46, .05), (.5, .055), (.52, .03), (.52, 0)], 'mahogany', n=48); g.lathe([(0, .022), (.45, .022)], 'china', n=48); [g.box((.36*np.cos(a)-.008, .36*np.sin(a)-.008, .022), (.36*np.cos(a)+.008, .36*np.sin(a)+.008, .026), 'black') for a in np.linspace(0, 2*PI, 44, endpoint=False)]
    for a, c in ((.7, 'enamel_red'), (1.5, 'enamel_blue')): d = A([np.cos(a), np.sin(a), 0]); n = A([-d[1], d[0], 0]); slab(g, [d*.33+A([0, 0, .034]), -d*.06+n*.022+A([0, 0, .034]), -d*.06-n*.022+A([0, 0, .034])], [d*.33+A([0, 0, .029]), -d*.06+n*.022+A([0, 0, .029]), -d*.06-n*.022+A([0, 0, .029])], c)
    g.lathe([(0, .03), (.03, .03), (.02, .045), (0, .05)], 'brass', n=14); m.add(g, roty(PI/2)); return m
def whwin():                                                           # teak frame and pane in the wheelhouse front, origin at the sill, centre of the wall
    m = Mesh(); [rb(m, (-.07, y0, z0), (.07, y1, z1), 'teak', .008) for y0, y1, z0, z1 in ((-.46, -.38, -.04, 1.0), (.38, .46, -.04, 1.0), (-.46, .46, -.05, .03), (-.46, .46, .91, .99))]; rb(m, (-.02, -.38, .45), (.02, .38, .48), 'teak', .004); m.box((-.003, -.38, .03), (.003, .38, .91), 'crystal'); return m
def courtlines(w=5.9, h=3.4):                                          # squash: service line, tin and side lines on the front wall
    m = Mesh(); [m.box((0, a, z), (.006, b, z+t), c) for a, b, z, t, c in ((-w/2, w/2, .48, .05, 'enamel_red'), (-w/2, w/2, 1.80, .05, 'enamel_red'), (-w/2, w/2, h, .05, 'enamel_red'))]; m.box((0, -w/2, 0), (.012, w/2, .48), 'steel_grey'); return m
def courtfloor(l=9.4, w=5.6): m = Mesh(); m.box((-l*.1, -w/2, 0), (-l*.1+.05, w/2, .004), 'enamel_red'); m.box((-l/2, -.025, 0), (-l*.1, .025, .004), 'enamel_red'); [m.box((-l*.1-1.6, s*w/2-(1.6 if s > 0 else 0), 0), (-l*.1-1.55, s*w/2+(0 if s > 0 else 1.6), .004), 'enamel_red') for s in (-1, 1)]; [m.box((-l*.1-1.6, s*(w/2-1.6)-.025, 0), (-l*.1, s*(w/2-1.6)+.025, .004), 'enamel_red') for s in (-1, 1)]; return m
def pool_water(l=9.1, w=4.3): m = Mesh(); m.quad((-l/2, -w/2, .79), (l/2, -w/2, .79), (l/2, w/2, .79), (-l/2, w/2, .79), 'pool_water'); return m   # own piece: casts no shadow
def rackets():
    m = Mesh(); rb(m, (0, -.35, .0), (.03, .35, .08), 'oak', .006)
    for y in (-.2, 0, .2): t = np.linspace(0, 2*PI, 25)[:-1]; m.tube([(.045, y+.10*np.cos(a), -.05+.13*np.sin(a)) for a in t], .008, 'oak', 6, closed=True); [m.tube([(.045, y+u, -.05-.12*np.sqrt(max(0, 1-(u/.1)**2))), (.045, y+u, -.05+.12*np.sqrt(max(0, 1-(u/.1)**2)))], .0012, 'china', 4) for u in np.linspace(-.08, .08, 7)]; m.cyl((.045, y, -.18), (.045, y, -.55), .012, 'leather_brown', 8)
    return m
L = lambda f, *a, **k: (lambda: f(*a, **k))
# name: builder, mass kg (0 = fixed), volume m3, footprint (depth, width), collides
LIB = dict(jug=(jug, 2.6, .0035, (.38, .38), 1), carafe=(carafe, .9, .0009, (.16, .3), 1), carafe_s=(L(carafe, 0, True), .9, .0012, (.14, .14), 1), books=(books, 1.7, .0045, (.2, .24), 1), books2=(L(books, 2, 7), .8, .002, (.2, .24), 1), books3=(L(books, 3, 12), 1.3, .0035, (.2, .24), 1), books4=(L(books, 2, 21), .8, .002, (.2, .24), 1), bottle=(bottle, 1.2, .0011, (.08, .08), 1), bottle2=(L(bottle, 'champagne'), 1.2, .0011, (.08, .08), 1), bottle3=(L(bottle, 'whisky'), 1.2, .0011, (.08, .08), 1), bottle4=(L(bottle, 'port'), 1.2, .0011, (.08, .08), 1), bottle5=(L(bottle, 'hock'), 1.2, .0011, (.08, .08), 1), cooler=(cooler, 3.5, .003, (.22, .22), 1), glasses=(glasses, .4, .0002, (.2, .26), 1), ashtray=(ashtray, .5, .0002, (.14, .14), 1), cards=(cards, 0, 0, (.6, .6), 0), plates=(plates, 5, .0025, (.26, .26), 1), cups=(cups, 2, .0015, (.28, .38), 1),
    bowler=(bowler, .15, .003, (.36, .3), 1), teddy=(teddy, .3, .002, (.24, .26), 1), basket=(basket, 1.4, .018, (.55, .42), 1), basket_food=(L(basket, 'gold'), 5, .02, (.55, .42), 1), basket_veg=(L(basket, 'leaf'), 5, .02, (.55, .42), 1),
    rug=(rug, 0, 0, (2.0, 1.0), 0), rug_red=(L(rug, 2.6, 1.6, 'carpet_red'), 0, 0, (2.7, 1.6), 0), rug_green=(L(rug, 1.5, .8, 'carpet_green'), 0, 0, (1.6, .8), 0), coat_stand=(coat_stand, 9, .03, (.5, .5), 1), fern=(fern, 11, .03, (.7, .7), 1), kentia=(L(fern, .85, 1.55, 5, 'mahogany', True), 24, .05, (.9, .9), 1), kentia2=(L(fern, .75, 1.25, 9, 'copper', True), 20, .04, (.8, .8), 1), statue=(statue, 60, .05, (.42, .42), 1), wall_clock=(wall_clock, 0, 0, (.1, .45), 0), notice=(notice, 0, 0, (.05, .72), 0), spittoon=(spittoon, 1.8, .003, (.28, .28), 1), bar=(bar, 0, 0, (1.1, 2.35), 1), cot=(cot, 14, .08, (1.15, .68), 1), screen=(screen_, 9, .02, (.32, 1.56), 1),
    violin=(violin, .5, .002, (.5, .22), 1), cello=(cello, 3.2, .03, (.4, .46), 1), pots=(pots, 9, .02, (.36, 1.0), 1), pan_rack=(pan_rack, 0, 0, (.15, 1.55), 0), ladles=(ladles, 0, 0, (.1, .85), 0), block=(block, 0, 0, (.72, .72), 1), urn=(urn, 8, .02, (.45, .5), 1), scale=(scale, 5, .004, (.26, .62), 1), bread=(bread, 0, 0, (.52, .88), 1),
    fire_buckets=(fire_buckets, 0, 0, (.32, 1.3), 0), hose=(hose, 0, 0, (.24, .74), 0), lifebuoy=(lifebuoy, 2.5, .03, (.12, .8), 0), lantern=(lantern, 1.4, .003, (.18, .18), 1), mess=(mess, 0, 0, (.6, 1.5), 0), broom=(broom, 0, 0, (.4, .36), 0),
    gauges=(gauges, 0, 0, (.1, 1.4), 0), valve=(valve, 0, 0, (.44, .44), 1), workbench=(workbench, 0, 0, (.82, 2.25), 1), fire_irons=(fire_irons, 0, 0, (.18, 1.0), 0), oilcan=(oilcan, 1.1, .001, (.28, .14), 1), condenser=(condenser, 0, 0, (5.1, 2.95), 1), 
    rope_coil=(rope_coil, 24, .03, (.85, .7), 1), mushroom=(mushroom, 0, 0, (.62, .62), 1), bell=(bell, 0, 0, (.42, .72), 1), fairlead=(fairlead, 0, 0, (.34, 1.22), 1), deck_lamp=(deck_lamp, 0, 0, (.3, .25), 0), quoits=(quoits, 0, 0, (.8, .8), 0), panel_floor=(lambda: M_(lambda m: rb(m, (-3, -3, -.05), (3, 3, 0), 'oak')), 0, 0, (6, 6), 0), door_no=(door_no, 0, 0, (.02, .06), 0))
LIB.update(steering_engine=(steering_engine, 0, 0, (7.4, 5.0), 1), capstan_gear=(capstan_gear, 0, 0, (3.0, 5.5), 1), chain_pipe=(chain_pipe, 0, 0, (.75, .75), 1), camel=(camel, 0, 0, (1.3, .75), 1), punchball=(punchball, 0, 0, (.62, .62), 1), wallbars=(wallbars, 0, 0, (.12, 1.02), 1), pulleys=(pulleys, 0, 0, (.25, .74), 1),
    racedial=(racedial, 0, 0, (.08, 1.05), 0), whwin=(whwin, 0, 0, (.14, .92), 0), courtlines=(courtlines, 0, 0, (.03, 5.7), 0), courtfloor=(courtfloor, 0, 0, (9.4, 5.7), 0), rackets=(rackets, 0, 0, (.08, .72), 0), pool_water=(pool_water, 0, 0, (9.1, 4.3), 0))
LIB.update({'sg_'+k: (L(sign, i), 0, 0, (.03, .52), 0) for i, k in enumerate(SG.SIGNS)}); LIB.update({f'pic{i}': (L(picture, i, *((.62, .82) if i in SG.TALL else (1.5, .62, 'oak', .05) if i in SG.WIDE else (1.0, .76))), 0, 0, (.06, 1.52 if i in SG.WIDE else 1.02 if i not in SG.TALL else .64), 0) for i in range(16)})
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    import time; T0 = time.time(); tot = 0
    for n, (f, mass, vol, fp, col) in LIB.items():
        m = f(); P, N, U, M = m.arrays(); lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0); tot += len(P); ok = hi[0]-lo[0] <= fp[0]+.12 and hi[1]-lo[1] <= fp[1]+.12
        print(f"{n:16s} {len(P):6d} tris  size {np.round(hi-lo, 2)}  {'' if ok else 'FOOTPRINT '+str(fp)} {'NAN' if not np.isfinite(P).all() else ''}")
    print(len(LIB), tot, round(time.time()-T0, 1), 's')
