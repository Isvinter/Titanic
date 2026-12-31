"""Gear of the open decks, the windlass room and the cloakroom. Origin on the floor, back towards -x."""
import numpy as np
from meshlib import *
from props import rb
from smalls import sl, UP, M1
from fittings import ringt
from stores import board
PI = np.pi; lin = np.linspace; r_ = np.random.default_rng; F = lambda f, *a, **k: (lambda: f(*a, **k))
def coat_rail(sd=1):                                                   # long stand of the cloakroom: coats on hangers with numbered checks, hats on the slatted shelf above
    from details6 import coat; from wares import bowler, topper, cap; from smalls import hat_lady
    m = Mesh(); W = 'mahogany'; B = 'brass'; q = r_(sd); L = 1.0
    for s in (-1, 1): sl(m, [(.030, .06), (.034, .12), (.022, .20), (.024, .85), (.022, 1.45), (.034, 1.54), (.024, 1.62), (.026, 1.84), (.034, 1.88), (.026, 1.92), (0, 1.945)], W, (0, s*L, 0), 20, 40); rb(m, (-.30, s*L-.028, .030), (.30, s*L+.028, .080), W, .010); [m.lathe([(0, 0), (.030, 0), (.034, .012), (.026, .030), (0, .032)], W, (sx*.26, s*L, 0), 16) for sx in (-1, 1)]; [m.tube([(sx*.20, s*L, .08), (sx*.06, s*L, .30)], .012, W, 8) for sx in (-1, 1)]
    rb(m, (-.018, -L, .16), (.018, L, .20), W, .003); m.cyl((0, -L, 1.60), (0, L, 1.60), .014, B, 14); [m.tube([(0, s*L, 1.74), (.17*sx, s*L, 1.77)], .010, B, 8) for s in (-1, 1) for sx in (-1, 1)]; [m.cyl((x, -L-.02, 1.775), (x, L+.02, 1.775), .0075, B, 9) for x in lin(-.17, .17, 6)]
    y = -L+.12; K = [('wool_black', 'black'), ('wool_navy', 'gold'), ('wool_brown', 'black'), ('wool_grey', 'black')]; C = [coat(a, b, l, sd=i+sd) for i, ((a, b), l) in enumerate(zip(K, (1.10, 1.18, 1.05, 1.12)))]
    while y < L-.10:
        if q.random() < .84:
            m.tube([(0, y, 1.632), (.004, y+.012, 1.622), (0, y+.015, 1.605), (0, y+.004, 1.585), (0, y, 1.560)], .0022, 'steel', 6); m.tube([(-.20, y, 1.500), (-.10, y, 1.540), (0, y, 1.556), (.10, y, 1.540), (.20, y, 1.500)], [.006, .010, .011, .010, .006], 'pine', 8); m.add(C[int(q.integers(4))], rotz(PI/2*(1 if q.random() < .9 else -1)+q.uniform(-.12, .12)), (0, y-.02, 1.550)); m.add(M1(lambda g: g.lathe([(.017, 0), (.017, .0016), (0, .002)], B, n=16)), rotx(-PI/2), (.045, y+.075, 1.440))
        y += q.uniform(.17, .23)
    H = [bowler(), topper(), cap(), cap('wool_brown'), bowler(), hat_lady()]; [m.add(H[int(j)], rotz(q.uniform(0, 6)), (q.uniform(-.03, .03), yy, 1.785)) for yy, j in zip(lin(-L+.20, L-.20, 5), q.permutation(6)[:5])]; m.col = [(-.30, -L-.03, 0, .30, L+.03, .08), (-.24, -L, .35, .24, L, 1.80)]; return m
def hawser_reel():                                                     # manila hawser on its reel: cast cheeks with spokes, barrel, brake, frame bolted to the deck
    m = Mesh(); I = 'steel_grey'; R = .50; w = .52; z = .62
    for s in (-1, 1):
        y = s*w; ringt(m, (0, y, z), R, .022, I, 61, 1); ringt(m, (0, y, z), R*.60, .012, I, 49, 1); m.cyl((0, y-.035, z), (0, y+.035, z), .070, I, 24); [m.tube([(.06*np.cos(a), y, z+.06*np.sin(a)), (R*np.cos(a), y, z+R*np.sin(a))], [.020, .014], I, 8) for a in np.arange(8)*PI/4+.2]
        yy = s*(w+.095); [m.tube([(sx*.36, yy, .03), (sx*.05, yy, z+.01)], .026, I, 10) for sx in (-1, 1)]; rb(m, (-.44, yy-.045, 0), (.44, yy+.045, .030), I, .006); m.cyl((0, yy-.045, z), (0, yy+.045, z), .055, I, 20); m.tube([(-.215, yy, .26), (.215, yy, .26)], .016, I, 8); [m.lathe([(.016, 0), (.016, .012), (0, .015)], 'iron', (sx*.38, yy, .030), 6) for sx in (-1, 1)]
    m.cyl((0, -w-.15, z), (0, w+.20, z), .026, 'steel', 14); m.cyl((0, -w, z), (0, w, z), .17, 'oak', 28); r = .036; q = r_(3); n = int(2*w/(2*r*.98))
    for l in (1, 2):                                                   # the outer turns; the last layer is only half full
        rr = .33+.062*l; k0 = n if l < 2 else n//2+1
        for k in range(k0): y = -w+.036+k*2*r*.98+(r if l % 2 else 0); y < w-.02 and rope(m, [((rr+q.uniform(-.003, .003))*np.cos(a), y+.010*a/(2*PI)-.005, z+rr*np.sin(a)) for a in lin(0, 2*PI, 41)[:-1]], r, closed=True, tw=26)
    y = -w+.036+(n//2+1)*2*r*.98; P = [((.33+.124)*np.cos(a), y, z+(.33+.124)*np.sin(a)) for a in lin(PI*.9, -.1, 12)]+[(.47, y+.01, .30), (.50, y+.02, .10), (.56, y+.06, .040), (.62, y+.16, .038), (.60, y+.30, .038)]; rope(m, P, r, tw=30)
    m.tube([(0, w+.20, z), (0, w+.215, z), (.20, w+.225, z+.06), (.21, w+.30, z+.063)], [.024, .020, .016, .016], I, 10); m.col = [(-.52, -w-.06, .10, .52, w+.06, 1.14), (-.44, -w-.15, 0, .44, w+.15, .10)]; return m
def rope(m, P, r, closed=False, tw=20., mat='rope'):                   # three-strand rope along P: strands laid round the centre line
    P = A(P, float); n = len(P); d = np.gradient(P, axis=0)
    if closed: d = np.roll(P, -1, 0)-np.roll(P, 1, 0)
    d = norm(d); u0 = np.cross(d, [0, 1., 0]); u0 = np.where(np.linalg.norm(u0, axis=1, keepdims=True) < .1, np.cross(d, [1., 0, 0]), u0); u = norm(u0); v = np.cross(d, u); k = 4; T = np.arange(n*k if closed else (n-1)*k+1)/k; i0 = np.floor(T).astype(int); f = (T-i0)[:, None]; i1 = (i0+1) % n if closed else np.minimum(i0+1, n-1); i0 = np.minimum(i0, n-1)
    c = P[i0]*(1-f)+P[i1]*f; uu = norm(u[i0]*(1-f)+u[i1]*f); vv = norm(v[i0]*(1-f)+v[i1]*f); L = 2*PI*max(1, round(tw/3))*T/(n if closed else n-1)
    for s in range(3): a = L+s*2*PI/3; m.tube(c+r*.50*(np.cos(a)[:, None]*uu+np.sin(a)[:, None]*vv), r*.56, mat, 6, closed=closed)
def paint_pots():                                                      # bosun's paint: tins on a splashed board, brushes, turpentine
    m = Mesh(); q = r_(5); board(m, (-.16, -.42, 0), (.16, .42, .022), 'pine'); C = ('paint_white', 'enamel_red', 'black', 'paint_white', 'enamel_green')
    for k, (x, y, r, h) in enumerate(((-.03, -.30, .075, .17), (.05, -.12, .060, .13), (-.06, .02, .068, .15), (.04, .17, .075, .17), (-.05, .32, .055, .11))):
        c = (x, y, .022); sl(m, [(0, .002), (r-.003, .002), (r, 0), (r+.001, .003), (r, h*.5), (r, h-.003), (r+.0022, h), (r-.001, h+.001), (r-.002, h-.004), (r-.002, h*.72)], 'galvan', c, 32, 18); m.lathe([(r-.002, h*.72), (0, h*.72)], C[k], c, 28); a = q.uniform(0, 6); t = lin(0, PI, 15); m.tube([(x+(r+.004)*np.cos(a)*np.cos(b)-.4*r*np.sin(a)*np.sin(b), y+(r+.004)*np.sin(a)*np.cos(b)+.4*r*np.cos(a)*np.sin(b), .022+h-.02-(.6*r)*np.sin(b)*.4) for b in t], .0016, 'steel', 6)
        for j in range(3): b = a+1+j*.35+q.uniform(-.1, .1); l = q.uniform(.03, .10); m.tube([(x+(r+.0005)*np.cos(b), y+(r+.0005)*np.sin(b), .022+h), (x+(r+.0022)*np.cos(b), y+(r+.0022)*np.sin(b), .022+h-l*.6), (x+(r+.0015)*np.cos(b), y+(r+.0015)*np.sin(b), .022+h-l)], [.004, .0050, .0062], C[k], 6)
    for (x, y, a, c) in ((.11, -.02, 1.2, 'paint_white'), (-.13, .19, 1.8, 'enamel_red')): g = Mesh(); g.tube([(0, 0, .010), (.06, 0, .010), (.11, 0, .010), (.13, 0, .010)], [.006, .010, .008, .013], 'pine', 9); rb(g, (.128, -.024, .002), (.158, .024, .018), 'steel', .002); rb(g, (.158, -.023, .003), (.205, .023, .017), 'rope', .003); rb(g, (.185, -.024, .002), (.215, .024, .018), c, .004); m.add(g, rotz(a), (x, y, .022))
    [m.lathe([(r, 0), (r*.7, .0012), (0, .0016)], C[int(q.integers(5))], (q.uniform(-.14, .14), q.uniform(-.40, .40), .022), 9) for r in q.uniform(.004, .014, 22)]; sl(m, [(0, .002), (.052, .002), (.055, 0), (.055, .15), (.050, .158), (.018, .185), (.016, .20), (.019, .202), (.017, .212), (0, .213)], 'enamel_blue', (.22, .10, 0), 28, 24); return m
def chain_stopper():                                                   # compressor that nips the cable on its way to the hawse pipe
    m = Mesh(); I = 'steel_grey'; rb(m, (-.55, -.36, 0), (.55, .36, .045), I, .010); [m.lathe([(.026, 0), (.026, .020), (0, .024)], 'iron', (sx*.48, sy*.29, .045), 6) for sx in (-1, 0, 1) for sy in (-1, 1)]
    for s in (-1, 1): g = Mesh(); P = [(-.44, .045), (.44, .045), (.30, .30), (.17, .40), (-.17, .40), (-.30, .30)]; ys = (s*.155, s*.235); f = [[(x, y, z) for x, z in P] for y in ys]; [g.tris([[p[0], p[i], p[i+1]] if (e > 0) == (s > 0) else [p[0], p[i+1], p[i]] for i in range(1, 5)], I) for e, p in ((-1, f[0]), (1, f[1]))]; g.quads([[f[0][i], f[0][(i+1) % 6], f[1][(i+1) % 6], f[1][i]][::1 if s < 0 else -1] for i in range(6)], I); g.quads([[f[0][i], f[0][(i+1) % 6], f[1][(i+1) % 6], f[1][i]][::-1 if s < 0 else 1] for i in range(6)], I); m.add(g)
    m.cyl((.12, -.27, .33), (.12, .27, .33), .036, 'steel', 18); m.cyl((-.20, -.15, .11), (-.20, .15, .11), .085, 'steel', 24); m.tube([(.12, 0, .33), (0, 0, .345), (-.17, 0, .325), (-.24, 0, .27)], [.070, .062, .060, .048], I, 14); m.tube([(.12, .30, .33), (.10, .33, .52), (.02, .36, .92)], [.030, .024, .018], 'steel', 12); m.lathe([(0, -.03), (.026, -.018), (.030, 0), (.026, .018), (0, .03)], 'brass', (.018, .361, .94), 16); o = Mesh(); o.add(m, np.diag([1.15, 1.62, 1.42])); return o
DIG = {'1': [[(-.3, .6), (0, 1), (0, -1)]], '2': [[(-.6, .6), (-.3, 1), (.3, 1), (.6, .6), (.5, .1), (-.6, -1), (.6, -1)]], '3': [[(-.6, .9), (.1, 1), (.55, .6), (.1, .1), (.6, -.4), (.1, -1), (-.6, -.9)]], '4': [[(.3, -1), (.3, 1), (-.6, -.3), (.6, -.3)]], '5': [[(.5, 1), (-.45, 1), (-.5, .15), (.2, .2), (.6, -.35), (.1, -1), (-.6, -.85)]], '6': [[(.45, .9), (-.2, .7), (-.55, -.2), (-.4, -.85), (.2, -1), (.55, -.55), (.2, -.05), (-.45, -.2)]], '7': [[(-.6, 1), (.6, 1), (-.2, -1)]], '8': [[(0, .05), (-.5, .5), (0, 1), (.5, .5), (0, .05), (-.55, -.45), (0, -1), (.55, -.45), (0, .05)]], '9': [[(-.4, -.9), (.25, -.6), (.55, .3), (.3, .9), (-.25, 1), (-.55, .5), (-.2, .05), (.45, .2)]], '-': [[(-.5, 0), (.5, 0)]], '0': [[(0, 1), (.5, .5), (.5, -.5), (0, -1), (-.5, -.5), (-.5, .5), (0, 1)]]}
def shuffleboard():                                                    # court chalked on the planks: magic square with 10 on and 10 off, discs and two cues
    m = Mesh(); Z = .003; w = .022; c = 'paint_white'
    def seg(a, b, t=w): a, b = A(a, float), A(b, float); d = norm(b-a)*t/2; n = A([-d[1], d[0]]); p = [a-d-n, b+d-n, b+d+n, a-d+n]; m.quads([[(x, y, Z) for x, y in p]], c)
    S = .33; X0 = -1.95
    for i in range(4): seg((X0+.60, -1.5*S+i*S), (X0+.60+3*S, -1.5*S+i*S)); seg((X0+.60+i*S, -1.5*S), (X0+.60+i*S, 1.5*S))
    seg((X0+.10, 0), (X0+.60, -1.5*S)); seg((X0+.10, 0), (X0+.60, 1.5*S)); a = lin(-PI/2, PI/2, 13); [seg((X0+.60+3*S+.40*np.cos(p), 1.5*S*np.sin(p)), (X0+.60+3*S+.40*np.cos(q), 1.5*S*np.sin(q))) for p, q in zip(a, a[1:])]; seg((1.85, -.55), (1.85, .55))
    def num(t, cx, cy, h=.085):
        for k, ch in enumerate(t):
            for P in DIG[ch]: Q = [(cx-h*v, cy-(k-(len(t)-1)/2)*h*1.5-h*.62*u) for u, v in P]; [seg(p, q, .013) for p, q in zip(Q, Q[1:])]
    for i, row in enumerate(('816', '357', '492')): [num(d, X0+.60+(i+.5)*S, 1.0*S-j*S) for j, d in enumerate(row)]
    num('10', X0+.60+3*S+.18, 0); num('-10', X0+.42, 0, .065)
    for x, y, k in ((X0+.80, .10, 0), (X0+1.30, -.30, 1), (-.10, .35, 0), (.60, -.20, 1), (1.72, -.30, 0), (1.72, -.12, 0), (1.72, .16, 1), (1.72, .36, 1)): sl(m, [(0, .002), (.070, .002), (.076, .008), (.076, .022), (.070, .028), (.058, .0285), (.054, .025), (0, .025)], ('oak', 'black')[k], (x, y, 0), 36, 16)
    for y, a in ((-.62, .06), (.66, -.10)): g = Mesh(); g.tube([(0, 0, .014), (.60, 0, .014), (1.15, 0, .014)], [.0125, .0135, .0125], 'oak', 10); g.tube([(-.075, -.075, .014), (-.050, -.066, .014), (-.012, -.030, .014), (0, 0, .014), (-.012, .030, .014), (-.050, .066, .014), (-.075, .075, .014)], [.008, .011, .012, .013, .012, .011, .008], 'oak', 9); m.add(g, rotz(a), (.45, y, 0))
    return m
def deckchair_stack():                                                 # steamer chairs folded and leant together under a lashing, rugs on top
    m = Mesh(); W = 'teak'; q = r_(2)
    for k in range(5):
        g = Mesh()
        for s in (-1, 1): g.add(M1(lambda b: board(b, (-.012, s*.272-.012, 0), (.030, s*.272+.012, 1.58), W, 2))); g.add(M1(lambda b: board(b, (-.040, s*.240-.010, .10), (-.012, s*.240+.010, 1.12), W, 2))); g.tube([(.040, s*.292, .74), (.046, s*.300, .95), (.040, s*.292, 1.20)], [.010, .024, .012], W, 9)
        [g.add(M1(lambda b: board(b, (.004, -.262, z), (.018, .262, z+.046), W))) for z in np.arange(.05, .84, .074)]; rb(g, (-.006, -.262, 1.48), (.026, .262, 1.575), W, .006); rb(g, (0, -.262, .90), (.022, .262, .94), W, .003); a = lin(-.255, .255, 11); H = lin(.94, 1.48, 9); [g.grid([[(.011+e*.003, y, z) for y in a] for z in H], 'wicker', flip=e < 0) for e in (1, -1)]
        g.add(M1(lambda b: b.lathe([(.018, 0), (.016, .003), (0, .004)], 'brass', n=5)), UP, (.026, 0, 1.528)); m.add(g, rotz(q.uniform(-.03, .03))@roty(-.13), (-.02+.082*k, q.uniform(-.02, .02), 0))
    for z in (.55, 1.22): x0, x1 = -.26-.02 if z > 1 else -.14, .32-.13*z; P = [(x0+.04, -.315, z), (x1-.02, -.318, z), (x1, -.28, z), (x1+.005, 0, z-.01), (x1, .28, z), (x1-.02, .318, z), (x0+.04, .315, z), (x0, 0, z)]; m.tube(P, .0075, 'rope', 7, closed=True)
    for k, c in enumerate(('blanket_red', 'cloth_blue', 'wool_grey')): u = lin(-1, 1, 21); [m.grid([[(.53+.17*a*(1+.02*np.sin(5*b)), .23*b, .010+.050*k+(.048 if s > 0 else 0)*(1-abs(a)**8)**.5*(1-.10*b**6)+.003*np.sin(4*b+a*3+k)*(s > 0)) for b in u] for a in u], c, flip=s > 0) for s in (1, -1)]
    m.col = [(-.30, -.32, 0, .36, .32, 1.50), (.36, -.23, 0, .70, .23, .16)]; return m
# ---- mooring and anchor gear of the open decks
K = 'hull_black'
def capstan():                                                         # warping capstan: bolted bed with pawl ring, eight bright whelps, drumhead with sockets for the bars, brass cap
    m = Mesh(); sl(m, [(.615, 0), (.620, .010), (.620, .055), (.600, .070), (.545, .080), (.530, .110), (.500, .125), (.430, .130)], K, n=56, k=30); [m.lathe([(.026, 0), (.026, .020), (0, .028)], 'iron', (.580*np.cos(a), .580*np.sin(a), .068), 6) for a in np.arange(12)*PI/6]
    for a in np.arange(24)*PI/12: g = Mesh(); g.quads([[(.505, -.022, .124), (.505, .022, .124), (.455, .030, .150), (.455, -.010, .150)], [(.455, -.010, .150), (.455, .030, .150), (.440, .030, .124), (.440, -.010, .124)]], K); m.add(g, rotz(a))
    sl(m, [(.430, .130), (.425, .165), (.360, .200), (.300, .260), (.272, .380), (.268, .520), (.285, .680), (.330, .800), (.420, .870), (.470, .885)], K, n=56, k=40); z = lin(.205, .860, 18); R = np.interp(z, (.205, .27, .38, .52, .68, .80, .86), (.395, .345, .316, .310, .326, .368, .425))
    for a in np.arange(8)*PI/4: g = Mesh(); w = .052; g.grid([[(r, -w, q), (r+.004, -w*.6, q), (r+.005, 0, q), (r+.004, w*.6, q), (r, w, q)] for r, q in zip(R, z)], 'steel'); [g.grid([[(r-.06, e*w*1.12, q), (r, e*w, q)][::e] for r, q in zip(R, z)], K) for e in (1, -1)]; g.quads([[(R[0]-.06, -w, z[0]), (R[0], -w, z[0]), (R[0], w, z[0]), (R[0]-.06, w, z[0])][::-1]], K); m.add(g, rotz(a))
    sl(m, [(.470, .885), (.500, .892), (.505, .905)], K, n=56, k=8); sl(m, [(.505, 1.010), (.500, 1.024), (.470, 1.030), (.300, 1.036)], K, n=56, k=10); n = 12
    for k in range(n):                                                 # square sockets round the head
        a = 2*PI*k/n; h = PI/n; t = .050/.505; g = Mesh(); rr = .505; C = lambda b, z_: (rr*np.cos(b), rr*np.sin(b), z_); bs = lin(-h, -t, 4); cs_ = lin(t, h, 4); [g.quads([[C(u, .905), C(v, .905), C(v, 1.010), C(u, 1.010)]], K) for q in (bs, cs_) for u, v in zip(q, q[1:])]; g.quads([[C(-t, .905), C(t, .905), C(t, .915), C(-t, .915)], [C(-t, 1.0), C(t, 1.0), C(t, 1.010), C(-t, 1.010)]], K)
        B = [C(-t, .915), C(t, .915), C(t, 1.0), C(-t, 1.0)]; D = [(.36, y, z_) for y, z_ in ((-.050, .915), (.050, .915), (.050, 1.0), (-.050, 1.0))]; [g.quads([q[::e] for q in [[B[(i+1) % 4], B[i], D[i], D[(i+1) % 4]] for i in range(4)]+[D]], 'black') for e in (1, -1)]; m.add(g, rotz(a))
    sl(m, [(.300, 1.036), (.302, 1.050), (.285, 1.062), (.200, 1.085), (.080, 1.100), (0, 1.102)], 'brass', n=48, k=20); [m.lathe([(.012, 0), (.010, .005), (0, .007)], 'brass', (.262*np.cos(a), .262*np.sin(a), 1.066), 6) for a in np.arange(8)*PI/4]; return m
def bollard():                                                         # pair of bitts on one bed
    m = Mesh(); rb(m, (-.78, -.27, 0), (.78, .27, .040), K, .012); rb(m, (-.72, -.21, .036), (.72, .21, .075), K, .016); [m.lathe([(.026, 0), (.026, .022), (0, .030)], 'iron', (x, y, .040), 6) for x in (-.70, -.235, .235, .70) for y in (-.235, .235)]
    for x in (-.45, .45): sl(m, [(.235, .070), (.215, .095), (.182, .130), (.172, .200), (.168, .420), (.172, .560), (.190, .600), (.232, .622), (.240, .636), (.236, .652), (.215, .668), (.120, .690), (0, .694)], K, (x, 0, 0), 44, 44)
    return m
def fairlead():                                                        # three rollers between bed and top bar
    m = Mesh(); rb(m, (-.17, -.60, 0), (.17, .60, .035), K, .010); rb(m, (-.13, -.56, .032), (.13, .56, .070), K, .012); [m.lathe([(.020, 0), (.020, .018), (0, .024)], 'iron', (x, y, .035), 6) for x in (-.145, .145) for y in (-.52, -.18, .18, .52)]
    for y in (-.36, 0, .36): sl(m, [(.030, .070), (.125, .072), (.128, .085), (.110, .100), (.088, .150), (.084, .200), (.092, .262), (.120, .300), (.126, .312), (.120, .322), (.030, .324)], 'steel', (0, y, 0), 32, 34); m.cyl((0, y, .07), (0, y, .392), .030, 'iron', 14); m.lathe([(.036, 0), (.036, .022), (0, .030)], 'iron', (0, y, .378), 6)
    rb(m, (-.070, -.46, .335), (.070, .46, .378), K, .014); return m
def anchor():                                                          # the great centre anchor: tapered shank with its shackle, cast head with trunnion and two flukes, lying on chocks
    m = Mesh(); z = .62; F_ = [(-3.05, .125, .110), (-2.2, .135, .120), (0, .175, .150), (1.25, .215, .180), (1.62, .245, .205)]; c = .32; sec = lambda x, h, w: [(x, w*u, z+h*v) for u, v in ((-1, -1+c), (-1, 1-c), (-1+c, 1), (1-c, 1), (1, 1-c), (1, -1+c), (1-c, -1), (-1+c, -1))]; S = [sec(*q) for q in F_]
    for A_, B_ in zip(S, S[1:]): m.quads([[A_[i], B_[i], B_[(i+1) % 8], A_[(i+1) % 8]][::-1] for i in range(8)], K)
    m.tris([[S[0][0], S[0][i], S[0][i+1]] for i in range(1, 7)], K); m.cyl((1.72, -.52, z), (1.72, .52, z), .235, K, 28); rb(m, (1.40, -1.30, z-.30), (2.02, 1.30, z+.28), K, .10); [m.lathe([(0, -.10), (.13, -.08), (.15, 0), (.13, .08), (0, .10)], K, (1.71, s*1.34, z), 20) for s in (-1, 1)]
    for s in (-1, 1):                                                  # flukes laid back along the shank, broad at the head, chisel points
        T = [(1.55, .36, 1.16, .20), (1.05, .42, 1.10, .17), (.35, .52, 1.02, .125), (-.35, .66, .92, .075), (-.72, .76, .84, .030)]; G = []
        for x, y0, y1, h in T: zz = z+.10*(1.55-x)/2.3; G.append([(x, s*(y0+(y1-y0)*u), zz+h*v) for u, v in ((0, 0), (.12, .8), (.5, 1), (.88, .8), (1, 0), (.88, -.8), (.5, -1), (.12, -.8), (0, 0))])
        m.grid(G, K, flip=s < 0); m.tris([[G[-1][0], G[-1][i], G[-1][i+1]][::-1 if s > 0 else 1] for i in range(1, 8)], K)
    a = lin(-.62*PI, .62*PI, 17); m.tube([(-3.22-.23*np.cos(t), .20*np.sin(t)*(1 if abs(t) < 1.5 else .92), z) for t in a], .052, K, 12); m.cyl((-3.02, -.27, z), (-3.02, .27, z), .058, K, 16); [m.add(M1(lambda g: g.lathe([(.085, -.035), (.085, .035), (0, .045)], K, n=8)), rotx(-s*PI/2), (-3.02, s*.25, z)) for s in (-1, 1)]
    [rb(m, (x-.12, -.42, 0), (x+.12, .42, z-h), 'oak', .015) for x, h in ((-2.5, .13), (-.6, .165))]; [rb(m, (1.52, s*.80-.18, 0), (1.92, s*.80+.18, z-.28), 'oak', .015) for s in (-1, 1)]; m.tube([(-.6, -.40, .30), (-.6, -.24, z+.13), (-.6, 0, z+.175), (-.6, .24, z+.13), (-.6, .40, .30)], .020, 'steel', 8); return m
LIB = dict(coat_rail=(coat_rail, 0, 0, (.62, 2.1), 1), coat_rail2=(F(coat_rail, 4), 0, 0, (.62, 2.1), 1), hawser_reel=(hawser_reel, 0, 0, (1.25, 1.5), 1), paint_pots=(paint_pots, 0, 0, (.50, .86), 1), chain_stopper=(chain_stopper, 0, 0, (0, 0), 1), shuffleboard=(shuffleboard, 0, 0, (4.0, 1.5), 0), deckchair_stack=(deckchair_stack, 0, 0, (1.05, .68), 1),
    capstan=(capstan, 0, 0, (0, 0), 1), bollard=(bollard, 0, 0, (0, 0), 1), fairlead=(fairlead, 0, 0, (.34, 1.22), 1), anchor=(anchor, 0, 0, (0, 0), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    import time
    for k, v in LIB.items(): t = time.time(); m = v[0](); T = m.arrays()[0]; assert np.isfinite(T).all(), k; print(f'{k:15s}{len(T):7d} tris lo {T.reshape(-1, 3).min(0).round(3)} hi {T.reshape(-1, 3).max(0).round(3)} foot {v[3]} {time.time()-t:.1f} s')
