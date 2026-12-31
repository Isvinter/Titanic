"""Small things seen from close by: picture frames, papers, lamps, table silver, curtains, linen, bundles, umbrellas, and the plain tables and counters of the working parts of the ship."""
import numpy as np
from meshlib import *
from props import rb
from papers import sheet, aspect
from cabinet import Joiner, slab_top, knob, bail, turned, grained
PI = np.pi; lin = np.linspace; r_ = np.random.default_rng; F = lambda f, *a, **k: (lambda: f(*a, **k)); UP = roty(PI/2)      # UP: a sheet standing upright, face to +x
def sl(m, prof, mat, c=(0, 0, 0), n=32, k=48, ribs=None):              # lathe through a smooth curve; ribs (count, depth) flutes it
    from scipy.interpolate import PchipInterpolator as pc
    P = A(prof, float); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); t = np.unique(np.concatenate([L, lin(0, L[-1], k)])); R, Z = pc(L, P[:, 0])(t), pc(L, P[:, 1])(t)
    if not ribs: return m.lathe(list(zip(np.maximum(R, 0), Z)), mat, c, n)
    a = lin(0, 2*PI, ribs[0]*6+1); return m.grid([[(c[0]+r*(1+ribs[1]*np.cos(ribs[0]*v))*np.cos(v), c[1]+r*(1+ribs[1]*np.cos(ribs[0]*v))*np.sin(v), c[2]+z) for v in a] for r, z in zip(R, Z)], mat, closed=True)
def border(m, w, h, prof, mat, M=None, t=(0, 0, 0)):                   # mitred moulding round an upright rectangle (y, z), profile [(inset, x)]
    g = Mesh(); P = [[(x, s*(w/2-i), h/2+u*(h/2-i)) for s, u in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for i, x in prof]
    for a, b in zip(P[:-1], P[1:]): g.quads([[a[k], a[(k+1) % 4], b[(k+1) % 4], b[k]] for k in range(4)], mat)
    return m.add(g, M, t)
def frame(pic='sil0', w=.115, mat='silver', bead=True):                # standing photograph frame with strut
    h = (w-.026)*aspect(pic)+.026; m = Mesh(); f = Mesh(); border(f, w, h, [(0, -.004), (0, .004), (.002, .007), (.005, .008), (.008, .0065), (.011, .0062), (.013, .003), (.014, .001)], mat); sheet(f, pic, w-.026, UP, (.0012, 0, h/2), back='kraft', n=3); f.box((-.0042, -w/2, 0), (-.0025, w/2, h), 'velvet_green')
    if bead: N = int(2*(w+h)/.0068); [f.lathe([(0, -.0022), (.0019, 0), (0, .0022)], mat, (.0072, y, z), 6) for y, z in ((s*(w/2-.0075), h*k/(N//4)) for s in (-1, 1) for k in range(1, N//4))]; [f.lathe([(0, -.0022), (.0019, 0), (0, .0022)], mat, (.0072, -w/2+w*k/(N//5), z), 6) for z in (.0075, h-.0075) for k in range(1, N//5)]
    m.add(f, roty(-.20)); m.quads([[(-.030, -.022, h*.66), (-.030, .022, h*.66), (-.075, .016, .001), (-.075, -.016, .001)][::e] for e in (1, -1)], 'velvet_green'); return m
def newspaper(half=False, sd=1):                                       # ship's daily, open or folded once
    m = Mesh(); q = r_(sd); w = .262; h = w*aspect('news')*(.5 if half else 1); n = 5 if half else 3
    for k in range(n): m.add(M1(lambda g: (g.quads([[(-h/2, -w/2, 0), (h/2, -w/2, 0), (h/2, w/2, 0), (-h/2, w/2, 0)]], 'paper'), g.quads([[(-h/2, -w/2, 0), (-h/2, w/2, 0), (h/2, w/2, 0), (h/2, -w/2, 0)]], 'paper'))), rotz(q.uniform(-.018, .018)), (q.uniform(-.003, .003), q.uniform(-.003, .003), .0006+.0011*k))
    sheet(m, 'news', w, rotz(q.uniform(-.01, .01)), (0, 0, .0012*n+.001), curl=.006, part=(0, .5) if half else (0, 1), n=17, z=lambda u, v: .0030*np.sin(PI*u)*np.sin(PI*v)+(0 if half else -.0024*np.exp(-((v-.5)/.03)**2))+.0012*np.sin(5*u+2*v)); half and m.tube([(-h/2, y, .0035) for y in lin(-w/2, w/2, 5)], .0032, 'paper', 8); return m
def M1(f): g = Mesh(); f(g); return g
def menu():                                                            # dinner card of the first class standing on the table
    m = Mesh(); w = .098; h = w*aspect('menu1'); a = .24
    for s in (1, -1): sheet(m, 'menu1' if s > 0 else 'postcard', w, (rotz(0) if s > 0 else rotz(PI))@roty(PI/2-a), (s*np.sin(a)*h/2, 0, np.cos(a)*h/2), bow=.002, n=5) if s > 0 else m.quads([[(0, -w/2, np.cos(a)*h), (0, w/2, np.cos(a)*h), (-np.sin(a)*h, w/2, 0), (-np.sin(a)*h, -w/2, 0)][::e] for e in (1, -1)], 'paper')
    return m
def card(name='menu3', w=.13): m = Mesh(); sheet(m, name, w, None, (0, 0, .0012), curl=.004, bow=.0015); return m
def letters(k=1):                                                      # blotter with leather corners, a letter begun, envelopes, ink and pen
    m = Mesh(); q = r_(k+4); rb(m, (-.17, -.24, 0), (.17, .24, .004), 'leather_green', .0015); m.box((-.155, -.225, .004), (.155, .225, .0052), 'blotting')
    for sx in (-1, 1):
        for sy in (-1, 1): P = [(sx*.171, sy*.241), (sx*.171, sy*.180), (sx*.110, sy*.241)]; T = [[(*p, .0068) for p in P]]; m.tris(T if sx*sy > 0 else [T[0][::-1]], 'hide_dark'); m.tube([(*P[1], .006), (*P[2], .006)], .0008, 'gilt', 5)
    sheet(m, f'letter{k}', .150, rotz(q.uniform(-.12, .12)), (.03, .02, .0064), curl=.005, bow=.002); [sheet(m, n, w, rotz(a), (x, y, z), curl=.003, bow=.001, n=5) for n, w, a, x, y, z in (('envelope', .135, .35, -.075, .150, .0066), ('postcard', .125, -.30, .085, -.155, .0066), ('envelope', .135, .12, -.095, .125, .0088))]
    c = (-.115, -.150, .0052); rb(m, (c[0]-.035, c[1]-.055, c[2]), (c[0]+.035, c[1]+.055, c[2]+.012), 'marble_dark', .004); [(sl(m, [(0, 0), (.019, 0), (.021, .004), (.021, .024), (.014, .032), (.012, .036)], 'bottle_clear', (c[0], c[1]+s*.028, c[2]+.012), 20, 16), sl(m, [(.013, .036), (.0145, .040), (.012, .046), (.003, .050), (0, .056)], 'brass', (c[0], c[1]+s*.028, c[2]+.012), 18, 14)) for s in (-1, 1)]
    p, e = A([.075, .055, .011]), A([-.035, .200, .017]); d = norm(e-p); m.tube([p, p+d*.012, p+d*.030, p+d*.075, e], [.0006, .0022, .0032, .0042, .0022], 'mahogany', 9); m.tube([p-d*.012, p+d*.004, p+d*.020], [.0002, .0016, .0030], 'steel', 8); return m
def msg_spike():                                                       # wireless forms on a spike
    m = Mesh(); m.lathe([(0, 0), (.040, 0), (.042, .004), (.040, .008), (.012, .016), (.005, .022), (0, .022)], 'brass', n=28); m.tube([(0, 0, .01), (0, 0, .140), (0, 0, .150)], [.0018, .0015, .0002], 'steel', 7); q = r_(8)
    for k in range(11): sheet(m, ('tele', 'telegram2')[k % 2], .150, rotz(q.uniform(-.6, .6)), (q.uniform(-.012, .012), q.uniform(-.012, .012), .026+.0062*k), curl=.012, bow=-.004, n=7)
    return m
def music_stand():                                                     # brass tripod with a carved desk and open music
    m = Mesh(); sl(m, [(.012, .10), (.020, .16), (.012, .22), (.009, .30), (.009, .62), (.016, .65), (.016, .68), (.007, .70), (.007, 1.04)], 'brass', n=16)
    for a in np.arange(3)*2*PI/3: c, s = np.cos(a), np.sin(a); t = lin(0, 1, 13); m.tube([((.02+.23*u)*c, (.02+.23*u)*s, .20*(1-u)**1.7+.010+.018*np.sin(PI*u)) for u in t], [.0085-.002*u for u in t], 'brass', 9); m.lathe([(0, 0), (.013, .003), (.013, .010), (0, .015)], 'brass', (.25*c, .25*s, 0), 10)
    b = Mesh(); border(b, .50, .32, [(0, -.006), (0, .006), (.004, .009), (.012, .009), (.018, .004), (.022, 0)], 'mahogany'); b.box((-.006, -.24, .01), (0, .24, .31), 'mahogany'); rb(b, (0, -.24, -.012), (.045, .24, .0), 'mahogany', .004); m0 = lambda y, a, z: sheet(b, 'music', .205, rotz(a)@UP, (.010+z, y, .130), bow=.006, n=9); m0(-.107, .06, 0); m0(.107, -.06, 0); m.add(b, roty(-.35), (0, 0, 1.03)); return m
def curtains(w=.95, h=1.0, mat='curtain_red'):                         # pair on a brass pole with rings, gathered and tied back; wall at x = 0, hanging from z = 0 down
    from scipy.interpolate import PchipInterpolator as pc
    m = Mesh(); m.cyl((.070, -w/2-.07, .035), (.070, w/2+.07, .035), .010, 'brass', 14); [m.add(M1(lambda g: sl(g, [(.010, 0), (.013, .004), (.010, .008), (.019, .020), (.015, .034), (0, .042)], 'brass', n=18, k=20)), rotx(-s*PI/2), (.070, s*(w/2+.068), .035)) for s in (-1, 1)]
    for s in (-1, 1): m.tube([(0, s*(w/2+.035), .035), (.045, s*(w/2+.035), .035), (.070, s*(w/2+.035), .024)], .006, 'brass', 9); m.add(M1(lambda g: g.lathe([(.020, 0), (.020, .003), (.008, .008)], 'brass', n=16)), UP, (0, s*(w/2+.035), .035))
    q = r_(int(w*100)); zt = -.60*h; Z = [.018, -.02, -.25*h, -.46*h, zt, -.68*h, -.82*h, -h]
    for s in (-1, 1):
        wd = pc(-A(Z), [.44, .44, .42, .30, .185, .24, .30, .32]); am = pc(-A(Z), [.012, .017, .021, .019, .011, .018, .024, .027]); xo = pc(-A(Z), [0, 0, 0, -.004, -.014, -.006, 0, 0]); u = lin(0, 1, 141); v = lin(.018, -h, 61); ph = q.uniform(0, 6, 3); G = []
        for z in v: k = -z/h; f = np.sin(2*PI*(6*u+.10*np.sin(3*u+ph[0]))+.5*np.sin(2.2*k+ph[1])); f = np.sign(f)*abs(f)**.75; G.append(np.stack([.070+xo(-z)+am(-z)*(f+.25*np.sin(2*PI*13*u+ph[2])*min(1, k*2)), s*(w/2+.015-u*wd(-z)*w+.006*np.sin(2*PI*6*u+1.4)*k), z+.004*f*(k > .97)], -1))
        G = A(G); m.grid(G, mat, flip=s > 0); m.grid(G-[.0025, 0, 0], mat, flip=s < 0); [m.tube(G[i, ::2], .0028, mat, 5) for i in (-1,)]; [m.tube([(.070+.017*np.cos(a), s*(w/2+.015-.44*w*k), .030+.017*np.sin(a)) for a in lin(0, 2*PI, 15)[:-1]], .0022, 'brass', 6, closed=True) for k in lin(.02, .98, 7)]
        yo, yi = s*(w/2+.022), s*(w/2+.005-.185*w); P = [(.006, yo, zt+.045), (.055, yo, zt+.022), (.092, (yo+yi)/2, zt-.004), (.072, yi, zt+.006), (.040, yi+s*.012, zt+.014)]; m.tube(P, .0065, 'gilt', 8); m.lathe([(0, .004), (.010, 0), (.007, -.010), (.013, -.022), (.012, -.030), (.015, -.075), (0, -.077)], 'gilt', (.095, (yo+yi)/2, zt-.006), 14); m.lathe([(0, 0), (.014, .002), (.010, .010), (0, .014)], 'brass', (.004, yo, zt+.045), 10)
    return m
def table_lamp():                                                      # turned brass column, pleated silk shade with bead fringe
    m = Mesh(); sl(m, [(0, 0), (.082, 0), (.085, .006), (.078, .013), (.040, .022), (.022, .036), (.016, .052), (.026, .085), (.031, .115), (.022, .145), (.012, .160), (.017, .170), (.012, .180), (.009, .215), (.013, .225), (.010, .30)], 'brass', n=36, k=70); sl(m, [(.150, .238), (.138, .275), (.112, .330), (.080, .378), (.058, .405)], 'lamp_dim', k=16, ribs=(40, .014)); [m.tube([(r*np.cos(a), r*np.sin(a), z) for a in lin(0, 2*PI, 61)[:-1]], .0034, 'gilt', 7, closed=True) for r, z in ((.151, .237), (.058, .406))]
    [m.lathe([(0, -.018), (.0028, -.013), (0, -.008)], 'glassy', (.151*np.cos(a), .151*np.sin(a), .236), 5) for a in lin(0, 2*PI, 72, endpoint=False)]; [m.tube([(.058*np.cos(a), .058*np.sin(a), .405), (0, 0, .398)], .0018, 'brass', 5) for a in (0, 2.09, 4.19)]; sl(m, [(.006, .396), (.009, .408), (.005, .418), (.008, .426), (0, .434)], 'brass', n=14, k=14); return m
def spout(m, P, R, mat): from scipy.interpolate import CubicSpline as CS; t = lin(0, len(P)-1, 26); R = [R]*len(P) if np.isscalar(R) else R; m.tube(CS(range(len(P)), A(P))(t), np.interp(t, range(len(P)), R), mat, 14)
def coffee_pot(mat='silver'):
    m = Mesh(); sl(m, [(0, 0), (.046, 0), (.050, .005), (.042, .014), (.046, .026), (.064, .060), (.062, .105), (.046, .150), (.035, .180), (.038, .192), (.041, .195)], mat, n=40, k=56); sl(m, [(.041, .195), (.036, .204), (.022, .214), (.008, .220), (.006, .226), (.011, .234), (.006, .243), (0, .245)], mat, n=32, k=26); [m.tube([(r*np.cos(a), r*np.sin(a), z) for a in lin(0, 2*PI, 41)[:-1]], .0018, mat, 6, closed=True) for r, z in ((.0645, .066), (.0385, .176))]
    spout(m, [(.052, 0, .055), (.082, 0, .070), (.094, 0, .110), (.104, 0, .155), (.128, 0, .186)], [.018, .014, .0105, .0085, .0062], mat); spout(m, [(-.036, 0, .172), (-.066, 0, .186), (-.096, 0, .170), (-.104, 0, .128), (-.084, 0, .086), (-.056, 0, .072)], [.0045, .006, .0068, .0068, .006, .0045], 'black'); return m
def tea_tray():
    m = Mesh(); g = Joiner('silver'); x, y = .185, .265; m.quads([[(-x, -y, .003), (x, -y, .003), (x, y, .003), (-x, y, .003)], [(-x, y, 0), (x, y, 0), (x, -y, 0), (-x, -y, 0)]], 'silver'); g.mould([(0, 0), (.004, .004), (.008, .015), (.011, .017), (.008, .018), (.002, .008), (-.004, .003)], -x, x, -y, y, back=True); m.add(g.m)
    for s in (-1, 1): spout(m, [(-.055, s*(y+.006), .016), (-.040, s*(y+.030), .022), (0, s*(y+.036), .024), (.040, s*(y+.030), .022), (.055, s*(y+.006), .016)], [.004, .005, .0055, .005, .004], 'silver')
    c = (-.05, .115, .003); C = 'china'; sl(m, [(0, 0), (.036, 0), (.038, .005), (.050, .016), (.072, .048), (.070, .078), (.046, .104), (.036, .108)], C, c, 36, 40); sl(m, [(.037, .108), (.030, .116), (.012, .123), (.006, .128), (.011, .137), (.005, .146), (0, .147)], C, c, 28, 24); O = lambda P: [A(c)+p for p in P]; spout(m, O([(0, .058, .042), (0, .092, .052), (0, .106, .082), (0, .134, .110)]), [.018, .0135, .0095, .0070], C); spout(m, O([(0, -.044, .096), (0, -.080, .104), (0, -.102, .078), (0, -.090, .044), (0, -.064, .036)]), [.0045, .0055, .006, .0055, .0045], C); m.tube([(c[0]+.0385*np.cos(a), c[1]+.0385*np.sin(a), c[2]+.107) for a in lin(0, 2*PI, 41)[:-1]], .0016, 'gilt', 6, closed=True)
    for x, y, a in ((.095, .150, .4), (.100, -.030, 2.), (-.030, -.090, 3.6)): cup(m, (x, y, .003), a)
    sl(m, [(0, 0), (.026, 0), (.030, .006), (.036, .030), (.031, .048), (.036, .056), (.034, .056), (.028, .046), (.032, .028), (0, .010)], C, (-.105, -.185, .003), 26, 30); sl(m, [(0, 0), (.030, 0), (.042, .020), (.046, .042), (.044, .042), (.036, .018), (0, .012)], C, (.02, -.190, .003), 26, 24); q = r_(2); [m.add(M1(lambda g: rb(g, (-.006, -.006, -.006), (.006, .006, .006), 'petal_white', .001)), rotz(q.uniform(0, 3))@rotx(q.uniform(0, 1)), (.02+q.uniform(-.018, .018), -.19+q.uniform(-.018, .018), .036+.004*k)) for k in range(9)]; return m
def cup(m, c, a=0., tea=True, mat='china'):                            # cup with handle and spoon on its saucer
    x, y, z = c; sl(m, [(0, .001), (.032, 0), (.034, .003), (.060, .012), (.070, .018), (.069, .0195), (.055, .014), (.030, .006), (0, .006)], mat, c, 36, 24); sl(m, [(0, .006), (.022, .006), (.023, .011), (.034, .026), (.041, .050), (.0425, .060), (.041, .060), (.039, .050), (.031, .026), (0, .016)], mat, c, 32, 30); d = A([np.cos(a), np.sin(a), 0]); o = A(c); spout(m, [o+d*.040+[0, 0, .052], o+d*.056+[0, 0, .055], o+d*.064+[0, 0, .042], o+d*.052+[0, 0, .028], o+d*.034+[0, 0, .024]], [.0022, .0026, .0028, .0026, .002], mat); tea and m.disc((x, y, z+.046), .0372, 'hide_dark', 28)
    e = A([-d[1], d[0], 0]); p = o+e*.054+d*(-.045)+[0, 0, .0165]; m.tube([p, p+d*.05, p+d*.082], [.0014, .0010, .0016], 'silver', 6); G = [[p+d*(.092+.013*np.cos(t)*k)+e*.0085*np.sin(t)*k+[0, 0, -.003*(1-k*k)] for t in lin(0, 2*PI, 17)] for k in (0, .5, 1)]; m.grid(G, 'silver', closed=True); m.grid(G, 'silver', closed=True, flip=True)
def opera_glasses():
    m = Mesh()
    for s in (-1, 1): c = (0, s*.027, 0); sl(m, [(.0205, 0), (.0225, .002), (.0225, .006), (.0205, .008), (.0165, .034), (.0145, .036), (.0125, .040), (.0125, .050), (.0150, .056), (.0170, .060), (.0165, .064), (.0110, .065)], 'gold', c, 32, 40); sl(m, [(.0210, .0095), (.0214, .011), (.0178, .031), (.0170, .0325)], 'porcelain', c, 32, 10); m.disc((0, s*.027, .0015), .0205, 'glassy', 24, -1); m.disc((0, s*.027, .063), .0112, 'glassy', 20)
    for z in (.008, .040): rb(m, (-.0035, -.018, z), (.0035, .018, z+.004), 'gold', .001)
    m.cyl((0, 0, .006), (0, 0, .054), .0032, 'gold', 12); m.lathe([(.0032, .022), (.0075, .023), (.0075, .031), (.0032, .032)], 'gold', n=24); return m
def brush_set():                                                       # silver-backed brush, comb, hand glass and scent on a tray
    m = Mesh(); t = lin(0, 2*PI, 49); T = lambda k, z: [(.108*k*np.sign(np.cos(a))*abs(np.cos(a))**.7, .168*k*np.sign(np.sin(a))*abs(np.sin(a))**.7, z) for a in t]; m.grid([T(0, 0), T(.94, 0), T(.98, .004), T(1, .010), T(1.012, .011), T(.985, .006), T(.93, .003), T(0, .003)][::-1], 'silver', closed=True, flip=True)
    def oval(c, a, b, prof, mat): m.grid([[(c[0]+a*k*np.cos(v), c[1]+b*k*np.sin(v), c[2]+z) for v in t] for k, z in prof], mat, closed=True)
    c = (-.035, -.075, .004); oval(c, .046, .058, [(0, .0), (.9, .0), (1, .004), (1, .008), (.94, .011), (.86, .010)], 'silver'); oval(c, .046, .058, [(.86, .010), (0, .0105)], 'mirror'); spout(m, [(-.035, -.018, .010), (-.035, .010, .010), (-.034, .045, .011), (-.033, .078, .010)], [.006, .0045, .0075, .0050], 'silver')
    c = (.052, -.070, .022); oval(c, .029, .055, [(0, -.004), (.9, -.004), (1, .0), (.97, .004), (.7, .009), (0, .012)], 'silver'); q = r_(3); [m.tube([(x, y, .019), (x+q.uniform(-.001, .001), y, .005)], .0007, 'petal_white', 4) for x in lin(.032, .072, 8) for y in lin(-.112, -.028, 15) if ((x-.052)/.027)**2+((y+.070)/.052)**2 < 1]; spout(m, [(.052, -.018, .022), (.052, .010, .022), (.052, .045, .024), (.051, .078, .020)], [.007, .005, .008, .005], 'silver')
    rb(m, (-.004, -.015, .004), (.006, .110, .007), 'hide_dark', .001); [m.box((-.026, y, .0045), (-.003, y+.0016, .0062), 'hide_dark') for y in np.arange(-.013, .108, .0032)]
    for x, y in ((-.070, .098), (-.038, .132)): sl(m, [(0, 0), (.018, 0), (.021, .008), (.021, .024), (.010, .036), (.007, .044), (.010, .047)], 'crystal', (x, y, .004), 8, 16); sl(m, [(.006, .047), (.012, .056), (.009, .068), (0, .073)], 'crystal', (x, y, .004), 6, 10)
    return m
def folded(m, x0, x1, y0, y1, z, t, mat, q, layers=4):                 # folded cloth: fold towards +x, edges behind
    d = t/layers; e = q.uniform(-.004, .004, 2)
    for k in range(0, layers, 2):
        a = lin(-PI/2, PI/2, 9); P = [(x0, z+d*k+.0006)]+[(x1-d+d*np.cos(v)*.98, z+d*(k+1)+d*.94*np.sin(v)) for v in a]+[(x0, z+d*(k+2)-.0006)]; y = lin(y0+e[0], y1+e[1], 15); w = lambda i, v: .0012*np.sin(23*v+k+z*90)*(0 < i < 10); m.grid([[(p[0], v, p[1]+w(i, v)) for v in y] for i, p in enumerate(P)], mat); m.grid([[(p[0]-(d*.7 if 0 < i < 10 else 0), v, p[1]) for v in y] for i, p in enumerate(P)], mat, flip=True)
        for s, v in ((1, y1+e[1]), (-1, y0+e[0])): c = [(p[0], v, p[1]) for p in P]; m.tris([[c[0], c[i], c[i+1]][::s] for i in range(1, len(c)-1)], mat)
def linen_stack(sd=9):
    m = Mesh(); q = r_(sd); z = 0
    for i in range(8): t = q.uniform(.030, .040); folded(m, -.17+q.uniform(0, .01), .165+q.uniform(-.008, .008), -.235, .235, z, t, ('linen', 'linen', 'petal_white', 'blanket')[int(q.integers(4))] if i < 7 else 'linen', q); z += t+.001
    return m
def bundle(sd=0):                                                      # all someone owns, knotted in a blanket
    from sculpt import net, ell, cap, melt, folds, chain
    m = Mesh(); q = r_(sd+3); mt = ('blanket', 'wool_brown', 'blanket_red')[sd % 3]; b = melt(.05, ell((0, 0, .145), (.200, .270, .150)), ell((.03, .10, .12), (.16, .16, .13)), ell((-.03, -.11, .13), (.16, .16, .14))); k = ell((0, 0, .305), (.042, .052, .034)); E = []
    for a in (.5, 2.4, 3.7, 5.5): d = A([np.cos(a), np.sin(a), 0]); E.append(chain([(0, 0, .305), tuple(d*.055+[0, 0, .335]), tuple(d*.115+[0, 0, .318]), tuple(d*.150+[0, 0, .285])], [.022, .026, .030, .008]))
    f = melt(.022, b, k, *E); ph = q.uniform(0, 6, 3)
    f = folds(f, .011, lambda p: (np.sin(9*np.arctan2(p[:, 1], p[:, 0])+4*np.sin(6*p[:, 2]+ph[0])+ph[1])*.8+.5*np.sin(17*np.arctan2(p[:, 1], p[:, 0])+ph[2]))*np.clip((p[:, 2]-.05)/.16, 0, 1)*np.clip(np.hypot(p[:, 0], p[:, 1])/.06, 0, 1)); from sculpt import plane, cut; f = cut(f, plane((0, 0, 1), .002), .006); net(m, f, (-.24, -.31, -.01), (.24, .31, .39), .0095, mt); return m
def counter(w=2.0, wood='panel_white', top='steel', d0=-.35, d1=.30):  # working bench: panelled doors and drawers under a top with raised back
    J = Joiner(wood, int(w*10)); m = J.m; n = max(1, round(w/.62)); J.b((d0, -w/2, .10), (d1, -w/2+.025, .855), 2); J.b((d0, w/2-.025, .10), (d1, w/2, .855), 2); J.b((d0, -w/2+.02, .10), (d0+.012, w/2-.02, .855), 2); J.b((d1-.010, -w/2+.02, .10), (d1-.002, w/2-.02, .855), 2); m.box((d0+.02, -w/2+.02, 0), (d1-.05, w/2-.02, .101), 'black')
    for i in range(n): a, b = -w/2+.012+(w-.024)*i/n+.003, -w/2+.012+(w-.024)*(i+1)/n-.003; J.drawer(a, b, .690, .842, d1, .018); J.door(a, b, .108, .680, d1, .070, .020); knob(m, (d1+.020, b-.035 if i % 2 == 0 else a+.035, .42), .012); [m.cyl((d1+.010, a if i % 2 == 0 else b, z-.028), (d1+.010, a if i % 2 == 0 else b, z+.028), .005, 'brass', 8) for z in (.20, .59)]
    slab_top(m, d0-.008, d1+.060, -w/2-.010, w/2+.010, .857, .900, top); m.cyl((d1+.095, -w/2+.12, .80), (d1+.095, w/2-.12, .80), .009, 'nickel', 12) if wood == 'panel_white' else None
    if wood == 'panel_white': [m.tube([(d1+.018, y, .80), (d1+.070, y, .80), (d1+.095, y, .80)], .006, 'nickel', 8) for y in (-w/2+.14, w/2-.14)]
    m.col = [(d0, -w/2, 0, d1+.06, w/2, .90)]; return m
def boards(m, x0, x1, y0, y1, z0, z1, n, wood, q, r=.004):             # top of n planks along y; the panel below closes the joints
    J = Joiner(wood, int(q.integers(99))); m.box((x0+.01, y0+.01, z0+.002), (x1-.01, y1-.01, z1-.003), wood); d = (x1-x0)/n; [J.b((x0+d*i+.0012, y0+q.uniform(-.002, .002), z0), (x0+d*(i+1)-.0012, y1+q.uniform(-.002, .002), z1), 1, r) for i in range(n)]; m.add(J.m)
def bench_long(w=2.4, wood='pine'):
    m = Mesh(); q = r_(2); boards(m, -.17, .17, -w/2, w/2, .412, .450, 2, wood, q, .006); J = Joiner(wood, 3)
    for s in (-1, 1): y = s*(w/2-.22); [J.b((x-.035, y-.022, .055), (x+.035, y+.022, .412), 2) for x in (-.10, .10)]; J.b((-.16, y-.028, 0), (.16, y+.028, .055), 0, .008); J.b((-.15, y-.026, .365), (.15, y+.026, .412), 0, .006); [m.lathe([(.009, 0), (.007, .003), (0, .004)], 'iron', (x, y, .450), 8) for x in (-.11, -.05, .05, .11)]
    J.b((-.014, -w/2+.16, .175), (.014, w/2-.16, .245), 1); [J.b((-.030, s*(w/2-.165)-.012, .165), (.030, s*(w/2-.165)+.012, .262), 2) for s in (-1, 1)]; m.add(J.m); return m
def table_long(w=2.4, wood='pine'):
    m = Mesh(); q = r_(4); boards(m, -.38, .38, -w/2, w/2, .722, .760, 4, wood, q, .005); J = Joiner(wood, 5); [J.b((-.375, s*(w/2-.045)-.040, .700), (.375, s*(w/2-.045)+.040, .722), 0) for s in (-1, 1)]
    for s in (-1, 1): y = s*(w/2-.32); [J.b((x-.045, y-.030, .070), (x+.045, y+.030, .690), 2, .006) for x in (-.21, .21)]; J.b((-.34, y-.038, 0), (.34, y+.038, .070), 0, .012); J.b((-.33, y-.034, .650), (.33, y+.034, .722), 0, .008); J.b((-.17, y-.018, .33), (.17, y+.018, .40), 0)
    J.b((-.018, -w/2+.24, .325), (.018, w/2-.24, .405), 1); [J.b((-.028, s*(w/2-.262)-.010, .30), (.028, s*(w/2-.262)+.010, .43), 2) for s in (-1, 1)]; m.add(J.m); m.col = [(-.38, -w/2, .70, .38, w/2, .76), *[(-.34, s*(w/2-.32)-.04, 0, .34, s*(w/2-.32)+.04, .72) for s in (-1, 1)]]; return m
def umbrellas():
    m = Mesh(); q = r_(5); sl(m, [(0, .012), (.118, .004), (.124, 0), (.130, .006), (.124, .020), (.112, .040), (.112, .25), (.117, .262), (.112, .274), (.114, .47), (.132, .515), (.140, .530), (.136, .536), (.128, .520), (.108, .470), (.106, .05), (0, .040)], 'brass', n=48, k=90); [m.tube([(.115*np.cos(a), .115*np.sin(a), z) for a in lin(0, 2*PI, 49)[:-1]], .004, 'brass', 7, closed=True) for z in (.09, .44)]
    for i in range(5):
        a = i*1.26+q.uniform(-.2, .2); p, e = A([.055*np.cos(a+2.4), .055*np.sin(a+2.4), .045]), A([.095*np.cos(a), .095*np.sin(a), .90+q.uniform(-.03, .05)]); d = norm(e-p); o = norm(np.cross(d, [0, 1, .1])); v = np.cross(d, o); L = np.linalg.norm(e-p); out = A([np.cos(a+.6), np.sin(a+.6), 0]); W = ('mahogany', 'wicker', 'black', 'mahogany', 'hide_dark')[i]
        if i < 3:                                                      # rolled umbrella: furled folds winding round the stick
            t = lin(0, 1, 40); G = [[p+d*L*(.05+.80*u)+(o*np.cos(b)+v*np.sin(b))*(.006+.021*np.sin(PI*min(1, u*.72+.10))**.8*(1+.20*np.cos(8*(b+3.2*u)))) for b in lin(0, 2*PI, 49)] for u in t]; m.grid(G, ('wool_black', 'wool_green', 'wool_navy')[i], closed=True); m.tube([p+d*L*.60+(o*np.cos(b)+v*np.sin(b))*.0275 for b in lin(0, 2*PI, 19)[:-1]], .0022, 'black', 5, closed=True); m.tube([p-d*.02, p+d*L*.06], [.003, .005], 'steel', 7)
        else: m.tube([p, p+d*.03], .0085, 'brass', 10)
        m.tube([p, e], .0068 if i < 3 else .0082, W, 10); b = lin(0, PI*1.05, 17); m.tube([e+d*.012]+[e+d*(.03+.048*np.sin(u))+out*.032*(1-np.cos(u)) for u in b], .0085, W, 10) if i % 2 == 0 else sl(m, [(0, 0), (.010, .004), (.012, .012), (.020, .030), (.018, .044), (0, .052)], 'silver', tuple(e), 20, 20); m.tube([e-d*.004, e+d*.012], .0098, 'silver', 12)
    return m
def plume(m, P, L, mat, q, n=64):                                      # ostrich feather: soft barbs drooping from a curved quill
    from scipy.interpolate import CubicSpline as CS
    f = CS(range(len(P)), A(P)); t = lin(0, len(P)-1, 30); m.tube(f(t), lin(.0022, .0008, 30), mat, 5)
    for i in range(n):
        u = (i+.5)/n; p, d = f(u*(len(P)-1)), norm(f(u*(len(P)-1), 1)); s = norm(np.cross(d, [0, 0, 1.])); l = L*np.sin(PI*min(1, u*.86+.14))**.6
        for k in (-1, 1):
            for j in (0, 1): a = q.uniform(-.25, .25); w = .0030; T = lin(0, 1, 6); C = [p+s*k*l*v*(1-.25*v)+d*l*(.55*v+a*v)+A([0, 0, 1])*l*(.35*v*(1-j*.6)-.95*v**2.4) for v in T]; G = [[c-d*w*(1.1-v), c+d*w*(1.1-v)] for c, v in zip(C, T)]; m.grid(G, mat); m.grid(G, mat, flip=True)
def hat_lady(sd=0):                                                    # wide-brimmed straw or velvet hat with ribbon, roses and ostrich plumes
    from cabinet import petals
    m = Mesh(); q = r_(sd+2); b, rb_, pl = (('wool_navy', 'petal_pink', ('petal_white', 'petal_white')), ('wicker', 'velvet_green', ('petal_yellow', 'petal_white')), ('wool_black', 'velvet_red', ('wool_black', 'petal_red')))[sd % 3]; a = lin(0, 2*PI, 73); brim = lambda r, z: [(r*1.12*np.cos(t), r*.95*np.sin(t), z+max(0, r-.10)*.34*np.sin(t+.6)**2*(1 if np.sin(t) > 0 else .35)+.006*np.sin(3*t)*(r > .15)) for t in a]
    m.grid([brim(.0, .004), brim(.10, .004), brim(.16, .006), brim(.215, .012), brim(.226, .018), brim(.224, .022), brim(.212, .019), brim(.16, .012), brim(.112, .010), brim(.110, .035), brim(.106, .070), brim(.092, .096), brim(.066, .110), brim(.035, .114), brim(0, .114)], b, closed=True)
    m.grid([brim(.1135, .012), brim(.1155, .016), brim(.1145, .040), brim(.1115, .044)], rb_, closed=True); [plume(m, [(.122*np.cos(a0+u*1.5)*(1+.16*u), .104*np.sin(a0+u*1.5)*(1+.16*u), .040+.120*np.sin(u*2.5)) for u in lin(0, 1, 6)], .050, pl[k], q) for k, a0 in enumerate((1.7, 2.5))]; [petals(m, (.130*np.cos(t), .111*np.sin(t), .040), (np.cos(t), np.sin(t), .55), .017, ('petal_pink', 'petal_red', 'petal_white')[(k+sd) % 3], q, ((3, .22, .1), (3, .42, .25), (4, .62, .5), (5, .85, .85), (6, 1.1, 1.2))) for k, t in enumerate((-.45, 0, .45))]; return m
def calendar():                                                        # April 1912, days crossed off
    m = Mesh(); w = .22; h = w*aspect('calendar'); m.box((0, -w/2-.012, -.012), (.003, w/2+.012, h+.10), 'kraft'); sheet(m, 'ship', w, UP, (.0042, 0, h+.052), back='paper', n=3, part=(.25, .72)); sheet(m, 'calendar', w, UP, (.010, 0, h/2), bow=.004, n=7); m.box((.002, -w/2, h-.006), (.012, w/2, h+.004), 'brass'); m.tube([(.002, -.05, h+.098), (.003, 0, h+.130), (.002, .05, h+.098)], .0012, 'rope', 5); return m
def logbook():                                                         # ship's log lying open, pencil in the fold
    m = Mesh(); H = .30; W_ = .21; rb(m, (-H/2-.008, -W_-.010, 0), (H/2+.008, W_+.010, .005), 'wool_navy', .002); f = lambda v: .020*np.sin(PI*min(1, v*1.02))**.55*(1-.35*v)+.004; y = lin(0, 1, 17)
    for s in (-1, 1):
        G = [[(x, s*v*W_, f(v)) for v in y] for x in (-H/2, H/2)]; m.grid(G, 'paper', flip=s < 0); [m.quads([[(x, s*y[i]*W_, .004), (x, s*y[i+1]*W_, .004), (x, s*y[i+1]*W_, f(y[i+1])), (x, s*y[i]*W_, f(y[i]))][::e]], 'page') for x in (-H/2, H/2) for i in range(16) for e in (1, -1)]; m.quads([[(-H/2, s*W_, .004), (H/2, s*W_, .004), (H/2, s*W_, f(1)), (-H/2, s*W_, f(1))][::e] for e in (1, -1)], 'page')
        w = .145; sheet(m, 'log', w, None, (0, s*(W_/2), .0008), n=15, z=lambda u, v, s=s: f(abs(s*W_/2+w/2-w*u)/W_), part=(0, 1))
    m.tube([(-.11, .012, .013), (.055, .006, .013), (.068, .0055, .013)], [.0036, .0036, .0003], 'enamel_red', 7); return m
LIB = dict(calendar=(calendar, 0, 0, (.02, .26), 0), logbook=(logbook, 1.4, .002, (.32, .45), 1), frame=(frame, .4, .0004, (.14, .14), 1), frame2=(F(frame, 'sil1'), .4, .0004, (.14, .14), 1), frame3=(F(frame, 'ship', .155, 'mahogany', False), .4, .0004, (.14, .16), 1), frame4=(F(frame, 'sil2', .100, 'brass'), .4, .0004, (.14, .14), 1), frame5=(F(frame, 'sil3', .115, 'mahogany', False), .4, .0004, (.14, .14), 1),
    newspaper=(newspaper, .1, .0008, (.35, .27), 1), newspaper2=(F(newspaper, True, 2), .1, .0008, (.35, .27), 1), menu=(menu, .03, .00004, (.08, .10), 1), menu3=(card, .03, .00004, (.20, .13), 1), telegram=(F(card, 'tele', .20), .02, .00003, (.15, .20), 1), telegram2=(F(card, 'telegram2', .20), .02, .00003, (.11, .20), 1), letters=(letters, .5, .0008, (.35, .5), 0), letters2=(F(letters, 2), .5, .0008, (.35, .5), 0), msg_spike=(msg_spike, .15, .0002, (.12, .17), 1), music_stand=(music_stand, 2, .002, (.5, .5), 1),
    curtains=(curtains, 0, 0, (.12, 1.1), 0), curtains_g=(F(curtains, .95, 1.0, 'curtain_green'), 0, 0, (.12, 1.1), 0), curtains_l=(F(curtains, .8, .75, 'linen'), 0, 0, (.12, .9), 0), table_lamp=(table_lamp, 1.6, .0008, (.3, .3), 1), coffee_pot=(coffee_pot, .7, .0012, (.25, .14), 1), tea_tray=(tea_tray, 2.2, .0012, (.4, .56), 1), opera_glasses=(opera_glasses, .25, .0001, (.05, .11), 1), brush_set=(brush_set, .8, .0005, (.24, .36), 1), linen_stack=(linen_stack, 6, .05, (.36, .5), 1), linen_stack2=(F(linen_stack, 5), 6, .05, (.36, .5), 1), bundle=(bundle, 6, .06, (.46, .64), 1), bundle2=(F(bundle, 1), 6, .06, (.46, .64), 1), bundle3=(F(bundle, 2), 6, .06, (.46, .64), 1),
    counter=(counter, 0, 0, (.75, 2.05), 1), counter_oak=(F(counter, 1.8, 'oak', 'oak'), 0, 0, (.75, 1.85), 1), table_long=(table_long, 0, 0, (.8, 2.4), 1), bench_long=(bench_long, 15, .024, (.36, 2.4), 1), umbrellas=(umbrellas, 6, .01, (.32, .32), 1), hat_lady=(hat_lady, .3, .004, (.52, .45), 1), hat_lady2=(F(hat_lady, 1), .3, .004, (.52, .45), 1), hat_lady3=(F(hat_lady, 2), .3, .004, (.52, .45), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    import time
    for k, v in LIB.items(): t = time.time(); T = v[0]().arrays()[0]; assert np.isfinite(T).all(), k; print(f'{k:14s}{len(T):7d} tris lo {T.reshape(-1, 3).min(0).round(2)} hi {T.reshape(-1, 3).max(0).round(2)} foot {v[3]} {time.time()-t:.1f} s')
