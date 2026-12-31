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
def plates(): return M_(lambda m: [m.lathe([(0, .004), (.07, .0), (.125, .016), (.125, .019), (.07, .006), (0, .008)], 'china', (0, 0, .0075*i), 24) for i in range(12)])
# ---- luggage and clothes
def coat(sd=1):                                                        # coat on a wall hook; origin at the hook
    m = Mesh(); mt = ('black', 'blanket', 'canvas', 'velvet_green')[sd % 4]; a = np.linspace(-PI/2, PI/2, 24); G = [[(.02+d*(.55+.45*np.cos(t))*(1+.10*np.sin(9*t+z*3)), w*np.sin(t), -z) for t in a] for z, w, d in ((-.02, .05, .05), (.0, .075, .06), (.03, .13, .07), (.06, .175, .08), (.10, .20, .095), (.18, .205, .11), (.30, .20, .12), (.45, .195, .122), (.65, .21, .13), (.85, .23, .14), (1.05, .25, .15))]
    m.grid(G, mt, flip=True); [m.tube([(.06, s*.14, -.05), (.07, s*.185, -.10), (.085, s*.215, -.20), (.10, s*.225, -.35), (.115, s*.215, -.50), (.125, s*.20, -.62)], [.035, .052, .054, .050, .046, .044], mt, 12) for s in (-1, 1)]; m.tube([(.0, 0, .03), (.05, 0, .02), (.06, 0, .06)], .006, 'brass', 6); return m
def bowler():                                                          # stiff felt, rolled brim, silk band
    m = Mesh(); a = np.linspace(0, 2*PI, 41); P = [(.150, .020), (.156, .024), (.160, .018), (.152, .010), (.130, .004), (.104, .003), (.100, .010)]+[(.100*np.cos(t)**.55, .030+.098*np.sin(t)**.9) for t in np.linspace(0, PI/2-.02, 13)]+[(.0, .128)]
    m.grid([[(r*1.12*np.cos(t), r*.92*np.sin(t), z+(.013*np.cos(2*t)*(r-.10)/.05 if r > .10 else 0)) for t in a] for r, z in P], 'felt', closed=True); m.grid([[(r*1.12*np.cos(t), r*.92*np.sin(t), z) for t in a] for r, z in ((.1016, .006), (.1022, .030), (.1006, .031))], 'black', closed=True); return m
def basket(fill=None):
    m = Mesh(); a = np.linspace(0, 2*PI, 33); m.grid([[(r*1.15*np.cos(t), r*.85*np.sin(t), z) for t in a] for r, z in ((0, .01), (.17, 0), (.23, .24), (.245, .25), (.22, .24), (.16, .02), (0, .02))], 'wicker', closed=True); m.tube([(0, .20*np.cos(t), .24+.22*np.sin(t)) for t in np.linspace(0, PI, 13)], .012, 'wicker', 8); r = q_(5)
    if fill: [m.lathe([(0, 0), (.028, .012), (.038, .04), (.028, .07), (0, .08)], fill, (r.uniform(-.16, .16), r.uniform(-.12, .12), .14+r.uniform(0, .06)), 10) for _ in range(22)]
    return m
# ---- cabin and saloon furniture
def rug(l=1.9, w=1.0, mat='carpet_blue'): m = Mesh(); rb(m, (-l/2, -w/2, .002), (l/2, w/2, .012), mat, .004); [rb(m, a, b, 'velvet_red', .002) for a, b in (((-l/2+.08, -w/2+.08, .010), (l/2-.08, -w/2+.13, .0135)), ((-l/2+.08, w/2-.13, .010), (l/2-.08, w/2-.08, .0135)), ((-l/2+.08, -w/2+.08, .010), (-l/2+.13, w/2-.08, .0135)), ((l/2-.13, -w/2+.08, .010), (l/2-.08, w/2-.08, .0135)))]; [m.tube([(s*l/2, y, .006), (s*(l/2+.05), y+.008, .004)], .004, 'linen', 4) for s in (-1, 1) for y in np.linspace(-w/2+.02, w/2-.02, 24)]; return m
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
# ---- crew, corridors, safety
def lifebuoy(): m = Mesh(); a = np.linspace(0, 2*PI, 49); m.grid([[(.05+.055*np.sin(u), (.30+.075*np.cos(u))*np.cos(t), (.30+.075*np.cos(u))*np.sin(t)) for t in a] for u in np.linspace(0, 2*PI, 17)], 'linen', closed=True); [m.tube([(.05+.058*np.sin(u), (.30+.078*np.cos(u))*np.cos(t0+d), (.30+.078*np.cos(u))*np.sin(t0+d)) for u in np.linspace(0, 2*PI, 14)], .014, 'blanket_red', 5, closed=True) for t0 in np.arange(4)*PI/2+PI/4 for d in (-.05, 0, .05)]; m.tube([(.05, .39*np.cos(t)*(1+.03*np.cos(4*t)), .39*np.sin(t)*(1+.03*np.cos(4*t))) for t in a], .008, 'rope', 6, closed=True); return m
# ---- machinery spaces
def gauges(): m = Mesh(); rb(m, (0, -.7, 0), (.03, .7, .75), 'steel_grey', .008); D = [(-.45, .52, .13), (-.12, .54, .13), (.20, .54, .13), (.50, .54, .10), (-.42, .20, .10), (-.12, .20, .10), (.18, .20, .10), (.48, .22, .11)]; [m.add(M_(lambda b, r=r, k=k: (b.lathe([(r, 0), (r, .04), (r*.9, .05), (r*.88, .042)], 'brass', n=24), b.disc((0, 0, .04), r*.9, 'porcelain', 24), b.add(M_(lambda c: c.box((-.003, -.02, .041), (.003, r*.72, .043), 'black')), rotz(k*.7)), [b.add(M_(lambda c: c.box((-.002, r*.72, .041), (.002, r*.84, .0425), 'black')), rotz(j*.5+.6)) for j in range(11)])), rotx(0)@roty(PI/2), (.03, y, z)) for k, (y, z, r) in enumerate(D)]; [m.tube([(.02, y, z-r), (.02, y, -.1)], .008, 'copper', 6) for y, z, r in D]; return m
def valve(): m = Mesh(); m.lathe([(.16, 0), (.16, .03), (.06, .05), (.05, .75), (.09, .80), (.09, .86), (.02, .90), (.018, 1.02), (0, 1.02)], 'steel_grey', n=18); a = np.linspace(0, 2*PI, 33); m.tube([(.21*np.cos(t), .21*np.sin(t), 1.0) for t in a], .014, 'blanket_red', 8, closed=True); [m.tube([(0, 0, 1.0), (.21*np.cos(t), .21*np.sin(t), 1.0)], .009, 'blanket_red', 6) for t in np.arange(5)*2*PI/5]; return m
def fire_irons(): m = Mesh(); rb(m, (0, -.5, 1.2), (.10, .5, 1.25), 'iron'); [(m.tube([(.07, y, 2.2), (.12, y, .06)], .012, 'iron', 6), e) for y in np.linspace(-.42, .42, 6) for e in [rb(m, (.08, y-.07, 0), (.14, y+.07, .06), 'iron', .006)]]; return m
def condenser(): m = Mesh(); m.cyl((-2.4, 0, 1.75), (2.4, 0, 1.75), 1.35, 'steel_grey', 40); [m.lathe([(1.35, 0), (1.45, 0), (1.45, .06), (1.35, .06)], 'steel_grey', n=40) if 0 else m.cyl((x-.04, 0, 1.75), (x+.04, 0, 1.75), 1.45, 'steel_grey', 40) for x in (-2.4, -1.2, 0, 1.2, 2.4)]; [m.cyl((s*2.44, 1.38*np.cos(a), 1.75+1.38*np.sin(a)), (s*2.50, 1.38*np.cos(a), 1.75+1.38*np.sin(a)), .03, 'steel', 6) for s in (-1, 1) for a in np.arange(24)*PI/12]; [rb(m, (x-.2, -1.0, 0), (x+.2, 1.0, .75), 'steel_grey', .03) for x in (-1.6, 1.6)]; m.cyl((-.8, 0, 3.0), (-.8, 0, 4.2), .5, 'steel_white', 28); m.tube([(1.4, 0, 3.0), (1.4, 0, 3.5), (1.4, .8, 3.9), (1.4, 1.6, 3.9)], .22, 'steel_white', 18); return m
# ---- open decks
def rope_coil(): m = Mesh(); r = q_(3); [m.tube([((R_+.004*np.sin(5*t))*np.cos(t), (R_+.004*np.cos(4*t))*np.sin(t), .02+.036*k) for t in np.linspace(0, 2*PI, 33)], .019, 'rope', 7, closed=True) for k in range(5) for R_ in ((.30, .26, .22) if k < 4 else (.28, .24))]; m.tube([(.22, 0, .18), (.38, .10, .06), (.55, .06, .02), (.72, .16, .02)], .019, 'rope', 7); return m
def mushroom(): m = Mesh(); m.lathe([(.20, 0), (.20, .04), (.15, .05), (.15, .52)], 'paint_white', n=26); m.lathe([(0, .44), (.29, .44), (.31, .47), (.28, .56), (.15, .63), (0, .65)], 'paint_white', n=26); m.lathe([(0, .65), (.03, .66), (.02, .72), (0, .73)], 'brass', n=10); return m
def bell(): m = Mesh(); m.tube([(0, -.32, 0), (0, -.32, 1.25), (0, 0, 1.45), (0, .32, 1.25), (0, .32, 0)], .035, 'steel_white', 10); m.lathe([(.21, .72), (.20, .75), (.14, .86), (.115, 1.0), (.08, 1.09), (0, 1.11)], 'brass', n=28); m.lathe([(0, .74), (.16, .75), (.12, .9), (0, 1.0)], 'black', n=20); m.cyl((0, 0, 1.10), (0, 0, 1.40), .02, 'brass', 8); m.tube([(0, 0, .74), (0, 0, .5), (.02, 0, .42)], .009, 'rope', 6); return m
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
def gear(m, c, r, w, n, mat='steel', ax='z', a0=0, a1=2*PI, r0=None):   # toothed wheel or sector about axis ax: cut teeth with sloping flanks, bevelled rim, ribbed arms, hub
    g = Mesh(); md = 2*r/n if a1-a0 > 6.2 else min(.09, 2*r*(a1-a0)/(2*PI*n)*2); h = min(2.1*md, .11*r+.012); rr = r-h; r0 = rr-max(.05*r, .018) if r0 is None else min(r0, rr-.01); full = a1-a0 > 6.2; f = ((0, rr), (.24, rr), (.37, r), (.63, r), (.76, rr)); da = (a1-a0)/n
    T = np.array([(a0+(i+u)*da, q) for i in range(n) for u, q in f]+[(a1, rr)]); a, q = T[:, 0], T[:, 1]; O = np.stack([q*np.cos(a), q*np.sin(a)], 1); I = np.stack([r0*np.cos(a), r0*np.sin(a)], 1); z3 = lambda P, z: np.concatenate([P, np.full((len(P), 1), z)], 1); b = min(.008, w*.08); Ob = O*(1-b/r)
    q4 = lambda A_, B_: np.stack([A_[:-1], A_[1:], B_[1:], B_[:-1]], 1); g.quads(q4(z3(O, b), z3(O, w-b)), mat); g.quads(q4(z3(O, w-b), z3(Ob, w)), mat); g.quads(q4(z3(Ob, 0), z3(O, b)), mat); g.quads(q4(z3(Ob, w), z3(I, w)), mat); g.quads(q4(z3(I, 0), z3(Ob, 0)), mat); g.quads(q4(z3(I, w), z3(I, 0)), mat)
    if full:
        rh = max(.14*r, .02) if r > .3 else .32*r; g.lathe([(rh*.55, -.06*w), (rh, -.06*w), (rh*1.02, 0), (rh*1.02, w), (rh, w*1.06), (rh*.55, w*1.06)], mat, n=28); k = 6 if r > .3 else 0
        for t in np.linspace(0, 2*PI, k, endpoint=False): c_, s_ = np.cos(t), np.sin(t); e = lambda u, v, z: (u*c_-v*s_, u*s_+v*c_, z); [g.quads([[e(rh*.9, -v0, w*z0), e(r0+.004, -v1, w*z0), e(r0+.004, -v1, w*z1), e(rh*.9, -v0, w*z1)], [e(rh*.9, v0, w*z1), e(r0+.004, v1, w*z1), e(r0+.004, v1, w*z0), e(rh*.9, v0, w*z0)], [e(rh*.9, -v0, w*z1), e(r0+.004, -v1, w*z1), e(r0+.004, v1, w*z1), e(rh*.9, v0, w*z1)], [e(rh*.9, v0, w*z0), e(r0+.004, v1, w*z0), e(r0+.004, -v1, w*z0), e(rh*.9, -v0, w*z0)]], mat) for v0, v1, z0, z1 in ((.060*r, .040*r, .40, .60), (.016*r, .013*r, .10, .90))]
        if not k: g.lathe([(rh, w*.35), (r0+.002, w*.35)][::-1], mat, n=28); g.lathe([(rh, w*.65), (r0+.002, w*.65)], mat, n=28)
    m.add(g, {'z': None, 'x': roty(PI/2), 'y': rotx(PI/2)}[ax], c)
def steam_engine(m, x0, y0, n=3, s=1.):                                # small vertical engine, crankshaft along x: cast columns, crossheads, eccentrics, lagged cylinders, steam chest and pipes
    f = lambda x, y, z: (x0+x*s, y0+y*s, z*s); L_ = .62*n; G = 'steel_grey'; S = 'steel'; K = 'enamel_green'; B = 'brass'; XT = roty(PI/2)
    rb(m, f(-.14, -.50, 0), f(L_+.14, .50, .10), G, .02*s); rb(m, f(-.10, -.44, .10), f(L_+.10, .44, .22), G, .015*s); [m.lathe([(.022*s, 0), (.022*s, .022*s), (0, .028*s)], 'iron', f(x, y, .10), 6) for x in np.linspace(-.08, L_+.08, 2*n+1) for y in (-.47, .47)]
    m.cyl(f(-.38, 0, .5), f(L_+.38, 0, .5), .050*s, S, 18); [m.add(M_(lambda g: g.lathe([(.05*s, 0), (.11*s, 0), (.115*s, .01*s), (.115*s, .04*s), (.11*s, .05*s), (.05*s, .05*s)], G, n=22)), XT, f(x, 0, .5)) for x in (-.36, L_+.30)]
    for i in range(n+1): x = i*.62; rb(m, f(x-.055, -.13, .20), f(x+.055, .13, .47), G, .012*s); rb(m, f(x-.050, -.10, .47), f(x+.050, .10, .585), G, .02*s); [m.lathe([(.016*s, 0), (.016*s, .02*s), (.009*s, .02*s), (.009*s, .04*s), (0, .042*s)], S, f(x, y, .585), 6) for y in (-.075, .075)]; m.lathe([(.018*s, 0), (.022*s, .02*s), (.018*s, .05*s), (0, .055*s)], B, f(x, 0, .585), 12)
    for i in range(n):
        x = .31+i*.62; a = i*2*PI/n+.6; cy, cz = .13*np.cos(a), .5+.13*np.sin(a)
        for e in (-1, 1):                                              # back and front columns: tapered plates with ribs
            for sx in (-1, 1): y0_, y1_ = e*.42, e*.20; X = x+sx*.20; P = [f(X-.030, y0_-e*.075, .22), f(X+.030, y0_-e*.075, .22), f(X+.030, y0_+e*.02, .22), f(X-.030, y0_+e*.02, .22)]; Q = [f(X-.026, y1_-e*.065, 1.12), f(X+.026, y1_-e*.065, 1.12), f(X+.026, y1_+e*.03, 1.12), f(X-.026, y1_+e*.03, 1.12)]; F_ = [[P[k], P[(k+1) % 4], Q[(k+1) % 4], Q[k]] for k in range(4)]; m.quads(F_ if e < 0 else [q[::-1] for q in F_], G)
            rb(m, f(x-.20, min(e*.33, e*.29), .62), f(x+.20, max(e*.33, e*.29), .69), G, .008*s)
        rb(m, f(x-.045, -.215, .70), f(x+.045, -.170, 1.12), S, .004*s); rb(m, f(x-.27, -.28, 1.12), f(x+.27, .28, 1.18), G, .012*s); zc = cz+np.sqrt(.52**2-cy**2)
        [m.add(M_(lambda g, dx=dx: g.lathe([(0, 0), (.17*s, 0), (.18*s, .008*s), (.18*s, .052*s), (.17*s, .06*s), (0, .06*s)], G, n=30)), XT, f(x+dx, .035*np.cos(a), .5+.035*np.sin(a))) for dx in (-.135, .075)]; m.cyl(f(x-.08, cy, cz), f(x+.08, cy, cz), .045*s, S, 16)
        rb(m, f(x-.050, cy-.075, cz-.070), f(x+.050, cy+.075, cz+.070), S, .02*s); m.tube([f(x, cy*.95, cz+.06), f(x, cy*.5, (cz+zc)/2), f(x, .0, zc)], [.034*s, .028*s, .030*s], S, 12); rb(m, f(x-.055, -.175, zc-.05), f(x+.055, .06, zc+.05), S, .012*s); m.cyl(f(x, 0, zc), f(x, 0, 1.20), .024*s, S, 14); m.lathe([(.024*s, 0), (.055*s, 0), (.055*s, .02*s), (.040*s, .025*s), (.040*s, .05*s), (0, .05*s)][:5][::-1], B, f(x, 0, 1.07), 16)
        m.lathe([(.215*s, 0), (.255*s, 0), (.255*s, .035*s), (.222*s, .040*s), (.222*s, .46*s), (.255*s, .465*s), (.255*s, .50*s), (.250*s, .505*s), (.10*s, .53*s), (.085*s, .55*s), (0, .555*s)], K, f(x, 0, 1.18), 36); [m.lathe([(.2235*s, -.010*s), (.2265*s, -.010*s), (.2265*s, .010*s), (.2235*s, .010*s)], B, f(x, 0, z), 36) for z in (1.30, 1.54)]; [m.lathe([(.013*s, 0), (.013*s, .014*s), (0, .018*s)], 'iron', f(x+.236*np.cos(b), .236*np.sin(b), 1.685), 6) for b in np.arange(10)*PI/5]
        m.tube([f(x+.17, .05, 1.69), f(x+.17, .05, 1.76)], .012*s, B, 8); m.lathe([(.020*s, 0), (.030*s, .015*s), (.030*s, .05*s), (.012*s, .065*s), (0, .066*s)], B, f(x+.17, .05, 1.755), 12); rb(m, f(x-.13, .215, 1.24), f(x+.13, .335, 1.62), K, .015*s); m.cyl(f(x, .275, .62), f(x, .275, 1.25), .014*s, S, 8); m.tube([f(x-.02, .05, .52), f(x-.01, .20, .57), f(x, .275, .66)], [.020*s, .016*s, .015*s], S, 8); m.add(M_(lambda g: g.lathe([(.05*s, 0), (.125*s, 0), (.13*s, .01*s), (.13*s, .03*s), (.125*s, .04*s), (.05*s, .04*s)], B, n=26)), XT, f(x-.20, .03, .5))
    m.tube([f(-.02, .345, 1.45), f(L_/2, .40, 1.50), f(L_+.02, .345, 1.45), f(L_+.22, .345, 1.45), f(L_+.30, .345, 1.52), f(L_+.30, .345, 2.45/s if s < 1 else 1.95)], .050*s, 'copper', 14); [m.lathe([(.05*s, -.012*s), (.085*s, -.012*s), (.085*s, .012*s), (.05*s, .012*s)], B, f(L_+.30, .345, z), 20) for z in (1.62, 1.80)]
    g = Mesh(); [g.cyl((0, 0, 0), (.11*s*np.cos(b), .11*s*np.sin(b), 0), .007*s, 'iron', 6) for b in np.arange(4)*PI/2]; t = np.linspace(0, 2*PI, 25); g.tube([(.11*s*np.cos(b), .11*s*np.sin(b), 0) for b in t[:-1]], .010*s, 'enamel_red', 8, closed=True); g.cyl((0, 0, -.12*s), (0, 0, .01*s), .012*s, B, 8); m.add(g, roty(PI/2), f(L_+.42, .345, 1.71)); m.tube([f(L_+.24, -.30, .10), f(L_+.24, -.30, .95)], .016*s, S, 9); m.lathe([(0, 0), (.026*s, .01*s), (.030*s, .035*s), (0, .06*s)], 'mahogany', f(L_+.24, -.30, .93), 12)
def steering_engine():                                                 # quadrant on the rudder stock behind its spring drums, pinions and the pair of engines
    m = Mesh(); G = 'steel_grey'; S = 'steel'; m.cyl((0, 0, 0), (0, 0, 1.62), .32, S, 40); m.lathe([(.33, 0), (.80, 0), (.80, .08), (.74, .12), (.56, .18), (.48, .30), (.46, .72), (.42, .80), (.33, .80)], G, n=48); [m.lathe([(.034, 0), (.034, .03), (0, .04)], 'iron', (.70*np.cos(b), .70*np.sin(b), .115), 6) for b in np.arange(12)*PI/6]; m.lathe([(.32, 0), (.56, 0), (.58, .02), (.58, .36), (.56, .38), (.32, .38)], G, (0, 0, .90), 44); m.lathe([(0, .02), (.20, .02), (.22, 0), (.24, 0), (.24, .05), (0, .07)], 'iron', (0, 0, 1.60), 6)
    gear(m, (0, 0, .99), 3.3, .22, 46, S, 'z', -.86, .86, 3.00)
    for a in (-.84, -.42, 0, .42, .84):
        c, s = np.cos(a), np.sin(a); n = A([-s, c, 0]); d = A([c, s, 0])
        for z0, z1, w0, w1 in ((1.07, 1.13, .16, .11), (1.00, 1.20, .030, .026)): B = [d*.5-n*w0, d*3.02-n*w1, d*3.02+n*w1, d*.5+n*w0]; slab(m, [(*p[:2], z1) for p in B], [(*p[:2], z0) for p in B], G)
    for y in (-1.45, 1.45):
        px, py = (3.3+.30)*np.cos(np.arcsin(y/3.6))+.0, y; gear(m, (px, py, .97), .335, .27, 14, S); m.cyl((px, py, 0), (px, py, 1.62), .075, S, 20); [m.lathe([(.075, 0), (.19, 0), (.19, .05), (.13, .10), (.12, .22), (.075, .22)], G, (px, py, z), 28) for z in (0, .70)]; [rb(m, (px-.10, py+q*.30-.05, 0), (px+.10, py+q*.30+.05, .78), G, .012) for q in (-1, 1)]; rb(m, (px-.13, py-.35, .74), (px+.13, py+.35, .82), G, .012); gear(m, (px, py, 1.40), .26, .10, 26, 'bronze')
        steam_engine(m, 3.95, y*1.35, 3, .92); w = y*1.35; m.cyl((px, py, 1.45), (px+.02, py, 1.62), .05, S, 12); rb(m, (px+.26, min(py, w)-.10, 0), (px+.46, max(py, w)+.10, .30), G, .015); m.cyl((px+.36, py-np.sign(y)*.1, .46), (px+.36, w, .46), .045, S, 14); [m.add(M_(lambda g: gear(g, (0, 0, 0), .16, .07, 16, S)), M_a, p_) for M_a, p_ in ((roty(PI/2), (px+.42, w, .46)), (rotx(PI/2), (px+.36, w-np.sign(y)*.02, .46)))]
    for y in (-1, 1):                                                  # buffer springs between tiller and quadrant
        a, b = A([.62, y*.62, 1.10]), A([1.55, y*1.98, 1.10]); d = norm(b-a); u = A([-d[1], d[0], 0]); m.tube([a, b], .035, S, 12); t = np.linspace(0, 1, 140); m.tube([a+d*(.25+1.05*k)+.095*(np.cos(18*PI*k)*u+np.sin(18*PI*k)*A([0, 0, 1.])) for k in t], .019, S, 7); [m.tube([a+d*q, a+d*(q+.05)], [.125, .125], G, 22) for q in (.18, 1.31)]
    [m.tube([(3.95, y, 1.86), (6.2, y, 1.86), (6.35, y, 1.92), (6.35, y, 2.30)], .045, 'copper', 14) for y in (-.35, .35)]; o = Mesh(); o.add(m, None, (-2.9, 0, 0)); return o
def capstan_gear(h=2.45):                                              # below the forecastle: engine, worm shaft and spur wheels turning the shafts of the capstans and cable holders above
    m = Mesh(); G = 'steel_grey'; S = 'steel'; rb(m, (-1.5, -3.25, 0), (1.12, 3.25, .09), G, .02); [rb(m, (-1.42, y-.05, .09), (1.04, y+.05, .16), G, .01) for y in (-3.12, -1.0, 1.0, 3.12)]; [m.lathe([(.028, 0), (.028, .024), (0, .032)], 'iron', (x, y, .09), 6) for x in (-1.44, -.6, .24, 1.06) for y in np.linspace(-3.18, 3.18, 9)]
    for y in (-2.2, 2.2):
        c = (-.3, y, 0); m.lathe([(.55, .09), (.55, .14), (.48, .17), (.34, .20), (.27, .30), (.27, .44), (.24, .47), (.15, .47)], G, c, 36); [m.lathe([(.024, 0), (.024, .02), (0, .026)], 'iron', (-.3+.51*np.cos(b), y+.51*np.sin(b), .14), 6) for b in np.arange(8)*PI/4]; m.cyl((-.3, y, .1), (-.3, y, h), .13, S, 28); gear(m, (-.3, y, .62), 1.02, .22, 56, G); [m.lathe([(.13, 0), (.20, 0), (.20, .07), (.13, .07)], S, (-.3, y, z), 28) for z in (.52, .88)]
        m.lathe([(.13, 0), (.24, 0), (.26, .02), (.26, .06), (.30, .12), (.44, .16), (.44, .22), (.13, .22)], G, (-.3, y, h-.22), 36); [m.lathe([(0, -.03), (.022, -.026), (.022, 0)], 'iron', (-.3+.38*np.cos(b), y+.38*np.sin(b), h-.065), 6) for b in np.arange(8)*PI/4+.2]
        py = y-np.sign(y)*.70; px = -.3+np.sqrt((1.02+.235-.03)**2-.49)-.02; gear(m, (px, py, .58), .235, .30, 13, S); m.cyl((px, py, .09), (px, py, 1.42), .055, S, 18); [(m.lathe([(.055, 0), (.13, 0), (.13, .05), (.10, .10), (.055, .10)], G, (px, py, z), 24)) for z in (.09, 1.02)]; gear(m, (px, py, 1.16), .30, .10, 30, 'bronze')
        [rb(m, (px-.16, py+q-.035, .09), (px+.16, py+q+.035, 1.02), G, .01) for q in (-.17, .17)]; rb(m, (px-.17, py-.21, .98), (px+.17, py+.21, 1.04), G, .01)
    wx = px-.30-.075; m.cyl((wx, -1.85, 1.21), (wx, 1.85, 1.21), .045, S, 18)
    for e in (-1, 1):                                                  # worms on the cross shaft, bearings, bevel drive from the engine
        t = np.linspace(-1, 1, 61); m.tube([(wx+.075*np.cos(9*PI*u), e*1.5+.17*u, 1.21+.075*np.sin(9*PI*u)) for u in t], .020, S, 6); m.cyl((wx, e*1.5-.19, 1.21), (wx, e*1.5+.19, 1.21), .066, S, 20); [rb(m, (wx-.06, e*y_-.05, .09), (wx+.06, e*y_+.05, 1.30), G, .012) for y_ in (.95, 1.80)]
    steam_engine(m, -1.05, 0, 2, .84); q = 'steel'; m.add(M_(lambda g: gear(g, (0, 0, 0), .24, .07, 24, q)), roty(PI/2), (wx-.33, 0, .42)); m.cyl((wx, 0, .45), (wx, 0, 1.21), .035, S, 14); m.add(M_(lambda g: gear(g, (0, 0, 0), .20, .07, 20, q)), None, (wx, 0, .62)); m.add(M_(lambda g: gear(g, (0, 0, 0), .20, .07, 20, q)), None, (wx, 0, .98)); m.add(M_(lambda g: gear(g, (0, 0, 0), .16, .07, 16, q)), rotx(PI/2), (wx, .10, 1.21)); rb(m, (wx-.13, -.13, .09), (wx+.13, .13, .45), G, .015)
    for y0, y1 in ((-3.18, -1.0), (1.0, 3.18)):                       # guard rails on the working side
        P = [(-1.45, y0, 1.0), (-1.45, y1, 1.0)]; m.tube(P, .017, S, 9); m.tube([(a, b, .55) for a, b, _ in P], .013, S, 8); [(m.cyl((-1.45, y, .09), (-1.45, y, 1.0), .017, S, 9), m.lathe([(0, -.03), (.03, 0), (0, .03)], S, (-1.45, y, 1.0), 12)) for y in np.linspace(y0, y1, 3)]
    m.col = [(-1.5, -3.25, 0, 1.12, 3.25, .09), (-1.0, -.45, .09, .3, .45, 1.55), (.3, -.30, .09, .95, .30, 1.3), *[(-1.32, y-1.02, .09, .72, y+1.02, .95) for y in (-2.2, 2.2)], *[(-.46, y-.16, .95, -.14, y+.16, h) for y in (-2.2, 2.2)]]; return m
def chain_pipe(h=2.45):                                                # anchor cable from the deck down into the locker
    m = Mesh(); m.lathe([(.26, 0), (.36, 0), (.36, .1), (.29, .18), (.26, .18)], 'steel_grey', n=24); m.lathe([(.26, 0), (.32, .1), (.36, .2), (.26, .2)], 'steel_grey', (0, 0, h-.2), 24)
    for i, z in enumerate(np.arange(.02, h+.1, .27)):
        t = np.linspace(0, 2*PI, 21)[:-1]; e = [(.10*np.cos(a), 0, .19*np.sin(a)) for a in t]; m.tube([(x, 0, z+w) if i % 2 else (0, x, z+w) for x, _, w in e], .038, 'iron', 8, closed=True)
    return m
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
LIB = dict(carafe=(carafe, .9, .0009, (.16, .3), 1), carafe_s=(L(carafe, 0, True), .9, .0012, (.14, .14), 1), books=(books, 1.7, .0045, (.2, .24), 1), books2=(L(books, 2, 7), .8, .002, (.2, .24), 1), books3=(L(books, 3, 12), 1.3, .0035, (.2, .24), 1), books4=(L(books, 2, 21), .8, .002, (.2, .24), 1), bottle=(bottle, 1.2, .0011, (.08, .08), 1), bottle2=(L(bottle, 'champagne'), 1.2, .0011, (.08, .08), 1), bottle3=(L(bottle, 'whisky'), 1.2, .0011, (.08, .08), 1), bottle4=(L(bottle, 'port'), 1.2, .0011, (.08, .08), 1), bottle5=(L(bottle, 'hock'), 1.2, .0011, (.08, .08), 1), cooler=(cooler, 3.5, .003, (.22, .22), 1), plates=(plates, 5, .0025, (.26, .26), 1), bowler=(bowler, .15, .003, (.36, .3), 1), rug=(rug, 0, 0, (2.0, 1.0), 0), rug_red=(L(rug, 2.6, 1.6, 'carpet_red'), 0, 0, (2.7, 1.6), 0), rug_green=(L(rug, 1.5, .8, 'carpet_green'), 0, 0, (1.6, .8), 0), coat_stand=(coat_stand, 9, .03, (.5, .5), 1), fern=(fern, 11, .03, (.7, .7), 1), kentia=(L(fern, .85, 1.55, 5, 'mahogany', True), 24, .05, (.9, .9), 1), kentia2=(L(fern, .75, 1.25, 9, 'copper', True), 20, .04, (.8, .8), 1), statue=(statue, 60, .05, (.42, .42), 1), bar=(bar, 0, 0, (1.1, 2.35), 1), cot=(cot, 14, .08, (1.15, .68), 1), screen=(screen_, 9, .02, (.32, 1.56), 1),
    violin=(violin, .5, .002, (.5, .22), 1), cello=(cello, 3.2, .03, (.4, .46), 1), lifebuoy=(lifebuoy, 2.5, .03, (.12, .8), 0), gauges=(gauges, 0, 0, (.1, 1.4), 0), valve=(valve, 0, 0, (.44, .44), 1), fire_irons=(fire_irons, 0, 0, (.18, 1.0), 0), condenser=(condenser, 0, 0, (5.1, 2.95), 1), 
    rope_coil=(rope_coil, 24, .03, (.85, .7), 1), mushroom=(mushroom, 0, 0, (.62, .62), 1), bell=(bell, 0, 0, (.42, .72), 1), deck_lamp=(deck_lamp, 0, 0, (.3, .25), 0), quoits=(quoits, 0, 0, (.8, .8), 0), panel_floor=(lambda: M_(lambda m: rb(m, (-3, -3, -.05), (3, 3, 0), 'oak')), 0, 0, (6, 6), 0), door_no=(door_no, 0, 0, (.02, .06), 0))
LIB.update(steering_engine=(steering_engine, 0, 0, (7.4, 5.0), 1), capstan_gear=(capstan_gear, 0, 0, (2.9, 6.6), 1), chain_pipe=(chain_pipe, 0, 0, (.75, .75), 1), wallbars=(wallbars, 0, 0, (.12, 1.02), 1), pulleys=(pulleys, 0, 0, (.25, .74), 1),
    racedial=(racedial, 0, 0, (.08, 1.05), 0), whwin=(whwin, 0, 0, (.14, .92), 0), courtlines=(courtlines, 0, 0, (.03, 5.7), 0), courtfloor=(courtfloor, 0, 0, (9.4, 5.7), 0), rackets=(rackets, 0, 0, (.08, .72), 0), pool_water=(pool_water, 0, 0, (9.1, 4.3), 0))
LIB.update({'sg_'+k: (L(sign, i), 0, 0, (.03, .52), 0) for i, k in enumerate(SG.SIGNS)}); LIB.update({f'pic{i}': (L(picture, i, *((.62, .82) if i in SG.TALL else (1.5, .62, 'oak', .05) if i in SG.WIDE else (1.0, .76))), 0, 0, (.06, 1.52 if i in SG.WIDE else 1.02 if i not in SG.TALL else .64), 0) for i in range(16)})
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    import time; T0 = time.time(); tot = 0
    for n, (f, mass, vol, fp, col) in LIB.items():
        m = f(); P, N, U, M = m.arrays(); lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0); tot += len(P); ok = hi[0]-lo[0] <= fp[0]+.12 and hi[1]-lo[1] <= fp[1]+.12
        print(f"{n:16s} {len(P):6d} tris  size {np.round(hi-lo, 2)}  {'' if ok else 'FOOTPRINT '+str(fp)} {'NAN' if not np.isfinite(P).all() else ''}")
    print(len(LIB), tot, round(time.time()-T0, 1), 's')
