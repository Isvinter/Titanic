"""Working gear of the open decks: cargo hatches, boat winches, fans, tanks and pipes on the roofs, ropes, tubs, spars. Origin on the deck; long pieces run along x unless said otherwise."""
import numpy as np
from meshlib import *
from props import rb
from smalls import sl, M1
from fittings import ringt
from stores import board
from deckgear import rope
from service import handwheel, flange, turned
PI = np.pi; lin = np.linspace; r_ = np.random.default_rng; X = roty(PI/2); F = lambda f, *a, **k: (lambda: f(*a, **k)); W = 'hull_white'; G_ = 'steel_grey'
def hatch(l, w, h=.78, sd=1):                                          # coaming with stays, boards under a tarpaulin, battens and wedges, three locking bars, lashings
    m = Mesh(); q = r_(sd); a, b = l/2, w/2
    for s in (-1, 1): m.box((-a, min(s*b, s*(b-.02)), 0), (a, max(s*b, s*(b-.02)), h), W); m.box((min(s*a, s*(a-.02)), -b, 0), (max(s*a, s*(a-.02)), b, h), W)
    for s in (-1, 1):
        rb(m, (-a-.075, min(s*b, s*(b+.075)), h*.62), (a+.075, max(s*b, s*(b+.075)), h*.62+.016), W, .003); rb(m, (min(s*a, s*(a+.075)), -b, h*.62), (max(s*a, s*(a+.075)), b, h*.62+.016), W, .003); rb(m, (-a-.05, min(s*b, s*(b+.05)), 0), (a+.05, max(s*b, s*(b+.05)), .014), W, .003); rb(m, (min(s*a, s*(a+.05)), -b, 0), (max(s*a, s*(a+.05)), b, .014), W, .003)
        for u in np.arange(-a+.35, a-.2, .9): m.tris([[(u, s*(b), .014), (u, s*(b+.07), .014), (u, s*b, h*.60)][::k] for k in (1, -1)], W)
        for u in np.arange(-b+.35, b-.2, .9): m.tris([[(s*a, u, .014), (s*(a+.07), u, .014), (s*a, u, h*.60)][::k] for k in (1, -1)], W)
    n = int(l/.10); k = int(w/.10); X_, Y_ = lin(-a-.016, a+.016, n), lin(-b-.016, b+.016, k); Z = h+.055+.010*np.sin(X_[:, None]*2.3+1)*np.cos(Y_[None]*1.9)-.012*abs(np.sin(X_[:, None]*PI/.72))**12+.006*np.sin(7*X_[:, None]+5*Y_[None]+sd); Z[0], Z[-1], Z[:, 0], Z[:, -1] = h+.030, h+.030, h+.030, h+.030
    m.grid(np.stack([*np.broadcast_arrays(X_[:, None], Y_[None], Z)], -1), 'canvas_jute', flip=True)
    for s in (-1, 1):                                                   # skirts of the tarpaulin held by battens
        V = lin(0, 1, 6); m.grid([[(x, s*(b+.016+.010*np.sin(x*9+v*3)*v+.006*v), h+.030-v*.30) for x in X_] for v in V], 'canvas_jute', flip=s < 0); m.grid([[(s*(a+.016+.010*np.sin(y*9+v*3)*v+.006*v), y, h+.030-v*.30) for y in Y_] for v in V], 'canvas_jute', flip=s > 0)
        rb(m, (-a, min(s*(b+.020), s*(b+.036)), h-.17), (a, max(s*(b+.020), s*(b+.036)), h-.10), G_, .003); rb(m, (min(s*(a+.020), s*(a+.036)), -b, h-.17), (max(s*(a+.020), s*(a+.036)), b, h-.10), G_, .003)
        for u in np.arange(-a+.25, a-.1, .55): rb(m, (u-.05, min(s*(b+.0), s*(b+.072)), h-.185), (u+.05, max(s*b, s*(b+.072)), h-.165), W, .003); rb(m, (u-.05, min(s*(b+.060), s*(b+.074)), h-.185), (u+.05, max(s*(b+.060), s*(b+.074)), h-.07), W, .003); rb(m, (u-.10+q.uniform(-.02, .02), min(s*(b+.037), s*(b+.060)), h-.155), (u+.07, max(s*(b+.037), s*(b+.060)), h-.115), 'oak', .006)
        for u in np.arange(-b+.25, b-.1, .55): rb(m, (min(s*a, s*(a+.072)), u-.05, h-.185), (max(s*a, s*(a+.072)), u+.05, h-.165), W, .003); rb(m, (min(s*(a+.060), s*(a+.074)), u-.05, h-.185), (max(s*(a+.060), s*(a+.074)), u+.05, h-.07), W, .003); rb(m, (min(s*(a+.037), s*(a+.060)), u-.10+q.uniform(-.02, .02), h-.155), (max(s*(a+.037), s*(a+.060)), u+.07, h-.115), 'oak', .006)
    for x in lin(-a*.62, a*.62, max(2, int(l/1.6))):                     # locking bars over all
        x += q.uniform(-.02, .02); rb(m, (x-.045, -b-.055, h+.060), (x+.045, b+.055, h+.074), G_, .003); [rb(m, (x-.045, min(s*(b+.040), s*(b+.054)), h-.34), (x+.045, max(s*(b+.040), s*(b+.054)), h+.074), G_, .003) for s in (-1, 1)]; [m.cyl((x, s*(b+.05), h-.28), (x, s*(b+.10), h-.28), .014, 'steel', 8) for s in (-1, 1)]
    for s in (-1, 1): c = (s*(a+.28), b*.55*s, 0); ringt(m, (c[0], c[1], .045), .045, .009, 'iron', 25, 0); m.lathe([(0, 0), (.030, .0), (.028, .012), (0, .016)], 'iron', c, 14)
    m.col = [(-a-.07, -b-.07, 0, a+.07, b+.07, h+.07)]; return m
def boat_winch():                                                      # electric winch for the boats' falls: enclosed motor, worm case, two warping drums, controller pillar
    m = Mesh(); rb(m, (-.62, -.46, 0), (.62, .46, .07), G_, .012); [m.lathe([(.022, .07), (.022, .090), (0, .094)], 'steel', (x, y, 0), 6) for x in (-.56, 0, .56) for y in (-.40, .40)]
    m.add(M1(lambda g: sl(g, [(0, -.30), (.17, -.295), (.205, -.27), (.215, -.20), (.215, .14), (.20, .18), (.0, .185)], W, n=40, k=30)), X, (-.28, 0, .33)); [m.add(M1(lambda g: ringt(g, (0, 0, 0), .216, .010, W, 41)), X, (x, 0, .33)) for x in (-.48, -.28, -.13)]; rb(m, (-.50, -.16, .07), (-.06, .16, .18), W, .02); rb(m, (-.40, -.09, .52), (-.18, .09, .585), W, .01); ringt(m, (-.29, 0, .615), .035, .008, 'steel', 21, 0)
    rb(m, (-.05, -.24, .07), (.42, .24, .62), W, .06); rb(m, (-.03, -.25, .33), (.40, .25, .36), W, .006); [m.add(M1(lambda g: g.lathe([(.013, 0), (.011, .010), (0, .012)], 'steel', n=6)), None, (x, s*.22, .36)) for x in lin(.0, .37, 5) for s in (-1, 1)]; sl(m, [(.03, .615), (.03, .64), (.04, .645), (.04, .665), (0, .675)], 'brass', (.18, 0, 0), 20, 12)
    m.cyl((.18, -.64, .42), (.18, .64, .42), .036, 'steel', 18)
    for s in (-1, 1): g = Mesh(); sl(g, [(.0, .26), (.165, .262), (.168, .28), (.150, .30), (.112, .36), (.104, .45), (.118, .54), (.160, .60), (.172, .612), (.170, .63), (.05, .634), (.045, .65), (0, .652)], 'steel', n=40, k=44); m.add(g, rotx(-PI/2*s), (.18, 0, .42))
    sl(m, [(.10, .07), (.075, .10), (.062, .16), (.060, .78), (.085, .82), (.110, .83)], W, (.52, .24, 0), 28, 30); m.add(M1(lambda g: sl(g, [(.112, .83), (.114, .85), (.108, .90), (.020, .93), (0, .931)], 'brass', n=32, k=20)), None, (.52, .24, 0)); m.tube([(.52, .24, .93), (.52, .24, .955), (.60, .20, .965), (.62, .19, 1.01)], [.012, .010, .009, .014], 'brass', 10)
    rope(m, [(.18+.125*np.sin(t), .45+.018*t/PI, .42+.125*np.cos(t)) for t in lin(0, 5.6*PI, 64)], .014, tw=24); m.tube([(-.50, .1, .2), (-.58, .2, .10), (-.60, .30, .02)], .016, 'cable', 8); m.col = [(-.62, -.46, 0, .62, .46, .62), (.05, -.66, .24, .32, .66, .60), (.42, .14, 0, .64, .36, 1.0)]; return m
def sirocco():                                                         # ventilating fan: snail casing on a bed plate, motor, uptake with a bell mouth
    m = Mesh(); cz = .78; t = lin(0, 2*PI, 65); R = lambda a: .46+.20*(a % (2*PI))/(2*PI); b = .24; P = [(R(a)*np.cos(a+PI/2), cz+R(a)*np.sin(a+PI/2)) for a in t[:-1]]+[(0, cz+.66)]
    O = [[(x, s*b, z) for x, z in P] for s in (-1, 1)]; m.grid([O[0], O[1]], W)
    V = A(m.P[-1]).reshape(-1, 3); N_ = A(m.N[-1]).reshape(-1, 3)
    if ((V-[0, 0, cz])*N_).sum() < 0: [L.pop() for L in (m.P, m.N, m.U, m.M)]; m.grid([O[0], O[1]], W, flip=True)
    for s, o in ((-1, O[0]), (1, O[1])):
        T = [[(0, s*b, cz), o[i], o[i+1]] for i in range(len(o)-1)]; n = np.cross(A(T[9][1])-T[9][0], A(T[9][2])-T[9][0])[1]; m.tris([q if n*s > 0 else q[::-1] for q in T], W); m.tube([(x, s*(b+.004), z) for x, z in P], .016, W, 8); [turned_y(m, (R(a)*.96*np.cos(a+PI/2), s*b, cz+R(a)*.96*np.sin(a+PI/2)), s) for a in lin(.1, 6.1, 18)]
    m.add(M1(lambda g: sl(g, [(.20, .0), (.21, .02), (.24, .05), (.30, .075), (.305, .085), (.285, .080), (.235, .055)], W, n=40, k=20)), rotx(PI/2), (0, -b, cz)); m.add(M1(lambda g: g.lathe([(.235, .010), (0, .010)], 'black', n=36)), rotx(PI/2), (0, -b, cz)); [m.tube([(.26*np.cos(a), -b-.07, cz+.26*np.sin(a)), (0, -b-.05, cz)], .008, W, 6) for a in np.arange(6)*PI/3]
    rb(m, (-.62, -b, cz+.30), (-.10, b, cz+.655), W, .008); rb(m, (-.66, -b-.03, cz+.28), (-.60, b+.03, cz+.685), W, .006); rb(m, (-1.02, -b-.02, .0), (-.64, b+.02, cz+.68), W, .012); [rb(m, (-1.05, -b-.05, z), (-.61, b+.05, z+.04), W, .005) for z in (.0, .46, .94, 1.42)]
    rb(m, (-.50, -.40, 0), (.56, 1.02, .08), G_, .012); [rb(m, (x-.05, s*b-.04, .08), (x+.05, s*b+.04, .40), W, .01) for x in (-.26, .30) for s in (-1, 1)]; g = Mesh(); sl(g, [(0, 0), (.19, .005), (.215, .04), (.22, .10), (.22, .44), (.205, .49), (0, .50)], G_, n=40, k=30); m.add(g, rotx(-PI/2), (0, .42, cz-.20)); rb(m, (-.20, .46, .08), (.20, .90, .42), G_, .02); m.cyl((0, b, cz-.02), (0, .45, cz-.02), .03, 'steel', 14); m.col = [(-1.05, -b-.05, 0, .68, b+.05, 1.46), (-.22, .28, 0, .22, 1.0, .85)]; return m
def turned_y(m, c, s): m.add(M1(lambda g: g.lathe([(.010, 0), (.009, .007), (0, .010)], W, n=7)), rotx(-PI/2*s), c)
def compass_tower():                                                   # raised stand of the standard compass: brass and teak, clear of the iron below
    m = Mesh(); a = 1.15; H = 2.35; T = 'teak'; B = 'brass'
    for sx in (-1, 1):
        for sy in (-1, 1): m.tube([(sx*(a+.10), sy*(a+.10), 0), (sx*(a-.06), sy*(a-.06), H)], .045, W, 14); m.lathe([(.11, 0), (.11, .018), (.060, .026), (.050, .09)], W, (sx*(a+.10), sy*(a+.10), 0), 20)
    for s in (-1, 1):
        for u, v in (((-a-.05, .6), (a-.03, H-.15)), ((a+.05, .6), (-a+.03, H-.15))): m.tube([(u[0], s*a*1.02, u[1]), (v[0], s*a*.98, v[1])], .016, W, 8); m.tube([(-s*a*1.02, u[0], u[1]), (-s*a*.98, v[0], v[1])], .016, W, 8) if s > 0 else None
    rb(m, (-a-.06, -a-.06, H-.12), (a+.06, a+.06, H), W, .01); [board(m, (-a-.10, y, H), (a+.10, y+.135, H+.035), T, 0) for y in np.arange(-a-.10, a+.02, .140)]
    gap = .32
    def rl(P, z, r): m.tube([(x, y, H+z) for x, y in P], r, B, 10)
    E = [(-a, -gap), (-a, -a), (a, -a), (a, a), (-a, a), (-a, gap)]
    for z, r in ((1.02, .021), (.70, .012), (.38, .012)): rl(E, z, r)
    for x, y in [(-a, -gap), (-a, -a), (0, -a), (a, -a), (a, 0), (a, a), (0, a), (-a, a), (-a, gap)]: m.cyl((x, y, H+.03), (x, y, H+1.02), .016, B, 12); sl(m, [(.034, H+.034), (.034, H+.045), (.018, H+.060)], B, (x, y, 0), 18, 8); m.lathe([(0, H+1.00), (.028, H+1.015), (.030, H+1.03), (.018, H+1.055), (0, H+1.06)], B, (x, y, 0), 16)
    for s in (-1, 1): m.tube([(-a-.62, s*.22, 0), (-a-.10, s*.22, H), (-a-.06, s*.24, H+.55), (-a, s*gap, H+.98)], .018, B, 10)
    for k in range(1, 9): z = k*H/9; x = -a-.62+.52*z/H; rb(m, (x-.05, -.22, z-.012), (x+.07, .22, z+.012), T, .005)
    m.col = [(-a-.1, -a-.1, H-.12, a+.1, a+.1, H+.035)]+[(sx*(a+.03)-.07, sy*(a+.03)-.07, 0, sx*(a+.03)+.07, sy*(a+.03)+.07, H) for sx in (-1, 1) for sy in (-1, 1)]; return m
def falls_coil(sd=1):                                                  # boat's fall flaked down on a grating, its end made up
    m = Mesh(); q = r_(sd); [board(m, (-.42, y, 0), (.42, y+.05, .030), 'teak', 0) for y in lin(-.42, .37, 7)]; [board(m, (x, -.42, .030), (x+.05, .42, .050), 'teak') for x in lin(-.42, .37, 7)]
    r = .016; z = .066
    for k in range(5): n = 49; a = lin(0, 2*PI, n)[:-1]; R = .345-.012*(k % 2)+q.uniform(-.006, .006); e = q.uniform(0, 6); rope(m, [((R+.006*np.sin(2*t+e))*np.cos(t), (R+.006*np.cos(3*t+e))*np.sin(t), z+k*.030+.004*np.sin(2*t+e)) for t in a], r, closed=True, tw=28)
    for k in range(4): R = .300-.034*k; rope(m, [(R*np.cos(t), R*np.sin(t), z+.003*np.sin(3*t)) for t in lin(0, 2*PI, 41)[:-1]], r, closed=True, tw=28)
    rope(m, [(.10, .19, .10), (.22, .24, .17), (.33, .10, .222), (.30, -.18, .222), (.12, -.38, .18), (.05, -.47, .08), (.10, -.52, .020), (.22, -.50, .018)], r, tw=30); m.col = [(-.42, -.42, 0, .42, .42, .22)]; return m
def flemish(sd=1):                                                     # rope's end laid flat in a spiral
    m = Mesh(); r = .013; n = 8; t = lin(0, 2*PI*n, n*26); R = .03+r*2.06*t/(2*PI); rope(m, np.stack([R*np.cos(t), R*np.sin(t), 0*t+r], 1), r, tw=30); return m
def hydrant():                                                         # wash-deck hydrant with two branches, hose laid along the deck
    m = Mesh(); R = 'paint_red'; sl(m, [(.10, 0), (.10, .016), (.055, .026), (.048, .05), (.046, .46), (.060, .50), (.066, .56), (.058, .62), (.032, .65), (.0, .655)], R, n=28, k=40); [m.lathe([(.012, .014), (.012, .028), (0, .031)], 'steel', (.082*np.cos(a), .082*np.sin(a), 0), 6) for a in np.arange(6)*PI/3]; m.cyl((0, 0, .65), (0, 0, .72), .010, 'steel', 8); handwheel(m, (0, 0, .72), .075, 'black', 2)
    for s in (-1, 1): m.cyl((0, 0, .53), (0, s*.13, .53), .030, R, 16); g = Mesh(); sl(g, [(.030, .12), (.040, .125), (.041, .15), (.036, .155), (.036, .175), (.042, .18), (.042, .195), (0, .197)], 'brass', n=24, k=24); m.add(g, rotx(-PI/2*s), (0, 0, .53))
    P = [(0, .19, .53), (0, .30, .50), (.03, .40, .32), (.10, .45, .08), (.24, .46, .028), (.50, .40, .027), (.70, .52, .027), (.62, .72, .027), (.36, .74, .027), (.18, .62, .027)]; from scipy.interpolate import CubicSpline as cs; T = lin(0, 1, len(P)); p = cs(T, A(P))(lin(0, 1, 70)); p[:, 2] = np.maximum(p[:, 2], .026); m.tube(p, .025, 'canvas', 12); d = norm(p[-1]-p[-3]); m.tube([p[-1], p[-1]+d*.05, p[-1]+d*.28, p[-1]+d*.30], [.027, .024, .011, .012], 'brass', 14); m.col = [(-.10, -.20, 0, .10, .20, .74)]; return m
def gooseneck(h=.62):                                                  # air pipe of a tank
    m = Mesh(); r = .038; a = lin(0, PI, 15); m.tube([(0, 0, 0), (0, 0, h-.12)]+[(.085-.085*np.cos(t), 0, h-.12+.085*np.sin(t)) for t in a[1:]]+[(.17, 0, h-.17)], r, W, 16); flange(m, (0, 0, .030), r, W); m.lathe([(r+.002, h-.20), (r+.010, h-.20), (r+.010, h-.155), (r+.002, h-.155)], 'brass', (.17, 0, 0), 20); m.col = [(-.06, -.06, 0, .22, .06, h)]; return m
def bucket_rack():                                                     # teak rack with six fire buckets
    m = Mesh(); q = r_(1); T = 'teak'; w = 1.9; rb(m, (-.16, -w/2, .40), (.16, w/2, .435), T, .006); rb(m, (-.16, -w/2, .62), (-.13, w/2, .70), T, .005); [rb(m, (x, s*w/2-.022, 0), (x+.05, s*w/2+.022, .72 if x < 0 else .44), T, .006) for x in (-.16, .11) for s in (-1, 1)]; rb(m, (-.02, -w/2, .10), (.02, w/2, .15), T, .005)
    for y in lin(-w/2+.17, w/2-.17, 6): g = Mesh(); sl(g, [(0, .004), (.085, .004), (.088, 0), (.090, .006), (.125, .24), (.129, .244), (.127, .248), (.121, .244), (.088, .014), (0, .012)], 'paint_red', n=32, k=40); t = lin(0, PI, 13); e = q.uniform(-.3, .3); g.tube([(.040+.10*np.sin(u)*.9, .126*np.cos(u), .235-.02*np.sin(u)) for u in t], .0042, 'steel', 6); g.lathe([(.113, .18), (0, .18)], 'galvan', n=24); m.add(g, rotz(e), (0, y, .435))
    m.col = [(-.16, -w/2, 0, .16, w/2, .68)]; return m
def ladder_roll():                                                     # rope ladder rolled up for a boat
    m = Mesh(); q = r_(1)
    for k in range(13): a = k*.95; R = .085+.0105*k; c = (R*np.cos(a), R*np.sin(a)+.21); g = Mesh(); rb(g, (-.012, -.21, -.040), (.012, .21, .040), 'oak', .005); m.add(g, roty(-a+PI/2), (c[0], 0, c[1]))
    for s in (-1, 1): t = lin(0, 12*.95, 90); m.tube([((.085+.0105*u/.95+.016)*np.cos(u), s*.17, .21+(.085+.0105*u/.95+.016)*np.sin(u)) for u in t], .010, 'rope', 7)
    m.col = [(-.22, -.21, 0, .22, .21, .42)]; return m
def spars(l=8.4):                                                      # two spare spars and a bundle of dunnage lashed in chocks along the bulwark
    m = Mesh()
    for y, r, e in ((-.17, .13, 0), (.15, .11, .5)): m.tube([(x, y, .17+r) for x in (-l/2+e, -l/2+e+.02, -l/2+e+1.6, l/2-1.6, l/2-.03, l/2)], [r*.5, r*.62, r, r, r*.62, r*.5], 'pine_old', 20); [m.tube([(x-.03, y+(r+.002)*np.cos(a), .17+r+(r+.002)*np.sin(a)) for a in lin(0, 2*PI, 21)[:-1]], .010, 'iron', 6, closed=True) for x in (-l/2+.35+e, l/2-.35)]
    for x in lin(-l/2+1.0, l/2-1.0, 4):
        rb(m, (x-.06, -.42, 0), (x+.06, .38, .17), 'oak', .01); [rb(m, (x-.06, y-.035, .12), (x+.06, y+.035, .30), 'oak', .01) for y in (-.37, .33)]; rope(m, [(x+.02*np.sin(3*t), -.02+.345*np.cos(t), .27+.165*np.sin(t)) for t in lin(0, 2*PI, 37)[:-1]], .012, closed=True, tw=24)
    m.col = [(-l/2, -.42, 0, l/2, .38, .44)]; return m
def cargo_net():                                                       # rope sling net dropped in a heap with its hook ring
    m = Mesh(); q = r_(6); n = 11; U = lin(-1, 1, 29); f = q.uniform(0, 6, 6); H = lambda x, y: .02+.20*np.exp(-3.2*(x*x+y*y))*(1+.35*np.sin(5*x+f[0])*np.cos(4*y+f[1]))+.05*abs(np.sin(6*x+3*y+f[2])); S = lambda u, v: (.62*(u+.16*np.sin(3*v+f[3])), .62*(v+.16*np.sin(3*u+f[4])))
    for k in lin(-1, 1, n):
        for s in (0, 1): P = [S(*((k, u) if s else (u, k))) for u in U]; m.tube([(x, y, float(H(x, y))) for x, y in P], .011, 'rope', 6)
    ringt(m, (.05, .02, .29), .055, .011, 'iron', 25, 0); return m
def fenders():                                                         # rope fenders and rat guards heaped by the rail
    m = Mesh(); q = r_(2)
    for x, y, a, l in ((0, -.28, .2, .62), (.05, .02, -.1, .70), (-.03, .30, .35, .58)):
        g = Mesh(); t = lin(0, 1, 15); r = lambda u: .035+.095*np.sin(PI*u)**.5
        for s in range(9): m_ = lin(0, 1, 30); g.tube([(l*(u-.5), (r(u))*np.cos(s*2*PI/9+4*u), (r(u))*np.sin(s*2*PI/9+4*u)) for u in m_], .030, 'rope', 6)
        g.tube([(l*.5, 0, 0), (l*.5+.10, 0, .03), (l*.5+.14, .04, 0), (l*.5+.08, .03, -.02)], .012, 'rope', 6); m.add(g, rotz(a), (x, y, .155))
    for k in range(3): g = Mesh(); sl(g, [(.045, 0), (.36, .0), (.365, .004), (.36, .008), (.045, .008)], 'galvan', n=44, k=16); m.add(g, rotz(k)@rotx(.03*k), (.62+.03*k, .05*k, .010+.014*k))
    m.col = [(-.40, -.45, 0, .45, .48, .28)]; return m
def roof_tank():                                                       # riveted fresh-water tank in cradles, level gauge, pipes
    m = Mesh(); l, w, h = 2.6, 1.5, 1.35; z = .18; rb(m, (-l/2, -w/2, z), (l/2, w/2, z+h), W, .02)
    for x in (-l/2, -l/6, l/6, l/2): rb(m, (x-.03, -w/2-.012, z-.008), (x+.03, w/2+.012, z+h+.012), W, .004)
    for s in (-1, 1): rb(m, (-l/2-.012, s*w/2-.03, z+h-.03), (l/2+.012, s*w/2+.03, z+h+.014), W, .006); rb(m, (-l/2-.012, s*w/2-.03, z-.012), (l/2+.012, s*w/2+.03, z+.03), W, .006); [m.add(M1(lambda g: g.lathe([(.011, 0), (.008, .007), (0, .009)], W, n=7)), rotx(-PI/2*s), (x+e, s*(w/2+.012), zz)) for x in (-l/2, -l/6, l/6, l/2) for e in ((0,) if abs(x) > l/3 else (-.018, .018)) for zz in np.arange(z+.08, z+h-.05, .11)]
    [rb(m, (x-.08, -w/2-.03, 0), (x+.08, w/2+.03, z), 'oak', .01) for x in (-.9, 0, .9)]; g = Mesh(); sl(g, [(.26, 0), (.26, .03), (.24, .045), (0, .05)], W, n=36, k=12); m.add(g, None, (-.7, 0, z+h)); m.tube([(-.78, 0, z+h+.05), (-.78, 0, z+h+.10), (-.62, 0, z+h+.10), (-.62, 0, z+h+.05)], .010, 'steel', 8); m.cyl((l/2+.06, .3, z+.15), (l/2+.06, .3, z+h-.1), .011, 'china', 12); [m.cyl((l/2, .3, k), (l/2+.075, .3, k), .018, 'brass', 12) for k in (z+.13, z+h-.08)]; m.tube([(l/2, -.4, z+.25), (l/2+.22, -.4, z+.25), (l/2+.22, -.4, 0)], .030, W, 14); m.tube([(l/4, 0, z+h), (l/4, 0, z+h+.28), (l/4+.10, 0, z+h+.34), (l/4+.20, 0, z+h+.26)], .028, W, 12); m.col = [(-l/2, -w/2, 0, l/2, w/2, z+h)]; return m
def roof_pipe(l=2.):                                                   # steam and wash-deck pipes in saddles; runs along x
    m = Mesh()
    for y, r, c in ((-.13, .052, 'canvas'), (.02, .032, W), (.11, .022, W)): m.cyl((-l/2, y, .16), (l/2, y, .16), r, c, 16)
    for x in (-l/2+.1, .1): rb(m, (x-.03, -.22, 0), (x+.03, .17, .10), 'oak', .005); [m.tube([(x, y-r-.012, .09), (x, y-r-.006, .17), (x, y, .16+r+.006), (x, y+r+.006, .17), (x, y+r+.012, .09)], .006, 'iron', 6) for y, r in ((-.13, .052), (.02, .032), (.11, .022))]
    flange(m, (.45, .02, .16), .032, W, 0); flange(m, (.60, .11, .16), .022, W, 0); [m.add(M1(lambda g: g.lathe([(.052, -.012), (.055, -.010), (.055, .010), (.052, .012)], 'galvan', n=20)), X, (x, -.13, .16)) for x in (-.6, 0, .6)]; return m
def roof_duct(l=2.): m = Mesh(); rb(m, (-l/2, -.34, .10), (l/2, .34, .52), W, .012); [rb(m, (x-.022, -.375, .065), (x+.022, .375, .555), W, .004) for x in (-l/2+.022, 0)]; [rb(m, (x-.04, -.30, 0), (x+.04, .30, .10), W, .005) for x in (-.5, .5)]; m.col = [(-l/2, -.34, 0, l/2, .34, .55)]; return m
def duct_bend():                                                       # the duct turns down through the roof
    m = Mesh(); rb(m, (-.36, -.36, 0), (.36, .36, .56), W, .03); rb(m, (-.42, -.42, 0), (.42, .42, .05), W, .008); rb(m, (-.375, -.375, .24), (.375, .375, .28), W, .005); m.col = [(-.36, -.36, 0, .36, .36, .56)]; return m
def prism():                                                           # thick deck light set in brass
    m = Mesh(); sl(m, [(.115, 0), (.116, .004), (.108, .0055), (.092, .005)], 'brass', n=40, k=10); m.lathe([(.092, .0045), (0, .006)], 'china', n=32); [m.lathe([(.006, .0055), (0, .007)], 'brass', (.104*np.cos(a), .104*np.sin(a), 0), 8) for a in np.arange(6)*PI/3]; return m
def filler(): m = Mesh(); sl(m, [(.075, 0), (.076, .004), (.068, .006), (.060, .005), (0, .006)], 'brass', n=32, k=12); rb(m, (-.030, -.007, .004), (.030, .007, .009), 'black', .001); rb(m, (-.007, -.030, .004), (.007, .030, .009), 'black', .001); return m
def cleat(l=.34):                                                      # horned cleat with a few turns of line on it
    m = Mesh(); rb(m, (-.09, -.045, 0), (.09, .045, .020), G_, .006); [m.cyl((x, 0, .015), (x, 0, .075), .018, G_, 12) for x in (-.045, .045)]; m.tube([(-l/2, 0, .100), (-l/4, 0, .088), (0, 0, .084), (l/4, 0, .088), (l/2, 0, .100)], [.010, .018, .021, .018, .010], G_, 12)
    [rope(m, [((.125-.010*k)*np.sin(t), .052*np.sin(2*t), .050+.014*k+.035*(abs(np.sin(t)) < .35)*(1 if np.cos(t) > 0 else .8)) for t in lin(0, 2*PI, 49)[:-1]], .0085, closed=True, tw=20) for k in range(2)]; return m
def sounding_machine():                                                # Kelvin's wire sounding machine on its stand, lead beside it
    m = Mesh(); B = 'brass'; sl(m, [(.17, 0), (.17, .02), (.09, .05), (.065, .12), (.060, .62), (.085, .68), (.10, .70)], W, n=32, k=36); rb(m, (-.17, -.15, .70), (.17, .15, .735), 'teak', .008); [rb(m, (-.12, s*.10-.010, .735), (.12, s*.10+.010, .98), B, .004) for s in (-1, 1)]; g = Mesh(); sl(g, [(.02, -.07), (.15, -.07), (.152, -.058), (.10, -.050), (.10, .050), (.152, .058), (.15, .07), (.02, .07)], B, n=44, k=34); m.add(g, rotx(PI/2), (0, 0, .93)); m.cyl((0, -.19, .93), (0, .19, .93), .012, 'steel', 12)
    for s in (-1, 1): m.tube([(0, s*.19, .93), (.10*s, s*.195, .85), (.10*s, s*.28, .85)], [.012, .010, .014], 'steel', 10)
    m.add(M1(lambda k: sl(k, [(.050, 0), (.052, .010), (.046, .016), (0, .016)], 'china', n=28, k=14)), X, (.16, 0, .84)); m.tube([(.15, .03, .98), (.40, .03, 1.12), (.62, .03, 1.16)], .009, 'steel', 8); g = Mesh(); sl(g, [(0, .0), (.030, .004), (.034, .03), (.018, .52), (.010, .56), (0, .565)], G_, n=18, k=24); m.add(g, None, (-.24, .12, 0)); m.col = [(-.17, -.17, 0, .17, .17, 1.05)]; return m
def rugs(sd=1):                                                        # steamer rugs folded and piled by the deck steward
    m = Mesh(); q = r_(sd+1); z = 0; C = ['blanket_red', 'cloth_blue', 'blanket', 'velvet_green', 'wool_grey', 'cloth_red']; q.shuffle(C)
    for c in C[:3+sd % 3]: g = Mesh(); h = q.uniform(.050, .070); [rb(g, (-.24, -.30, k*h/3), (.24+(.004 if k == 1 else .012), .30, (k+1)*h/3-.002), c, .009) for k in range(3)]; [g.tube([(x, s*.30, .4*h), (x+q.uniform(-.008, .008), s*.335, .25*h)], .0035, c, 4, caps=False) for x in lin(-.22, .22, 15) for s in (-1, 1)]; m.add(g, rotz(q.uniform(-.10, .10)), (q.uniform(-.02, .02), q.uniform(-.02, .02), z)); z += h
    m.col = [(-.25, -.32, 0, .25, .32, z)]; return m
def strongback(): m = Mesh(); q = r_(3); [board(m, (-1.3+q.uniform(-.06, .06), y, z), (1.3+q.uniform(-.06, .06), y+.23, z+.07), 'pine_old', 0) for z, Y in ((.08, (-.50, -.25, .0, .25)), (.155, (-.46, -.20, .06)), (.23, (-.35, -.10))) for y in Y]; [rb(m, (x-.05, -.55, 0), (x+.05, .52, .08), 'oak', .006) for x in (-.9, .9)]; [m.tube([(x+.01*np.sin(4*t), .0+.53*np.sign(np.cos(t))*abs(np.cos(t))**.5, .17+.16*np.sign(np.sin(t))*abs(np.sin(t))**.5) for t in lin(0, 2*PI, 41)[:-1]], .010, 'rope', 7, closed=True) for x in (-.6, .6)]; m.col = [(-1.35, -.52, 0, 1.35, .5, .31)]; return m      # spare hatch boards
def lump(r, sd):                                                       # broken ice: convex lump with flat cleavage faces
    from scipy.spatial import ConvexHull; q = r_(sd); P = q.normal(size=(15, 3)); P = P/np.linalg.norm(P, axis=1)[:, None]*q.uniform(.72, 1.05, (15, 1))*[1.15, .9, .68]*r; h = ConvexHull(P); c = P.mean(0); T = [[P[i], P[j], P[k]] if np.dot(np.cross(P[j]-P[i], P[k]-P[i]), P[i]-c) > 0 else [P[i], P[k], P[j]] for i, j, k in h.simplices]; return A(T)
def ice(r, sd): m = Mesh(); T = lump(r, sd); m.tris(T-[0, 0, T[..., 2].min()], 'ice'); a, b = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); m.col = [(a[0]*.75, a[1]*.75, 0, b[0]*.75, b[1]*.75, (b[2]-a[2])*.85)]; return m
def ice_grit(sd):                                                      # splinters and slush spread over the planks
    m = Mesh(); q = r_(sd)
    for _ in range(190): d = min(1.15, .55*abs(q.normal())**1.1); t = q.uniform(0, 2*PI); r = q.uniform(.008, .045)*(1 if d < .8 else .6); T = lump(r, int(q.integers(40))); T = T@rotz(q.uniform(0, 6)).T; m.tris(T+[d*np.cos(t), d*np.sin(t), -T[..., 2].min()-.002], 'ice')
    return m
LIB = {'hatch_a': (F(hatch, 5.4, 4.4), 0, 0, (6.1, 4.8), 1), 'hatch_b': (F(hatch, 2.4, 3.6, .70, 2), 0, 0, (3.1, 4.0), 1), 'hatch_c': (F(hatch, 4.0, 3.4, .74, 3), 0, 0, (4.7, 3.8), 1), 'hatch_d': (F(hatch, 3.2, 2.8, .66, 4), 0, 0, (3.9, 3.2), 1), 'boat_winch': (boat_winch, 0, 0, (1.3, 1.34), 1), 'sirocco': (sirocco, 0, 0, (1.9, 1.5), 1), 'compass_tower': (compass_tower, 0, 0, (3.4, 2.8), 1),
    **{f'falls_coil{"" if i < 2 else i}': (F(falls_coil, i), 0, 0, (.88, 1.0), 1) for i in (1, 2)}, 'flemish': (flemish, 0, 0, (.50, .50), 0), 'hydrant': (hydrant, 0, 0, (.9, 1.0), 1), 'gooseneck': (gooseneck, 0, 0, (.30, .14), 1), 'bucket_rack': (bucket_rack, 0, 0, (.34, 1.95), 1), 'ladder_roll': (ladder_roll, 18, .05, (.48, .46), 1), 'spars': (spars, 0, 0, (8.5, .85), 1), 'cargo_net': (cargo_net, 0, 0, (1.5, 1.5), 0), 'fenders': (fenders, 0, 0, (1.5, 1.1), 1),
    'roof_tank': (roof_tank, 0, 0, (3.0, 1.6), 1), 'roof_pipe': (roof_pipe, 0, 0, (2.0, .42), 0), 'roof_duct': (roof_duct, 0, 0, (2.0, .76), 1), 'duct_bend': (duct_bend, 0, 0, (.84, .84), 1), 'prism': (prism, 0, 0, (.24, .24), 0), 'filler': (filler, 0, 0, (.16, .16), 0), 'cleat': (cleat, 0, 0, (.36, .12), 0), 'sounding_machine': (sounding_machine, 0, 0, (.9, .60), 1), **{f'rugs{"" if i < 2 else i}': (F(rugs, i), 4, .03, (.56, .74), 1) for i in (1, 2)}, 'strongback': (strongback, 0, 0, (2.8, 1.1), 1),
    **{f'ice_lump{i}': (F(ice, r, i*7), 0, 0, (2*r, 2*r), 1) for i, r in ((1, .30), (2, .22), (3, .15), (4, .38))}, **{f'ice_grit{i}': (F(ice_grit, i), 0, 0, (2.4, 2.4), 0) for i in (1, 2)}}
if __name__ == '__main__': __import__('props').write(LIB)
