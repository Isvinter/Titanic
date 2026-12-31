"""The things that occur by the hundred: glasses, wall brackets, hooks, wicker chairs, hoses, hats, casks, baskets, pails. Origin on the floor, table or wall, back towards -x."""
import numpy as np
from meshlib import *
from props import rb
import labels as LB
from papers import sheet, aspect
from details import clock_dial
from smalls import sl, border, UP, M1
from fittings import ringt, screw
PI = np.pi; lin = np.linspace; r_ = np.random.default_rng; F = lambda f, *a, **k: (lambda: f(*a, **k)); cs = lambda a: (np.cos(a), np.sin(a))
# ---- on the table
WINE = dict(claret=[(0, 0), (.0325, .0004), (.0330, .0020), (.012, .0055), (.0052, .012), (.0042, .030), (.0062, .044), (.0042, .058), (.0050, .076), (.014, .084), (.028, .100), (.0330, .122), (.0322, .150), (.0292, .168), (.0284, .1684), (.0312, .150), (.0320, .122), (.0268, .1015), (.012, .0875), (0, .0850)],
    hock=[(0, 0), (.0325, .0004), (.0330, .0020), (.011, .0055), (.0050, .012), (.0044, .040), (.0072, .052), (.0044, .064), (.0072, .076), (.0046, .090), (.0060, .106), (.020, .114), (.0300, .130), (.0305, .146), (.0280, .164), (.0272, .1644), (.0296, .146), (.0290, .131), (.018, .1165), (0, .1115)],
    coupe=[(0, 0), (.0315, .0004), (.0320, .0020), (.011, .0055), (.0050, .012), (.0042, .045), (.0060, .056), (.0042, .066), (.0052, .082), (.016, .088), (.0340, .098), (.0395, .112), (.0398, .124), (.0390, .1244), (.0386, .1125), (.0330, .0995), (.014, .0905), (0, .0890)])
def wine(k='claret'): m = Mesh(); sl(m, WINE[k], 'crystal', n=22, k=34); return m
def tumbler(m, c, h=.092, r=.036, fill=0):                             # cut foot, plain rim, a finger of whisky
    x, y, z = c; sl(m, [(0, 0), (r*.80, 0), (r*.84, .003), (r*.88, h*.45), (r, h), (r-.0018, h), (r*.86, h*.45), (r*.76, .010), (0, .009)], 'crystal', c, 24, 20)
    for a in np.arange(12)*PI/6: p, q = A([x+r*.832*np.cos(a), y+r*.832*np.sin(a), z+.006]), A([x+r*.895*np.cos(a), y+r*.895*np.sin(a), z+h*.40]); m.tube([p, q], .0016, 'crystal', 4)
    fill and m.lathe([(r*.74, .0105), (r*.80, .0105+fill), (0, .0105+fill)], 'bottle_amber', c, 20)
def siphon(m, c):                                                      # soda siphon: ribbed glass, nickel head with lever and spout
    g = Mesh(); sl(g, [(0, 0), (.040, 0), (.044, .005), (.044, .135), (.040, .165), (.024, .200), (.017, .212), (.017, .222)], 'crystal', n=30, k=30); [ringt(g, (0, 0, z), .0440, .0011, 'crystal', 31, 2) for z in (.012, .020, .128, .136)]
    sl(g, [(.0195, .214), (.0205, .218), (.0205, .238), (.015, .246), (.012, .268), (.014, .272), (.010, .280), (0, .281)], 'nickel', n=20, k=20); g.tube([(.010, 0, .258), (.032, 0, .262), (.046, 0, .254), (.050, 0, .236)], [.0062, .0056, .0050, .0044], 'nickel', 10); g.tube([(.004, 0, .280), (-.016, 0, .284), (-.040, 0, .272), (-.050, 0, .246)], [.004, .0050, .0046, .0036], 'nickel', 8); g.cyl((0, 0, .02), (0, 0, .21), .0022, 'crystal', 6)
    m.add(g, rotz(.6), c)
def glasses(k=0):
    m = Mesh()
    if k == 0:                                                         # whisky and soda on a small tray
        sl(m, [(0, .0015), (.092, .0015), (.098, .003), (.104, .010), (.1065, .0105), (.1055, .0125), (.102, .0115), (.096, .0045), (0, .0032)], 'silver', (.02, 0, 0), 48, 20); siphon(m, (-.018, .048, .0032)); tumbler(m, (.052, -.018, .0032), fill=.016); tumbler(m, (-.030, -.050, .0032))
    else:                                                              # emptied glasses left standing
        tumbler(m, (.03, -.055, 0), fill=.007); tumbler(m, (-.03, .015, 0)); m.add(wine('claret'), None, (.055, .055, 0)); k > 1 and m.add(wine('coupe'), None, (-.045, .095, 0))
    return m
def cruet():                                                           # plated stand with ring handle: oil, vinegar, mustard, pepper
    m = Mesh(); S = 'silver'; sl(m, [(0, .004), (.050, .004), (.056, .005), (.0605, .0085), (.0615, .0115), (.0595, .0125), (.054, .0085), (0, .0075)], S, n=40, k=20)
    for a in np.arange(4)*PI/2: m.lathe([(0, 0), (.0055, .001), (.0065, .004), (.003, .007)], S, (.050*np.cos(a), .050*np.sin(a), 0), 10)
    sl(m, [(.0055, .007), (.0035, .016), (.0030, .10), (.0045, .106), (.0030, .112), (.0030, .172), (.0052, .177), (0, .182)], S, n=12, k=24); ringt(m, (0, 0, .190), .0145, .0022, S, 25, 1)
    for k, a in enumerate(np.arange(4)*PI/2+PI/4):
        x, y = .0325*np.cos(a), .0325*np.sin(a); c = (x, y, .0075); ringt(m, (x, y, .060), .0202, .0014, S, 25, 2); m.cyl((.003*np.cos(a), .003*np.sin(a), .060), (.0125*np.cos(a), .0125*np.sin(a), .060), .0014, S, 6)
        if k < 2: sl(m, [(0, .001), (.0165, .001), (.0182, .004), (.0180, .050), (.0135, .066), (.0068, .078), (.0064, .092), (.0088, .096), (.0066, .098)], ('bottle_yellow', 'bottle_brown')[k], c, 20, 24); sl(m, [(.0050, .096), (.0060, .099), (.0092, .108), (.0070, .118), (0, .122)], 'glassy', c, 14, 12)
        else: sl(m, [(0, .001), (.0165, .001), (.0182, .004), (.0184, .040), (.0170, .058), (.0150, .062)], 'glassy', c, 20, 18); sl(m, [(.0176, .058), (.0180, .061), (.0170, .070), (.0085, .080), (.0036, .083), (.0052, .088), (0, .092)], S, c, 20, 18); k == 3 and m.tube([(x*1.3, y*1.3, .073), (x*1.95, y*1.95, .092), (x*2.0, y*2.0, .097)], [.0018, .0016, .0028], S, 7)
    return m
def jug():                                                             # ewer standing in its wash bowl, gilt lines
    m = Mesh(); P = 'porcelain'; sl(m, [(0, .006), (.080, .006), (.084, 0), (.090, 0), (.094, .010), (.128, .038), (.160, .078), (.176, .104), (.186, .110), (.186, .113), (.173, .109), (.155, .080), (.122, .042), (.086, .018), (0, .016)], P, n=56, k=50)
    a = lin(0, 2*PI, 49); prof = [(0, .017), (.050, .017), (.054, .022), (.056, .030), (.082, .066), (.0935, .110), (.086, .160), (.062, .205), (.049, .240), (.050, .268), (.060, .296), (.066, .312)]; from scipy.interpolate import PchipInterpolator as pc
    L = lin(0, 1, len(prof)); R, Z = pc(L, [p[0] for p in prof]), pc(L, [p[1] for p in prof]); t = lin(0, 1, 46); lip = lambda u, v: np.clip((u-.80)/.20, 0, 1)**1.6*np.exp(-(((v-PI) % (2*PI)-PI)/.42)**2)
    G = [[((R(u)+.040*lip(u, v))*np.cos(v), (R(u)+.004*lip(u, v))*np.sin(v), Z(u)+.012*lip(u, v)-.010*np.clip((u-.85)/.15, 0, 1)*np.sin(v)**2) for v in a] for u in t]; m.grid(G, P, closed=True); I = [[((R(u)-.005+.040*lip(u, v))*np.cos(v), (R(u)-.005+.004*lip(u, v))*np.sin(v), Z(u)+.012*lip(u, v)-.010*np.clip((u-.85)/.15, 0, 1)*np.sin(v)**2) for v in a] for u in t[::-1][:22]]
    m.grid(I, P, closed=True); m.grid([G[-1], I[0]], P, closed=True); m.tube([(p[0]*.985, p[1]*.985, p[2]+.0006) for p in G[-1][:-1]], .0014, 'gilt', 5, closed=True); [ringt(m, (0, 0, z), r, .0009, 'gilt', 57, 2) for z, r in ((.1128, .1865), (.110, .0936))]
    m.tube([(-.055, 0, .296), (-.074, 0, .312), (-.104, 0, .300), (-.122, 0, .262), (-.122, 0, .214), (-.106, 0, .172), (-.086, 0, .152)], [.0070, .0080, .0082, .0078, .0074, .0078, .0095], P, 12); return m
def candle():                                                          # enamelled chamber stick with a burnt candle and snuffed wick
    m = Mesh(); E = 'enamel_blue'; sl(m, [(0, .001), (.055, 0), (.063, .006), (.073, .018), (.0745, .0195), (.0735, .0205), (.060, .008), (.054, .003), (0, .004)], E, n=40, k=26); sl(m, [(.021, .003), (.0165, .010), (.0155, .034), (.021, .040), (.0205, .042), (.0125, .038), (.0120, .030)], E, n=26, k=20)
    m.tube([(-.070, 0, .017), (-.090, 0, .034), (-.104, 0, .026), (-.100, 0, .008), (-.076, 0, .006)], .0034, E, 8); q = r_(2); a = lin(0, 2*PI, 22); g = [[(r*(1+.07*w*np.sin(3*v+1)), z+w*.004*np.sin(2*v)) for v in a] for r, z, w in ((.0112, .028, 0), (.0112, .060, .4), (.0114, .082, 1), (.0095, .086, 1), (.0050, .081, .3), (0, .080, 0))]
    m.grid([[(r*np.cos(v), r*np.sin(v), z) for (r, z), v in zip(row, a)] for row in g], 'petal_white', closed=True); m.tube([(0, 0, .079), (.0005, 0, .088), (.0035, .001, .093)], .0009, 'black', 5)
    for k in range(5): b = q.uniform(0, 2*PI); L = q.uniform(.014, .040); e = A([np.cos(b), np.sin(b), 0]); m.tube([e*.0085+[0, 0, .0835], e*.0112+[0, 0, .0800], e*.0116+[0, 0, .080-L*.6], e*.0114+[0, 0, .080-L], e*.0108+[0, 0, .078-L]], [.0008, .0016, .0017, .0026, .0008], 'petal_white', 8)
    return m
def watch():                                                           # half hunter with its chain laid in a curve
    m = Mesh(); G = 'gold'; sl(m, [(0, 0), (.018, .0004), (.0225, .0030), (.0236, .0060), (.0225, .0085), (.0205, .0098), (.0198, .0092)], G, n=44, k=20); m.disc((0, 0, .0086), .0199, 'china', 36)
    for k in range(12): c, s = cs(k*PI/6); m.box((.0166*c-.0005-.0011*abs(c), .0166*s-.0005-.0011*abs(s), .0086), (.0166*c+.0005+.0011*abs(c), .0166*s+.0005+.0011*abs(s), .0089), 'black')
    for L, a, w in ((.0095, 2.5, .0008), (.0140, .55, .0006)): m.tube([(0, 0, .0092), (L*np.cos(a), L*np.sin(a), .0092)], [w, w*.4], 'black', 5)
    m.cyl((.0225, 0, .0060), (.0270, 0, .0060), .0022, G, 10); m.lathe([(0, 0), (.0032, .0004), (.0034, .0028), (0, .0036)], G, (.0268, 0, .0042), 12); m.tube([(.0245+.0068*(1-np.cos(t)), .0068*np.sin(t), .0060) for t in lin(.3, 2*PI-.3, 17)], .0008, G, 6)
    t = lin(0, 1, 34); P = [(.040+.050*u+.012*np.sin(5*u), .026*np.sin(7.5*u), .0018) for u in t]
    for i, (p, q) in enumerate(zip(P, P[1:])): d = norm(A(q)-A(p)); n = A([-d[1], d[0], 0]) if i % 2 else A([0, 0, .8]); m.tube([A(p)+A([0, 0, .0006])+d*.0024*np.cos(v)+n*.0013*np.sin(v) for v in lin(0, 2*PI, 9)[:-1]], .00045, G, 4, closed=True)
    m.cyl((.0905, P[-1][1]-.007, .002), (.0905, P[-1][1]+.007, .002), .0012, G, 7); return m
def medicine():                                                        # poison-ribbed bottle with label, pill box, spoon
    m = Mesh(); c = (-.018, -.022, 0); g = Mesh(); a = lin(0, 2*PI, 49); sq = lambda v, r: (r*1.10*np.sign(np.cos(v))*abs(np.cos(v))**.42, r*.72*np.sign(np.sin(v))*abs(np.sin(v))**.42)
    P = [(0, .001), (.026, .001), (.028, .004), (.028, .078), (.022, .092), (.0095, .100), (.0088, .112), (.0125, .114), (.0125, .121), (.008, .122)]; g.grid([[(*(sq(v, r) if z < .095 else (r*np.cos(v), r*np.sin(v))), z) for v in a] for r, z in P], 'bottle_brown', closed=True); g.lathe([(.0078, .118), (.0092, .132), (0, .133)], 'cork', n=14); m.add(g, rotz(.35), c)
    m.add(M1(lambda k: (k.quads([[(.022, .0207, .018), (-.022, .0207, .018), (-.022, .0207, .070), (.022, .0207, .070)]], 'paper'), [k.quads([[(s, .0210, z), (-e, .0210, z), (-e, .0210, z+.0016), (s, .0210, z+.0016)]], 'black') for s, e, z in ((.016, .016, .060), (.012, .010, .052), (.018, .018, .044), (.018, .015, .038), (.018, .006, .032))])), rotz(.35), c)
    m.lathe([(0, 0), (.0185, 0), (.0185, .011), (.0195, .011), (.0195, .019), (0, .0195)], 'kraft', (.040, .018, 0), 26); m.lathe([(.0150, .0197), (0, .0198)], 'paper', (.040, .018, 0), 22)
    g = Mesh(); u = lin(0, 1, 9); v = lin(-1, 1, 9); f = lambda i, j: (.017*(2*i-1), .0105*j*np.sqrt(max(0, 1-(2*i-1)**2*.92)), .0045+.0045*((2*i-1)**2+.8*j*j)-.004); G = [[f(i, j) for j in v] for i in u]; g.grid(G, 'silver'); g.grid(A(G)-[0, 0, .0007], 'silver', flip=True); g.tube([(-.016, 0, .0048), (-.040, 0, .009), (-.078, 0, .0030), (-.092, 0, .0026)], [.0018, .0015, .0022, .0034], 'silver', 7); m.add(g, rotz(-1.15), (.040, -.036, 0)); return m
# ---- on the wall
def sconce(arms=2, shade='lamp_dim'):                                  # ormolu bracket: oval plate with bow, leafy arms, candle tubes under pleated silk shades
    m = Mesh(); G = 'gilt'; f = Mesh(); a = lin(0, 2*PI, 41); pr = [(1., 0), (1.02, .004), (.94, .011), (.84, .008), (.78, .010), (.55, .016), (0, .021)]; f.grid([[(x, -.040*k*np.sin(t), .078*k*np.cos(t)) for t in a] for k, x in pr], G, closed=True); m.add(f)
    N = 34; [m.lathe([(0, 0), (.0022, .0012), (0, .0036)], G, (.0085, -.0355*np.sin(t), .0695*np.cos(t)-.0015), 6) for t in lin(0, 2*PI, N+1)[:-1]]
    for s in (-1, 1): m.tube([(.010, s*.004, .092), (.016, s*.026, .112), (.012, s*.044, .104), (.010, s*.034, .090), (.013, s*.006, .092)], [.0022, .0050, .0058, .0046, .0022], G, 8); m.tube([(.011, s*.004, .090), (.014, s*.016, .070), (.012, s*.030, .062), (.012, s*.038, .046)], [.0030, .0044, .0036, .0010], G, 7)
    sl(m, [(0, -.142), (.006, -.136), (.0105, -.124), (.006, -.112), (.012, -.100), (.016, -.086), (.010, -.074)], G, (.012, 0, 0), 16, 20); m.lathe([(0, .086), (.0085, .090), (.0085, .098), (0, .103)], G, (.013, 0, 0), 12)
    for y in ([-.115, .115] if arms == 2 else [0]):
        P = [(.014, y*.05, -.022), (.034, y*.30, -.062), (.070, y*.62, -.078), (.106, y*.92, -.060), (.120, y, -.028)] if arms == 2 else [(.014, 0, -.022), (.040, 0, -.064), (.080, 0, -.072), (.112, 0, -.054), (.120, 0, -.028)]; m.tube(P, [.0085, .0068, .0058, .0056, .0062], G, 10); X = A(P, float)
        for i, up in ((1, 1), (2, -1)): d = norm(X[i+1]-X[i-1]); u = A([0, 0, float(up)]); m.tube([X[i]-d*.004, X[i]+d*.012+u*.010, X[i]+d*.026+u*.018, X[i]+d*.032+u*.011], [.0046, .0052, .0036, .0010], G, 7)
        c = (.120, y, 0); sl(m, [(0, -.030), (.008, -.026), (.012, -.016), (.022, -.008), (.0265, -.001), (.0255, .001), (.014, -.004), (.0125, .010), (.0135, .014), (.0105, .015)], G, c, 24, 26); m.lathe([(.0098, .012), (.0098, .082), (.004, .084)], 'petal_white', c, 16); m.lathe([(.004, .083), (.0085, .092), (.0112, .106), (.0070, .126), (0, .140)], 'lamp', c, 12)
        sl(m, [(.0610, .076), (.0520, .108), (.0415, .140), (.0350, .168)], shade, c, k=7, ribs=(26, .022)); [ringt(m, (c[0], y, z), r, .0014, G, 37, 2) for z, r in ((.0755, .0622), (.1685, .0358))]; [m.lathe([(0, -.009), (.0016, -.006), (0, 0)], G, (c[0]+.0620*np.cos(t), y+.0620*np.sin(t), .0745), 5) for t in np.arange(30)*PI/15]; [m.tube([(c[0]+.010*np.cos(t), y+.010*np.sin(t), .082), (c[0]+.036*np.cos(t), y+.036*np.sin(t), .160)], .0008, G, 4) for t in (.5, .5+2*PI/3, .5+4*PI/3)]
    return m
def hooks(w=1., wood='pine'):                                          # moulded board with double hat-and-coat hooks on screwed plates
    m = Mesh(); rb(m, (0, -w/2, 0), (.016, w/2, .10), wood, .004); [m.box((.014, -w/2+.006, z), (.0185, w/2-.006, z+.005), wood) for z in (.008, .087)]; n = max(2, int(w/.2)); B = 'brass'
    for y in lin(-w/2+.1, w/2-.1, n):
        g = Mesh(); a = lin(0, 2*PI, 25); g.grid([[(x, -.0135*k*np.sin(t), .032*k*np.cos(t)) for t in a] for k, x in ((1, 0), (1, .0025), (.88, .0040), (0, .0042))], B, closed=True); [screw(g, (.0040, 0, z), UP, .0038, B) for z in (-.022, .022)]
        for P, R in (([(.004, 0, .004), (.022, 0, .002), (.046, 0, .012), (.060, 0, .034), (.064, 0, .050)], [.0066, .0052, .0044, .0042, .0044]), ([(.004, 0, -.006), (.018, 0, -.020), (.032, 0, -.026), (.042, 0, -.016), (.044, 0, -.006)], [.0062, .0050, .0044, .0042, .0044])): g.tube(P, R, B, 10); g.lathe([(0, -.0068), (.0052, -.0045), (.0070, 0), (.0052, .0045), (0, .0068)], B, P[-1], 12)
        m.add(g, None, (.016, y, .050))
    return m
def hose():                                                            # mahogany case, glazed door on brass hinges, canvas hose on its reel, branch pipe and valve
    m = Mesh(); W = 'mahogany'; w, h, d = .36, .80, .185
    for a, b in (((0, -w, 0), (d, -w+.022, h)), ((0, w-.022, 0), (d, w, h)), ((0, -w, 0), (d, w, .022)), ((0, -w, h-.022), (d, w, h)), ((0, -w, 0), (.010, w, h))): rb(m, a, b, W, .002)
    rb(m, (0, -w-.012, h), (d+.030, w+.012, h+.014), W, .004); rb(m, (0, -w-.006, h+.014), (d+.018, w+.006, h+.026), W, .004); f = .050; x0, x1 = d+.001, d+.022
    for a, b in (((x0, -w+.004, .004), (x1, -w+.004+f, h-.004)), ((x0, w-.004-f, .004), (x1, w-.004, h-.004)), ((x0, -w+.004+f, .004), (x1, w-.004-f, .004+f+.02)), ((x0, -w+.004+f, h-.004-f), (x1, w-.004-f, h-.004))): rb(m, a, b, W, .003)
    Y, z0, z1 = w-.004-f, .024+f, h-.004-f; [m.tube([(x1-.002, y0, za), (x1-.002, y1, zb)], .0045, 'gilt', 6) for y0, y1, za, zb in ((-Y, Y, z0, z0), (-Y, Y, z1, z1), (-Y, -Y, z0, z1), (Y, Y, z0, z1))]
    [(m.cyl((x1, -w+.004, z-.035), (x1, -w+.004, z+.035), .006, 'brass', 10), rb(m, (x1-.001, -w+.006, z-.030), (x1+.002, -w+.040, z+.030), 'brass', .0006)) for z in (.14, h-.14)]; m.add(M1(lambda k: (sl(k, [(.021, 0), (.021, .0025), (.010, .005), (.008, .018), (.017, .026), (.015, .038), (0, .042)], 'brass', n=24, k=20))), UP, (x1, w-.030, h*.5))
    c = A([.095, -.045, .400]); [m.add(M1(lambda k: sl(k, [(.030, 0), (.110, 0), (.114, .002), (.110, .004), (.030, .004)], 'enamel_red', n=36, k=12)), UP, (x, c[1], c[2])) for x in (.040, .146)]; m.cyl((.010, c[1], c[2]), (.160, c[1], c[2]), .014, 'brass', 14)
    for j, x in enumerate((.066, .095, .124)):                         # flat canvas hose: layers slightly out of round
        for i in range(5): r = .058+.026*i; m.tube([(x+.002*np.sin(3*t+i), c[1]+(r+.004*np.sin(2*t+j+i))*np.cos(t), c[2]+(r+.004*np.cos(3*t+i))*np.sin(t)) for t in lin(0, 2*PI, 31)[:-1]], .0125, 'canvas', 8, closed=True)
    m.tube([(.095, c[1]+.168, c[2]), (.095, c[1]+.180, c[2]-.12), (.095, .160, .165), (.095, .205, .115)], .013, 'canvas', 9)
    g = Mesh(); sl(g, [(.020, 0), (.024, .004), (.024, .040), (.018, .048), (.021, .054), (.019, .062), (.017, .20), (.013, .36), (.016, .366), (.016, .376), (.011, .380), (.009, .376)], 'brass', n=24, k=36); [ringt(g, (0, 0, z), .0245, .0018, 'brass', 25, 2) for z in (.012, .030)]; m.add(g, rotx(.12), (.110, .262, .105)); [rb(m, (.010, .225, z), (.112, .238, z+.02), W, .002) for z in (.20, .40)]
    sl(m, [(.030, 0), (.034, .006), (.030, .050), (.018, .058), (.018, .078)], 'brass', (.070, -.250, .034), 24, 20); m.cyl((.070, -.250, .110), (.070, -.250, .140), .006, 'brass', 8); ringt(m, (.070, -.250, .142), .036, .005, 'enamel_red', 25, 2); [m.cyl((.070, -.250, .142), (.070+.034*np.cos(t), -.250+.034*np.sin(t), .142), .0035, 'enamel_red', 6) for t in (0, PI/2, PI, 3*PI/2)]
    rb(m, (x1-.001, -.115, h-.047), (x1+.0015, .115, h-.012), 'enamel_red', .0008); return m
def fire_buckets():                                                    # three red pails on a bracket board, white lettering bands
    m = Mesh(); rb(m, (0, -.62, .060), (.022, .62, .135), 'pine', .004); rb(m, (0, -.60, -.150), (.018, .60, -.095), 'pine', .004)
    for y in (-.42, 0, .42):
        c = (.172, y, 0); sl(m, [(0, -.196), (.086, -.196), (.090, -.202), (.093, -.200), (.093, -.190), (.108, -.09), (.126, .036), (.131, .038), (.132, .044), (.128, .047), (.121, .040), (.103, -.09), (.088, -.182), (0, -.184)], 'enamel_red', c, 34, 40); m.lathe([(.1105, -.085), (.1172, -.035)], 'paint_white', c, 34); a = lin(0, 2*PI, 30); m.disc((.172, y, .004), .117, 'pool_water', 26)
        for s in (-1, 1): g = Mesh(); rb(g, (-.016, 0, -.014), (.016, .003, .020), 'iron', .001); m.add(g if s > 0 else g, rotz(0 if s > 0 else PI), (.172, y+s*.124, .022)); m.cyl((.172, y+s*.122, .030), (.172, y+s*.136, .030), .004, 'iron', 8)
        m.tube([(.172-.150*np.sin(t)*.92, y+.132*np.cos(t), .030+.138*np.sin(t)*.62) for t in lin(0, PI, 17)], .0036, 'iron', 7); m.tube([(.020, y, .098), (.034, y, .100), (.044, y, .108), (.044, y, .122)], .0050, 'iron', 8)
    return m
def notice(k=0):                                                       # framed cork board with pinned sheets
    m = Mesh(); P = [(0, .000), (0, .022), (.006, .029), (.014, .029), (.022, .021), (.028, .020), (.034, .010)]; w, h = .70, .55
    border(m, w, h, P, 'oak'); m.quads([[(.010, w/2-.03, .03), (.010, -w/2+.03, .03), (.010, -w/2+.03, h-.03), (.010, w/2-.03, h-.03)]], 'cork'); q = r_(4+k)
    S = (('notice1', .155, -.215, .385), ('notice2', .155, -.215, .185), ('menu3', .150, .010, .300), ('news', .165, .220, .300), ('postcard', .110, .010, .110)) if k == 0 else (('notice2', .155, .220, .375), ('calendar', .150, .220, .190), ('notice1', .155, .020, .380), ('telegram2', .190, .020, .235), ('log', .150, -.200, .290), ('envelope', .110, .020, .110))
    for nme, sw, y, z in S:
        a = q.uniform(-.04, .04); sheet(m, nme, sw, rotx(a)@UP, (.0125, y, z), curl=.006, bow=.001, n=7); hh = sw*aspect(nme)/2-.008
        for s in ((0,) if q.random() < .5 else (-1, 1)): m.add(M1(lambda g: g.lathe([(.0052, 0), (.0048, .0016), (.002, .003), (0, .0034)], 'brass', n=10)), UP, (.0142, y+s*(sw/2-.010)-hh*np.sin(a), z+hh))
    return m
def wall_clock():                                                      # brass bezel in a turned mahogany case
    m = Mesh(); m.add(M1(lambda g: sl(g, [(.200, 0), (.208, .006), (.209, .018), (.202, .030), (.192, .034), (.186, .046), (.178, .050), (.170, .050)], 'mahogany', n=72, k=36)), UP)
    m.add(M1(lambda g: sl(g, [(.176, .049), (.176, .056), (.170, .061), (.163, .060), (.158, .050), (.155, .044)], 'brass', n=64, k=24)), UP); clock_dial(m, (.0475, 0, 0), .1600); return m
# ---- chairs, casks and pails
def wicker(sd=0):                                                      # Dryad armchair: rolled rim, close weave below an open lattice, skirt with arched openings, loose cushion
    m = Mesh(); W = 'wicker'; na = 97; T = lin(-2.42, 2.42, na); base = PI                # angle 0 = back (-x), arms at the ends
    rx, ry = .315, .335; top = lambda t: .955-.315*np.clip((abs(t)-.55)/1.25, 0, 1)**1.4*1.0-.05*np.clip((abs(t)-1.8)/.62, 0, 1); lean = lambda z, t: 1+.10*np.clip((z-.40)/.55, 0, 1)*(1+.4*np.cos(t))
    at = lambda t, z, o=0.: (-(rx+o)*lean(z, t)*np.cos(t)-.012, (ry+o)*lean(z, t)*np.sin(t), z); H = lin(0, 1, 15)
    zl = lambda t: .40+(top(t)-.40)*.66; low = [[at(t, .30+(zl(t)-.30)*u, .003*np.sin(38*t+9*u)) for t in T] for u in H]; m.grid(low, W); m.grid([[at(t, .30+(zl(t)-.30)*u, -.012) for t in T] for u in H], W, flip=True); [m.grid([[at(T[i], .30+(zl(T[i])-.30)*u, o) for o in (-.012, .003)] for u in H], W, flip=f) for i, f in ((0, True), (-1, False))]
    n = 30                                                             # lattice between weave and rim
    for k in range(n+1):
        t0 = -2.42+4.84*k/n
        for d in (-1, 1):
            t1 = t0+d*4.84/n*1.6
            if abs(t1) <= 2.43: m.tube([at(t0+(t1-t0)*u, zl(t0+(t1-t0)*u)-.004+(top(t0+(t1-t0)*u)-zl(t0+(t1-t0)*u))*u, -.004+.004*d) for u in (0, .5, 1)], .0042, W, 6)
    S = lin(-2.42, 2.42, 60); m.tube([at(t, zl(t), -.004) for t in S], .0085, W, 8); rim = [at(t, top(t), .004) for t in S]; m.tube(rim, .0175, W, 10)
    for ph in (0, PI): m.tube([A(at(t, top(t), .004+.0165*np.cos(26*t+ph)))+[0, 0, .0165*np.sin(26*t+ph)] for t in lin(-2.42, 2.42, 230)], .0052, W, 5)      # braid wound round the rim
    for s in (-1, 1): e = A(at(s*2.42, top(2.42), .004)); m.tube([e, e+[.030, -s*.006, -.030], (e[0]+.026, e[1]-s*.004, .55), (e[0]+.018, e[1], .40), (e[0]+.010, e[1], .20), (e[0]+.012, e[1]+s*.004, .012)], .0165, W, 9)
    a = lin(0, 2*PI, 65); ov = lambda t, r, z: (.012+rx*r*np.cos(t), ry*r*np.sin(t), z); sq = lambda t: 1+.06*np.cos(4*t+PI); m.grid([[ov(t, r*sq(t), z) for t in a] for r, z in ((0, .385), (.90, .385), (1.0, .375), (1.01, .33), (.98, .295))], W, closed=True, flip=True); m.grid([[ov(t, r*sq(t), .30) for t in a] for r in (0, .98)], W, closed=True); m.tube([ov(t, 1.01*sq(t), .380) for t in a[:-1]], .013, W, 8, closed=True); m.tube([ov(t, 1.01*sq(t), .297) for t in a[:-1]], .010, W, 7, closed=True); m.tube([ov(t, 1.04*sq(t), .018) for t in a[:-1]], .0135, W, 8, closed=True)
    for k in range(8):                                                 # skirt: posts and wrapped arches
        t = PI/8+k*PI/4; m.tube([ov(t, 1.0*sq(t), .30), ov(t, 1.03*sq(t), .006)], .0125, W, 8); u = lin(0, 1, 11); m.tube([ov(t+PI/4*v, 1.015*sq(t+PI/4*v), .075+.200*np.sin(PI*v)**.6) for v in u], .0062, W, 6)
        for j in range(1, 6): v = j/6; tt = t+PI/4*v; m.tube([ov(tt, 1.0*sq(tt), .295), ov(tt, 1.013*sq(tt), .080+.195*np.sin(PI*v)**.6)], .0032, W, 5)
    C = Mesh(); g = lin(-1, 1, 25); f = lambda u, v, s: (.022+.262*u*(1-.05*v*v), .272*v*(1-.05*u*u), .415+s*(.046*((1-u**4)*(1-v**4))**.5+.004*np.cos(3*u)*np.cos(3*v))); [C.grid([[f(u, v, s) for v in g] for u in g], ('curtain_green', 'curtain_red')[sd], flip=s < 0) for s in (1, -1)]
    sq_ = [(-1, v) for v in g]+[(u, 1) for u in g]+[(1, -v) for v in g]+[(-u, -1) for u in g]; C.tube([f(u, v, 0) for u, v in sq_], .0050, 'linen', 6, closed=True); m.add(C); return m
def barrel():                                                          # oak cask: single staves, riveted hoops, heads set into the croze
    m = Mesh(); q = r_(6); h = .86; n = 22; R = lambda z: .334-.080*(2*z/h-1)**2; Z = lin(0, h, 11)
    for k in range(n): a0, a1 = 2*PI*k/n+.004, 2*PI*(k+1)/n-.004; o = q.uniform(-.0015, .0015); s = lin(a0, a1, 4); u0 = q.uniform(0, 1); m.grid([[((R(z)+o-(.0025 if j in (0, 3) else 0))*np.cos(t), (R(z)+o-(.0025 if j in (0, 3) else 0))*np.sin(t), z) for j, t in enumerate(s)] for z in Z], 'oak', U=[[(z*.9+u0, .1*j/3+.13*k) for j in range(4)] for z in Z])
    m.lathe([(R(.01)-.004, .002), (R(.01)-.004, h-.002)], 'black', n=30)
    for z, s in ((0, -1), (h, 1)):
        m.lathe([(R(0)-.024, z-s*.030), (R(0)-.022, z), (R(0)-.001, z)][::s], 'oak', n=44)
        for k in range(6): r = R(0)-.022; x0, x1 = -r+2*r*k/6+.0012, -r+2*r*(k+1)/6-.0012; X = lin(x0, x1, 6); Y = np.sqrt(np.maximum(r*r-X*X, 0)); G = [[(x, -y, z-s*.028) for x, y in zip(X, Y)], [(x, y, z-s*.028) for x, y in zip(X, Y)]]; m.grid(G, 'oak', flip=s > 0, U=[[(y0*.9+.3*k, .14*k+x) for x, y0 in zip(X, yy)] for yy in (-Y, Y)])
        g = Mesh(); s > 0 and (rb(g, (-R(0)+.04, -.035, z-.028), (R(0)-.04, .035, z-.012), 'oak', .003), m.add(g, rotz(PI/2)))
    for z, w in ((.022, .036), (.112, .034), (.255, .034), (h-.255, .034), (h-.112, .034), (h-.022, .036)): m.lathe([(R(z-w/2)+.0005, z-w/2), (R(z-w/2)+.0038, z-w/2), (R(z+w/2)+.0038, z+w/2), (R(z+w/2)+.0005, z+w/2)], 'iron', n=44); b = q.uniform(0, 6); [m.add(M1(lambda g: g.lathe([(.006, 0), (.004, .003), (0, .0038)], 'iron', n=8)), rotz(b+d)@UP, ((R(z)+.0034)*np.cos(b+d), (R(z)+.0034)*np.sin(b+d), z)) for d in (0, .055)]
    m.add(M1(lambda g: g.lathe([(.024, 0), (.021, .008), (0, .009)], 'oak', n=16)), UP, (R(h/2), 0, h/2)); return m
def pail(m, mat, h=.27, r0=.098, r1=.140, wire='iron'):               # riveted pail with swaged rings and bail
    sl(m, [(0, .012), (r0-.003, .012), (r0, 0), (r0+.003, 0), (r0+.004, .014), (r0+.012, h*.30), (r1-.004, h-.010), (r1, h-.008), (r1+.0035, h-.003), (r1, h+.0005), (r1-.004, h-.006), (r0+.009, h*.30), (r0-.001, .016), (0, .0155)], mat, n=40, k=46); Rz = lambda z: r0+.004+(r1-r0-.008)*(z/h); [ringt(m, (0, 0, z), Rz(z)+.0005, .0022, mat, 41, 2) for z in (h*.22, h*.72)]; rb(m, (-.007, Rz(0)-.004, .015), (.007, Rz(0)-.001, .02), mat, .0005)
    for s in (-1, 1): g = Mesh(); rb(g, (-.020, 0, -.028), (.020, .003, .012), mat, .001); ringt(g, (0, .0035, .013), .008, .0028, wire, 17, 1); [g.lathe([(0, -.002), (.0035, 0), (0, .002)], wire, (x, .003, -.014), 7) for x in (-.012, .012)]; m.add(g, rotz(0 if s > 0 else PI), (0, s*(r1-.004), h-.018))
def bucket():
    m = Mesh(); pail(m, 'galvan'); t = lin(0, PI, 19); a = .62; P = [(.150*np.sin(v)*np.cos(a), .143*np.cos(v), .266+.150*np.sin(v)*np.sin(a)) for v in t]; m.tube(P, .0030, 'iron', 7); m.tube(P[7:12], .0095, 'oak', 9); return m
def shovel():                                                          # stoker's shovel: pressed blade with turned-up sides, strapped ash shaft, D grip
    m = Mesh(); u, v = lin(0, 1, 15), lin(-1, 1, 15); f = lambda s, t: (t*(.118+.022*s-.045*max(0, s-.86)/.14*abs(t)**3), .345+.375*s, .012+.030*abs(t)**4*(1-.35*s)+.016*np.exp(-((s)/.10)**2)*(1-t*t)); G = [[f(s, t) for t in v] for s in u]; m.grid(G, 'steel', flip=True); m.grid(A(G)-[0, 0, .0025], 'steel_dark'); E = [G[0][j] for j in range(15)]+[G[i][-1] for i in range(1, 15)]+[G[-1][j] for j in range(13, -1, -1)]+[G[i][0] for i in range(13, 0, -1)]; m.tube([(x, y, z-.0012) for x, y, z in E], .0016, 'steel', 5, closed=True)
    m.tube([(0, .47, .016), (0, .38, .026), (0, .30, .038), (0, .16, .042)], [.004, .013, .0185, .0170], 'steel_dark', 12); m.tube([(0, .34, .034), (0, .10, .042), (0, -.20, .037), (0, -.52, .030)], [.0150, .0160, .0160, .0150], 'oak', 12); [m.lathe([(0, -.0185), (.004, -.0180), (.004, .0180), (0, .0185)], 'iron', (0, y, .041), 8) for y in (.19, .26)]
    m.cyl((-.052, -.632, .028), (.052, -.632, .028), .0140, 'oak', 14); [m.tube([(s*.010, -.515, .030), (s*.044, -.560, .029), (s*.052, -.640, .028)], [.0100, .0085, .0095], 'steel_dark', 9) for s in (-1, 1)]; return m
def broom():
    m = Mesh(); L = 1.44; p = lambda z: (-.265+.262*(1-z/L)-.0, 0, z); m.tube([p(.10), p(L-.03), p(L-.008)], [.0125, .0125, .006], 'pine', 12); a = np.arctan(.262/L); g = Mesh(); rb(g, (-.030, -.150, .080), (.030, .150, .118), 'pine', .008); q = r_(3)
    for i in range(9):
        for j in range(30): x, y = -.022+.0055*i, -.142+.0098*j; g.tube([(x, y, .082), (x*1.35+q.uniform(-.004, .004), y*1.08+q.uniform(-.004, .004), q.uniform(-.001, .006)+.004)], [.0026, .0018], 'rope', 4)
    g.lathe([(.020, .112), (.018, .150), (.0135, .160)], 'pine', n=14); m.add(g, None, (p(.10)[0], 0, 0)); return m
def basket(fill=None, sd=0):                                           # stakes and weavers, plaited border, bound handle; loaves, apples or greens
    m = Mesh(); W = 'wicker'; n = 28; h = .245; E = lambda r, a, z: (r*1.18*np.cos(a), r*.86*np.sin(a), z); R = lambda z: .165+.060*(z/h)**.8; a = lin(0, 2*PI, n*4+1); rows = 16
    for k in range(rows): z = .010+(h-.016)*k/(rows-1); s = (-1)**k; m.tube([E(R(z)+s*.0042*np.cos(n/2*v), v, z) for v in a[:-1]], .0082, W, 5, closed=True)
    [m.tube([E(R(z)+.001, v, z) for z in (.004, h*.5, h-.004)], .0045, W, 5) for v in lin(0, 2*PI, n+1)[:-1]]; m.grid([[E(r, v, z) for v in lin(0, 2*PI, 49)] for r, z in ((0, .004), (.166, .004))], W, closed=True, flip=True); m.grid([[E(r, v, .010) for v in lin(0, 2*PI, 49)] for r in (.166, 0)], W, closed=True, flip=True)
    [m.tube([E(R(h)+.0075*np.cos(24*v+p), v, h+.0085*np.sin(24*v+p)) for v in lin(0, 2*PI, 200)[:-1]], .0062, W, 6, closed=True) for p in (0, 2*PI/3, 4*PI/3)]; H = lambda t, o=0.: (o, (R(h)*.86)*np.cos(t)*(1+.05*np.sin(t)), h-.03+.245*np.sin(t)); m.tube([H(t) for t in lin(0, PI, 25)], .0115, W, 8); [m.tube([A(H(t))+.0125*A([np.cos(34*t+p), 0, np.sin(34*t+p)]) for t in lin(.05, PI-.05, 170)], .0036, W, 5) for p in (0, PI)]
    q = r_(5+sd)
    if fill == 'food':                                                 # rolls and two long loaves under a cloth's edge
        for k in range(15): u = np.sqrt(q.random())*.135; v = q.uniform(0, 2*PI); g = Mesh(); sl(g, [(0, 0), (.026, .004), (.036, .016), (.030, .032), (.012, .041), (0, .042)], 'crust', n=16, k=12); m.add(g, rotz(q.uniform(0, 6))@np.diag([1.25, .9, 1.]), (u*1.18*np.cos(v), u*.86*np.sin(v), .165+.050*(1-u/.135)*q.uniform(.5, 1)))
        [m.tube([(-.21*np.cos(b)+.02*k, -.21*np.sin(b)+.05*k, .200+.03*k), (-.10*np.cos(b)+.02*k, -.10*np.sin(b)+.05*k, .222), (.08*np.cos(b)+.02*k, .08*np.sin(b)+.05*k, .238), (.215*np.cos(b)+.02*k, .215*np.sin(b)+.05*k, .262)], [.010, .031, .033, .011], 'crust', 12) for k, b in ((-1, .35), (1, .15))]
    elif fill == 'veg':                                                # cabbages with crinkled leaves, potatoes, onions
        for k, (x, y, r) in enumerate(((-.105, .045, .078), (.080, -.060, .084), (.045, .095, .064))):
            f0 = q.uniform(0, 6, 9); W = lin(0, 2*PI, 121); H = lin(0, PI, 60); B = np.zeros((60, 121)); hh, ww = np.meshgrid(H, W, indexing='ij'); dirs = [(2.4*j+k, .55+.24*j) for j in range(7)]
            for j, (a0, th) in enumerate(dirs):                        # leaves wrapped one over another: each raises everything on its side of a wavy edge
                n0 = A([np.sin(th)*np.cos(a0), np.sin(th)*np.sin(a0), np.cos(th)]); c_ = np.sin(hh)*np.cos(ww)*n0[0]+np.sin(hh)*np.sin(ww)*n0[1]+np.cos(PI-hh)*n0[2]; an = np.arctan2(np.sin(ww-a0), np.cos(ww-a0)+1e-6); e = c_-.10-.05*np.sin(7*an+f0[j])-.03*np.sin(17*an); B += .016/(1+np.exp(-e/.012))+.010*np.exp(-(e/.05)**2)*(e > 0)
            B += .006*np.abs(np.sin(9*ww+3*np.sin(4*hh+f0[7])))**.4*np.sin(hh)-.004*np.sin(23*ww+9*hh)*np.sin(17*hh); RR = r*(.86+B); m.grid(np.stack([x+RR*np.sin(hh)*np.cos(ww), y+RR*np.sin(hh)*np.sin(ww), .165+r*.45-RR*.94*np.cos(hh)], -1), 'cabbage', closed=True)
        for k in range(16): a = q.uniform(0, 2*PI); d = np.sqrt(q.random())*.17; r = q.uniform(.026, .036); g = Mesh(); f = q.uniform(0, 6, 3); g.grid([[(r*1.25*(1+.06*np.sin(2*b+f[0]))*np.sin(h_)*np.cos(b), r*(1+.05*np.sin(3*b+f[1]))*np.sin(h_)*np.sin(b), -r*.92*np.cos(h_)) for b in lin(0, 2*PI, 17)] for h_ in lin(0, PI, 10)], ('crust', 'kraft')[k % 3 > 0], closed=True); m.add(g, rotz(q.uniform(0, 6)), (d*1.18*np.cos(a), d*.86*np.sin(a), .155+q.uniform(0, .03)))
    return m
def tea_chest():                                                       # plywood chest with tinned edges, nailed, stencilled labels, torn matting
    m = Mesh(); h = .50; b = .24; rb(m, (-b, -b, 0), (b, b, h), 'pine', .003); q = r_(3); S = 'galvan'
    for ax in range(3):
        for s in (-1, 1):
            for t in (-1, 1):
                L = [(-b, b), (-b, b), (0, h)]; o = [k for k in range(3) if k != ax]; lo, hi = np.zeros(3), np.zeros(3); lo[ax], hi[ax] = L[ax]
                for k, sg in zip(o, (s, t)): e = L[k][1] if sg > 0 else L[k][0]; lo[k], hi[k] = sorted((e+sg*.0022, e-sg*.030))
                m2 = Mesh(); m2.box(tuple(lo), tuple(hi), S); m.add(m2)
                for u in np.arange(L[ax][0]+.03, L[ax][1]-.02, .062):
                    for k, sg in zip(o, (s, t)): j = o[1-o.index(k)]; sj = t if k == o[0] else s; c = np.zeros(3); c[ax] = u+q.uniform(-.004, .004); c[k] = (L[k][1] if sg > 0 else L[k][0])+sg*.0022; c[j] = (L[j][1] if sj > 0 else L[j][0])-sj*.015; n = np.zeros(3); n[k] = sg; M = UP if k == 0 and sg > 0 else roty(-PI/2) if k == 0 else rotx(-PI/2*sg) if k == 1 else np.eye(3) if sg > 0 else rotx(PI); m.add(M1(lambda g: g.lathe([(.0042, 0), (.0028, .0014), (0, .0018)], 'steel', n=6)), M, tuple(c))
    for c, n in (((0, b, .25), (0, 1, 0)), ((b, 0, .25), (1, 0, 0)), ((-b, 0, .25), (-1, 0, 0)), ((0, -b, .25), (0, -1, 0))): LB.stick(m, c, n, .37, 'tea', turn=q.uniform(-.02, .02), eps=.0012)
    return m
def spittoon():
    m = Mesh(); sl(m, [(0, .004), (.074, .004), (.080, 0), (.088, 0), (.090, .006), (.106, .030), (.116, .058), (.104, .088), (.074, .106), (.064, .118), (.074, .134), (.104, .156), (.128, .170), (.130, .174), (.126, .175), (.100, .162), (.068, .140), (.057, .120), (.066, .103), (.095, .086), (.106, .058), (.080, .014), (0, .012)], 'brass', n=52, k=70); [ringt(m, (0, 0, z), r, .0018, 'brass', 49, 2) for z, r in ((.052, .1158), (.064, .1158))]; return m
def lantern():                                                         # oil lamp of the ship's stores: ribbed globe in a guard, vented chimney, bail
    m = Mesh(); B = 'brass'; sl(m, [(0, .003), (.074, .003), (.078, 0), (.082, 0), (.083, .006), (.080, .012), (.079, .050), (.074, .060), (.050, .066), (.046, .070), (.046, .082), (.060, .088), (.062, .094), (.040, .096)], B, n=40, k=50); m.add(M1(lambda g: sl(g, [(.012, 0), (.012, .010), (.009, .014), (0, .015)], B, n=14, k=10)), rotz(.8)@roty(.5), (.052*np.cos(.8), .052*np.sin(.8), .060)); m.cyl((-.046, 0, .076), (-.084, 0, .076), .0022, B, 6); m.add(M1(lambda g: g.lathe([(0, 0), (.010, 0), (.010, .003), (0, .003)], B, n=16)), roty(-PI/2), (-.082, 0, .076))
    sl(m, [(.044, .094), (.058, .116), (.0635, .150), (.058, .186), (.044, .208)], 'lamp_dim', k=30, ribs=(1, 0)); [ringt(m, (0, 0, z), r, .0016, B, 41, 2) for z, r in ((.120, .068), (.150, .0725), (.180, .068))]
    for a in np.arange(6)*PI/3+.3: c, s = cs(a); m.tube([(.060*c, .060*s, .092), (.070*c, .070*s, .120), (.0745*c, .0745*s, .150), (.070*c, .070*s, .182), (.056*c, .056*s, .212)], .0018, B, 6)
    sl(m, [(.044, .206), (.060, .210), (.062, .216), (.046, .222), (.042, .240), (.056, .246), (.057, .250), (.040, .256), (.036, .268), (.044, .274), (.030, .290), (.010, .300), (0, .301)], B, n=36, k=46); [m.box((.0405*np.cos(a)-.002, .0405*np.sin(a)-.002, .226), (.0405*np.cos(a)+.002, .0405*np.sin(a)+.002, .238), 'black') for a in np.arange(14)*PI/7]
    m.tube([(0, .062*np.cos(t)+.0, .214+.155*np.sin(t)) for t in lin(0, PI, 23)], .0024, B, 7); m.cyl((0, -.018, .3685), (0, .018, .3685), .0062, 'oak', 10); return m
# ---- hats
def crown(m, prof, mat, ax=.99, ay=.80, n=57, brimcurl=0.):      # hat body from (r, z), oval, brim curling up at the sides
    from scipy.interpolate import PchipInterpolator as pc; L = lin(0, 1, len(prof)); t = lin(0, 1, 44); R, Z = pc(L, [p[0] for p in prof])(t), pc(L, [p[1] for p in prof])(t); a = lin(0, 2*PI, n); r1 = max(R)
    P = [[(r*ax*np.cos(v), r*ay*np.sin(v), z+brimcurl*np.sin(v)**2*np.clip((r-.090)/(r1-.090), 0, 1)**1.5) for v in a] for r, z in zip(R, Z)]
    m.grid(P, mat, closed=True)
def bowler():
    m = Mesh(); crown(m, [(.094, .003), (.128, .000), (.150, .0065), (.155, .014), (.152, .0165), (.146, .013), (.126, .0065), (.102, .0085), (.0965, .016), (.0980, .050), (.0930, .084), (.074, .108), (.040, .1205), (0, .123)], 'felt', brimcurl=.020); a = lin(0, 2*PI, 49); m.tube([(.1545*.99*np.cos(v), .1545*.80*np.sin(v), .0140+.0200*np.sin(v)**2*np.clip((.1545-.09)/.065, 0, 1)**1.5) for v in a[:-1]], .0022, 'black', 6, closed=True)
    m.grid([[(r*.99*np.cos(v), r*.80*np.sin(v), z) for v in a] for r, z in ((.0985, .012), (.1002, .014), (.1006, .034), (.0992, .036))], 'black', closed=True); g = Mesh(); [g.add(M1(lambda k: k.grid([[(x, .0815+.0030*(1-(2*w-1)**2), z+.013+.022*w) for x in lin(s*.002, s*.024, 5)] for w in lin(0, 1, 6)], 'black', flip=s < 0))) for s, z in ((-1, 0), (1, 0))]; rb(g, (-.0035, .0800, .013), (.0035, .0862, .035), 'black', .001); m.add(g); m.grid([[(r*.99*np.cos(v), r*.80*np.sin(v), z) for v in a] for r, z in ((.094, .003), (0, .004))], 'black', closed=True); return m
def topper():
    m = Mesh(); crown(m, [(.094, .003), (.128, .000), (.150, .0065), (.156, .014), (.153, .0165), (.146, .013), (.126, .0065), (.102, .0085), (.0965, .016), (.0935, .060), (.0955, .110), (.1010, .146), (.1000, .1500), (.050, .1515), (0, .1515)], 'black', brimcurl=.026); a = lin(0, 2*PI, 49); m.tube([(.155*.99*np.cos(v), .155*.80*np.sin(v), .0142+.0258*np.sin(v)**2) for v in a[:-1]], .0020, 'black', 6, closed=True); m.grid([[(r*.99*np.cos(v), r*.80*np.sin(v), z) for v in a] for r, z in ((.0988, .012), (.1000, .014), (.0982, .046), (.0960, .048))], 'felt', closed=True); m.grid([[(r*.99*np.cos(v), r*.80*np.sin(v), z) for v in a] for r, z in ((.094, .003), (0, .004))], 'black', closed=True); return m
def boater():                                                          # sewn straw, striped ribbon with bow
    m = Mesh(); a = lin(0, 2*PI, 65); E = lambda r, v, z: (r*.99*np.cos(v), r*.82*np.sin(v), z)
    P = [(.094, .0025), (.157, .0025), (.1590, .0045), (.157, .0072), (.100, .0075), (.0960, .0095), (.0950, .078), (.0915, .0835), (0, .0855)]; from scipy.interpolate import interp1d; s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(A(P), axis=0).T))]); t = lin(0, s[-1], 120); R, Z = np.interp(t, s, [p[0] for p in P]), np.interp(t, s, [p[1] for p in P]); w = .0007*np.abs(np.sin(PI*t/.0055)); m.grid([[E(r+(o if .010 < z < .080 else 0), v, z+(o if not .010 < z < .080 else 0)) for v in a] for r, z, o in zip(R, Z, w)], 'wicker', closed=True)
    for z0, z1, c in ((.012, .020, 'enamel_blue'), (.020, .026, 'linen'), (.026, .034, 'velvet_red'), (.034, .040, 'linen'), (.040, .048, 'enamel_blue')): m.grid([[E(.0972, v, z) for v in a] for z in (z0, z1)], c, closed=True)
    m.grid([[E(r, v, z) for v in a] for r, z in ((.0950, .012), (.0972, .012))], 'enamel_blue', closed=True); m.grid([[E(r, v, z) for v in a] for r, z in ((.0972, .048), (.0950, .048))], 'enamel_blue', closed=True)
    for s_ in (-1, 1): m.grid([[(s_*(.002+.030*u), .0800-.0026*u+.0045*np.sin(PI*min(1, u*1.1))*(1-(2*w-1)**2), .014+.032*w*(1-.0*u)) for u in lin(0, 1, 7)] for w in lin(0, 1, 6)], 'enamel_blue', flip=s_ < 0)
    rb(m, (-.004, .0790, .014), (.004, .0860, .046), 'linen', .001); m.grid([[E(r, v, z) for v in a] for r, z in ((.094, .0025), (0, .003))], 'linen', closed=True); return m
def cap(mat='wool_grey'):                                              # tweed cap: full crown of eight panels drawn forward over the peak, button
    m = Mesh(); a = lin(0, 2*PI, 65); h = lin(0, 1, 18); r = lambda u: np.interp(u, (0, .10, .28, .50, .75, .92, 1), (.084, .090, .1130, .1150, .080, .028, 0)); z = lambda u: np.interp(u, (0, .10, .28, .50, .75, .92, 1), (.004, .026, .038, .055, .071, .0765, .0775))
    from scipy.ndimage import gaussian_filter1d as gf; uu = lin(0, 1, 40); R, Z = gf(r(uu), 1.2, mode='nearest'), gf(z(uu), 1.2, mode='nearest'); R[-1] = 0
    m.grid([[((q*(1.06-.012*abs(np.sin(4*v))**.3*np.sin(PI*u))+.018*np.sin(PI*u)*max(0, np.cos(v)))*np.cos(v)+.012*u*(1-u)*2, q*.94*np.sin(v)*(1-.012*abs(np.sin(4*v))**.3), zz-.034*np.sin(PI*u)*max(0, np.cos(v))**2+.003*np.sin(5*v+4*u)*np.sin(PI*u)) for v in a] for u, q, zz in zip(uu, R, Z)], mat, closed=True)
    m.lathe([(.007, 0), (.006, .003), (0, .0042)], mat, (.0005, 0, .0765), 12); t = lin(-1.02, 1.02, 21); s = lin(0, 1, 8); pk = lambda u, v: ((.086+.062*u*np.cos(v)**.6)*np.cos(v)+.002, (.086+.030*u)*.96*np.sin(v), .018-.013*u*np.cos(v)-.004*u*u); T = [[pk(u, v) for v in t] for u in s]; m.grid(T, mat, flip=True); m.grid(A(T)-[0, 0, .004], mat); m.tube([(x, y, z_-.002) for x, y, z_ in T[-1]], .0024, mat, 7); [m.tube([(x, y, z_+.0004) for x, y, z_ in T[k]], .0007, mat, 4) for k in (3, 5)]
    m.grid([[(q*1.06*np.cos(v), q*.94*np.sin(v), z_) for v in a] for q, z_ in ((.084, .004), (.080, .012), (0, .013))], 'wool_black', closed=True); return m
LIB = dict(wine=(wine, .16, .0001, (.08, .08), 1), wine2=(F(wine, 'hock'), .15, .0001, (.08, .08), 1), wine3=(F(wine, 'coupe'), .15, .0001, (.082, .082), 1), glasses=(glasses, 1.1, .0006, (.24, .24), 1), glasses2=(F(glasses, 1), .5, .0002, (.2, .26), 1), glasses3=(F(glasses, 2), .6, .0003, (.2, .28), 1),
    cruet=(cruet, .6, .0004, (.13, .13), 1), jug=(jug, 2.6, .0035, (.38, .38), 1), candle=(candle, .3, .0002, (.18, .15), 1), watch=(watch, .1, .00002, (.12, .08), 1), medicine=(medicine, .4, .0003, (.14, .13), 1), sconce=(sconce, 0, 0, (.19, .38), 0), sconce1=(F(sconce, 1), 0, 0, (.19, .16), 0), hooks=(hooks, 0, 0, (.1, 1.), 0), hose=(hose, 0, 0, (.26, .76), 0),
    fire_buckets=(fire_buckets, 0, 0, (.32, 1.3), 0), notice=(notice, 0, 0, (.05, .72), 0), notice2=(F(notice, 1), 0, 0, (.05, .72), 0), wicker=(wicker, 5, .02, (.72, .74), 1), wicker2=(F(wicker, 1), 5, .02, (.72, .74), 1), barrel=(barrel, 60, .22, (.7, .7), 1), bucket=(bucket, 2.2, .0014, (.3, .3), 1), shovel=(shovel, 3, .002, (.3, 1.4), 1), broom=(broom, 0, 0, (.4, .36), 0),
    basket=(basket, 1.4, .018, (.56, .42), 1), basket_food=(F(basket, 'food'), 5, .02, (.56, .42), 1), basket_veg=(F(basket, 'veg'), 5, .02, (.56, .42), 1), tea_chest=(tea_chest, 28, .11, (.5, .5), 1), spittoon=(spittoon, 1.8, .003, (.28, .28), 1), lantern=(lantern, 1.4, .003, (.18, .18), 1), hat_bowler=(bowler, .15, .002, (.33, .28), 1), hat_top=(topper, .2, .003, (.33, .28), 1), hat_boater=(boater, .12, .002, (.33, .28), 1),
    wall_clock=(wall_clock, 0, 0, (.1, .45), 0), cap=(cap, .15, .002, (.31, .25), 1), cap2=(F(cap, 'wool_brown'), .15, .002, (.31, .25), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    import time
    for k, v in LIB.items(): t = time.time(); m = v[0](); T = m.arrays()[0]; assert np.isfinite(T).all(), k; print(f'{k:15s}{len(T):7d} tris lo {T.reshape(-1, 3).min(0).round(3)} hi {T.reshape(-1, 3).max(0).round(3)} foot {v[3]} {time.time()-t:.1f} s')
