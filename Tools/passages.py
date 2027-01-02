"""Fittings of the passages and cabins: handrails, cabin numbers, louvres over the doors, arches and cased beams, runners, switches and bells, what the stewards leave about.
Wall pieces have their back at x = 0 and face +x; ceiling pieces hang down from z = 0; arches and beams stand across the passage, which runs along x."""
import numpy as np
from meshlib import *
from props import rb
from smalls import sl, M1
from fittings import ringt
PI = np.pi; lin = np.linspace; r_ = np.random.default_rng; X = roty(PI/2); F = lambda f, *a, **k: (lambda: f(*a, **k))
def boss(m, c, prof, mat, n=20, k=20): m.add(M1(lambda g: sl(g, prof, mat, n=n, k=k)), X, c)      # turned piece standing out from a wall
RAILS = (.5, .7, .9, 1.2, 1.6, 2.1, 2.8)
def handrail(l, wood='mahogany', pipe=False):                          # oval rail on brass brackets; for the crew galvanised pipe on cast ones
    m = Mesh(); h = l/2; x = .070 if not pipe else .155; g = Mesh(); R = .030 if not pipe else .019
    g.tube([(0, y, 0) for y in (-h, -h+.003, -h+.012, -h+.030, h-.030, h-.012, h-.003, h)], [R*k for k in (.35, .62, .88, 1, 1, .88, .62, .35)], wood if not pipe else 'galvan', 18); m.add(g, np.diag([.74 if not pipe else 1, 1, 1]), (x, 0, 0)); b = 'brass' if not pipe else 'steel_white'
    n = max(2, int(np.ceil((l-.2)/1.05))+1)
    for y in lin(-h+.10, h-.10, n):
        boss(m, (0, y, -.062), [(.026, 0), (.027, .003), (.022, .006), (.012, .009), (.008, .013), (0, .014)], b, 20, 20); m.tube([(.006, y, -.062), (x*.55, y, -.064), (x*.90, y, -.052), (x, y, -.022)], [.0070, .0062, .0062, .0085], b, 10); rb(m, (x-.011, y-.026, -R-.0025), (x+.011, y+.026, -R+.005), b, .002)
        [boss(m, (.0035, y+.016*np.cos(a), -.062+.016*np.sin(a)), [(.0032, 0), (.0022, .0014), (0, .0018)], b, 8, 4) for a in (PI/2, PI*7/6, PI*11/6)]
    return m
DIG = {'0': [[(.35*np.cos(t)*1.5, np.sin(t)) for t in lin(0, 2*PI, 17)]], '1': [[(-.34, .58), (.06, 1), (.06, -1)]], '2': [[(-.5, .55), (-.28, .92), (.12, 1), (.46, .72), (.44, .3), (-.52, -1), (.54, -1)]], '3': [[(-.48, .72), (-.1, 1), (.32, .88), (.42, .5), (.2, .16), (-.12, .08)], [(.2, .16), (.5, -.2), (.44, -.72), (.06, -1), (-.3, -.94), (-.52, -.64)]], '4': [[(.24, -1), (.24, 1), (-.56, -.38), (.56, -.38)]], '5': [[(.46, 1), (-.36, 1), (-.44, .14), (-.02, .3), (.38, .1), (.5, -.36), (.3, -.84), (-.1, -1), (-.52, -.76)]],
    '6': [[(.42, .84), (.06, 1), (-.34, .66), (-.5, -.1), (-.42, -.7), (-.04, -1), (.36, -.84), (.5, -.4), (.3, .02), (-.06, .12), (-.46, -.16)]], '7': [[(-.52, 1), (.52, 1), (-.14, -1)]], '8': [[(0, .1), (-.4, .34), (-.36, .8), (0, 1), (.36, .8), (.4, .34), (0, .1), (-.5, -.24), (-.44, -.8), (0, -1), (.44, -.8), (.5, -.24), (0, .1)]], '9': [[(-.42, -.84), (-.06, -1), (.34, -.66), (.5, .1), (.42, .7), (.04, 1), (-.36, .84), (-.5, .4), (-.3, -.02), (.06, -.12), (.46, .16)]],
    'A': [[(-.6, -1), (0, 1), (.6, -1)], [(-.36, -.25), (.36, -.25)]], 'B': [[(-.45, -1), (-.45, 1), (.15, 1), (.45, .74), (.45, .32), (.15, .08), (-.45, .08)], [(.15, .08), (.52, -.2), (.52, -.7), (.18, -1), (-.45, -1)]], 'C': [[(.5, .62), (.16, .98), (-.22, .92), (-.52, .4), (-.52, -.4), (-.22, -.92), (.16, -.98), (.5, -.62)]], 'D': [[(-.45, -1), (-.45, 1), (.06, 1), (.5, .5), (.5, -.5), (.06, -1), (-.45, -1)]], 'E': [[(.5, 1), (-.42, 1), (-.42, -1), (.5, -1)], [(-.42, .04), (.26, .04)]]}
def strokes(m, t, h, w, x, mat, cy=0., cz=0.):                         # character written on a plate facing +x, read from before it
    for P in DIG[t]:
        for (a, b), (c, d) in zip(P, P[1:]): p, q = A([-a*h, b*h]), A([-c*h, d*h]); e = norm(q-p)*w/2; n = A([-e[1], e[0]]); k = [p-e-n, q+e-n, q+e+n, p-e+n]; Q = [(x, cy+y, cz+z) for y, z in k]; m.quads([Q if np.cross(A(Q[1])-Q[0], A(Q[2])-Q[0])[0] > 0 else Q[::-1]], mat)
def num_plate():                                                       # oval enamel with a brass rim
    m = Mesh(); g = Mesh(); sl(g, [(.052, 0), (.052, .0032), (.049, .0048), (.046, .0040)], 'brass', n=40, k=14); g.lathe([(.0462, .0040), (.0300, .0046), (0, .0048)], 'china', n=40); m.add(g, np.diag([1, 1, .60])@X); return m
def numeral(t): m = Mesh(); strokes(m, t, .0155, .0058, .0056, 'black'); return m
def transom(w=.62, h=.155):                                            # louvre over a cabin door: air for the inside rooms
    m = Mesh(); W = 'trim_white'; d = .034; m.box((0, -w/2+.01, .01), (.002, w/2-.01, h-.01), 'black')
    for lo, hi in (((0, -w/2, 0), (d, w/2, .022)), ((0, -w/2, h-.022), (d, w/2, h)), ((0, -w/2, 0), (d, -w/2+.022, h)), ((0, w/2-.022, 0), (d, w/2, h)), ((0, -.009, 0), (d-.004, .009, h))): rb(m, lo, hi, W, .004)
    for z in np.arange(.032, h-.026, .0165): m.quads([[(.006, -w/2+.02, z+.016), (.028, -w/2+.02, z), (.028, w/2-.02, z), (.006, w/2-.02, z+.016)][::-1], [(.006, -w/2+.02, z+.019), (.006, w/2-.02, z+.019), (.028, w/2-.02, z+.003), (.028, -w/2+.02, z+.003)][::-1], [(.028, -w/2+.02, z), (.028, -w/2+.02, z+.003), (.028, w/2-.02, z+.003), (.028, w/2-.02, z)][::-1]], W)
    return m
def transom2(w=.62, h=.155):                                           # the better rooms: gilt lattice with rosettes
    m = Mesh(); d = .026; m.box((0, -w/2+.01, .01), (.002, w/2-.01, h-.01), 'black')
    for lo, hi in (((0, -w/2, 0), (d, w/2, .020)), ((0, -w/2, h-.020), (d, w/2, h)), ((0, -w/2, 0), (d, -w/2+.020, h)), ((0, w/2-.020, 0), (d, w/2, h))): rb(m, lo, hi, 'trim_white', .005)
    a, b = h-.04, .0575*2; n = int((w-.04)/b); b = (w-.04)/n
    for i in range(n):
        y = -w/2+.02+i*b
        for s in (0, 1): m.tube([(.012+.003*s, y, .02+s*a), (.012+.003*s, y+b, .02+(1-s)*a)], .0034, 'gilt', 8)
        boss(m, (.014, y+b/2, .02+a/2), [(.013, -.002), (.013, .002), (.008, .005), (.009, .007), (.004, .010), (0, .011)], 'gilt', 16, 12); m.tube([(.011, y, .02), (.011, y, .02+a)], .0030, 'gilt', 8)
    return m
def sweep(m, P, S, mat, flip=False):                                   # section S [(off, up)] drawn along the curve P in the y-z plane; off runs along x
    P = A(P, float); t = norm(np.gradient(P, axis=0)); n = np.stack([np.zeros(len(P)), -t[:, 2], t[:, 1]], 1); G = [[p+A([o, 0, 0])+u*q for o, u in S] for p, q in zip(P, n)]; m.grid(G, mat, flip=flip)
def arch(w, h, mat='trim_white'):                                      # pilasters with capitals, flat arch with a keystone, panelled spandrels
    m = Mesh(); b = w/2; d = .085; t = .052; zs = min(h-.36, 2.10)
    for s in (-1, 1):
        L = lambda a, c: (min(s*(b-a), s*(b-c)), max(s*(b-a), s*(b-c))); B = lambda x, a, c, z0, z1, r=.005: rb(m, (-x, L(a, c)[0], z0), (x, L(a, c)[1], z1), mat, r)
        B(d, -.03, t, 0, zs); B(d+.016, -.03, t+.014, 0, .17, .006); B(d+.008, -.03, t+.007, .17, .20, .004); B(d+.010, -.03, t+.008, .905, .985, .004)
        for z, e in ((zs-.14, .010), (zs-.045, .012), (zs-.022, .026)): B(d+e, -.03, t+e, z, z+(.022 if e < .02 else .024), .004)
        for z0, z1 in ((.26, .84), (1.05, zs-.20)):                     # sunk panel on the face of the pilaster
            y = s*(b-t); f = lambda x0, x1, a, c: rb(m, (x0, min(y, y-s*.007), a), (x1, max(y, y-s*.007), c), mat, .002); f(-d+.022, -d+.034, z0, z1); f(d-.034, d-.022, z0, z1); f(-d+.022, d-.022, z0, z0+.012); f(-d+.022, d-.022, z1-.012, z1)
    a = lin(0, PI, 33); rise = h-.13-zs; Y = (b-t)*np.cos(a); Z = zs+rise*np.sin(a)**.8; P = np.stack([np.zeros(33), Y, Z], 1)
    sweep(m, P, [(-d, 0), (d, 0)], mat)
    if (m.N[-1][..., 2].mean()) > 0: m.N.pop(); m.P.pop(); m.U.pop(); m.M.pop(); sweep(m, P, [(-d, 0), (d, 0)], mat, True)
    for s in (-1, 1):                                                   # spandrels up to the ceiling
        Q = [[(s*d, Y[i], Z[i]), (s*d, Y[i+1], Z[i+1]), (s*d, Y[i+1], h), (s*d, Y[i], h)] for i in range(32)]; Q = A(Q); k = np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0])[:, 0].sum(); m.quads(Q if k*s > 0 else Q[:, ::-1], mat); [rb(m, (min(s*d, s*(d+.001)), min(e*(b-t), e*(b+.02)), zs-.01), (max(s*d, s*(d+.0015)), max(e*(b-t), e*(b+.02)), h), mat, .0004) for e in (-1, 1)]
        m.tube([(s*(d+.001), y*.985, z+.030) for _, y, z in P], .011, mat, 8); m.tube([(s*(d+.001), y, z+.002) for _, y, z in P], .007, mat, 8); rb(m, (min(s*d, s*(d+.022)), -b-.02, h-.045), (max(s*d, s*(d+.022)), b+.02, h+.01), mat, .008)
    rb(m, (-d-.020, -.038, h-.20), (d+.020, .038, h-.02), mat, .008); rb(m, (-d-.027, -.046, h-.055), (d+.027, .046, h-.02), mat, .006); return m
def beam(w, mat='trim_white'):                                         # cased deck beam with corbels; hangs from the ceiling
    m = Mesh(); b = w/2; rb(m, (-.075, -b-.02, -.095), (.075, b+.02, .01), mat, .006); rb(m, (-.092, -b-.02, -.030), (.092, b+.02, .01), mat, .008); [rb(m, (min(s*.075, s*.081), -b+.16, -.078), (max(s*.075, s*.081), b-.16, -.070), mat, .002) for s in (-1, 1)]; [rb(m, (min(s*.075, s*.081), -b+.16, -.046), (max(s*.075, s*.081), b-.16, -.038), mat, .002) for s in (-1, 1)]
    for s in (-1, 1):
        t = lin(0, PI/2, 9); P = [(s*(b-.13*np.sin(a)), -.095-.15*np.cos(a)**1.4) for a in t]
        for x in (-1, 1): Q = [[(x*.055, s*b, -.095), (x*.055, p[0], p[1]), (x*.055, q[0], q[1])] for p, q in zip(P, P[1:])]; k = np.cross(A(Q[2][1])-Q[2][0], A(Q[2][2])-Q[2][0])[0]; m.tris([q if k*x > 0 else q[::-1] for q in Q], mat)
        Q = A([[(-.055, *p), (.055, *p), (.055, *q), (-.055, *q)] for p, q in zip(P, P[1:])]); k = np.cross(Q[4, 1]-Q[4, 0], Q[4, 2]-Q[4, 0])[2]; m.quads(Q if k < 0 else Q[:, ::-1], mat); rb(m, (-.063, min(s*b, s*(b-.03)), -.27), (.063, max(s*b, s*(b-.03)), -.235), mat, .005)
    return m
def switch(n=1):                                                       # tumbler switch: fluted brass cover on an oak block
    m = Mesh(); w = .082 if n == 1 else .150; rb(m, (0, -w/2, -.044), (.018, w/2, .044), 'oak', .005)
    for y in ((0,) if n == 1 else (-.034, .034)): boss(m, (.017, y, 0), [(.030, 0), (.031, .003), (.029, .007), (.027, .016), (.018, .023), (.009, .025), (0, .025)], 'brass', 28, 24); m.tube([(.040, y, 0), (.052, y, .007), (.061, y, .012)], [.0042, .0036, .0060], 'brass', 10)
    return m
def bell_push():                                                       # china rose with an ebony button
    m = Mesh(); boss(m, (0, 0, 0), [(.036, 0), (.037, .004), (.033, .009), (.028, .011), (.020, .012), (.014, .016), (.012, .0165)], 'brass', 32, 24); boss(m, (.011, 0, 0), [(.0125, 0), (.0125, .004), (.009, .0065), (0, .0072)], 'china', 20, 14); return m
def call_board():                                                      # steward's annunciator: numbered flags behind glass, two gongs on top
    m = Mesh(); w, h, d = .66, .52, .095; W = 'mahogany'; rb(m, (0, -w/2, 0), (d-.02, w/2, h), W, .006); q = r_(4)
    for lo, hi in (((d-.02, -w/2, 0), (d, w/2, .05)), ((d-.02, -w/2, h-.05), (d, w/2, h)), ((d-.02, -w/2, .05), (d, -w/2+.05, h-.05)), ((d-.02, w/2-.05, .05), (d, w/2, h-.05)), ((0, -w/2-.018, h), (d+.018, w/2+.018, h+.022)), ((0, -w/2-.018, -.020), (d+.014, w/2+.018, 0))): rb(m, lo, hi, W, .005)
    m.box((d-.021, -w/2+.05, .05), (d-.018, w/2-.05, h-.05), 'black')
    for i in range(7):
        for j in range(5):
            y, z = -w/2+.05+(i+.5)*(w-.10)/7, .05+(j+.5)*(h-.10)/5; ringt(m, (d-.017, y, z+.008), .024, .0026, 'brass', 25, 0); up = q.random() < .14; m.add(M1(lambda g: g.lathe([(.0225, 0), (0, .0006)], 'enamel_red' if up else 'china', n=20)), X, (d-.018, y, z+.008)); m.box((d-.019, y-.018, z-.032), (d-.0165, y+.018, z-.021), 'brass')
            if not up: strokes(m, str(int(q.integers(1, 10))), .009, .0032, d-.0160, 'black', y+.007, z+.008); strokes(m, str(int(q.integers(10))), .009, .0032, d-.0160, 'black', y-.007, z+.008)
    for s in (-1, 1): boss(m, (.03, s*.10, h+.075), [(.050, .016), (.052, .020), (.046, .030), (.030, .040), (.010, .045), (0, .0455)], 'brass', 32, 24); m.tube([(0, s*.10, h+.075), (.05, s*.10, h+.075)], .006, 'brass', 8); rb(m, (0, s*.10-.03, h+.02), (.012, s*.10+.03, h+.11), W, .004)
    m.tube([(.045, 0, h+.02), (.050, 0, h+.05), (.050, .035, h+.070)], .003, 'steel', 6); m.lathe([(0, -.008), (.008, 0), (0, .008)], 'brass', (.05, .040, h+.072), 12); m.tube([(.02, .24, h+.022), (.02, .24, h+.30)], .008, W, 8); return m
def fire_alarm():                                                      # cast box, glass to be broken, hammer on its chain
    m = Mesh(); R = 'paint_red'; rb(m, (0, -.075, -.095), (.045, .075, .095), R, .010); boss(m, (.044, 0, .008), [(.056, 0), (.057, .005), (.052, .009), (.047, .008)], 'brass', 36, 18); m.add(M1(lambda g: g.lathe([(.047, 0), (0, .0008)], 'china', n=28)), X, (.050, 0, .008)); boss(m, (.050, 0, .008), [(.016, 0), (.016, .006), (.010, .010), (0, .011)], 'enamel_red', 20, 14)
    rb(m, (.044, -.055, -.082), (.048, .055, -.060), 'brass', .0015); m.tube([(.06, -.085, .03), (.06, -.085, -.05)], .0045, 'oak', 8); rb(m, (.050, -.100, .028), (.070, -.070, .042), 'steel', .003); t = lin(0, 1, 12); m.tube([(.055, -.085+.05*a, -.05-.045*np.sin(PI*a)) for a in t], .0016, 'brass', 5); [boss(m, (.044, y, z), [(.006, 0), (.004, .003), (0, .0035)], 'brass', 10, 5) for y in (-.062, .062) for z in (-.082, .082)]; m.tube([(.022, 0, .095), (.022, 0, .28)], .008, 'steel_white', 8); return m
def water_can():                                                       # brass can of hot water with a towel laid over the handle
    m = Mesh(); B = 'brass'; sl(m, [(0, .004), (.082, .004), (.086, 0), (.088, .006), (.084, .014), (.080, .05), (.076, .17), (.066, .205), (.060, .22), (.063, .226), (.060, .23), (.052, .228)], B, n=36); g = Mesh(); g.lathe([(.060, .228), (.055, .240), (.030, .252), (.008, .256), (.010, .266), (0, .272)], B, n=32); m.add(g)
    m.tube([(.072, 0, .10), (.105, 0, .135), (.135, 0, .195), (.160, 0, .235)], [.017, .013, .010, .009], B, 12); a = lin(0, PI, 15); m.tube([(0, .060*np.cos(t), .225+.135*np.sin(t)**.8) for t in a], .0052, B, 8); m.tube([(-.078, 0, .18), (-.13, 0, .17), (-.13, 0, .09), (-.082, 0, .07)], .006, B, 8)
    n = 25; Y = lin(-.15, .15, n); G = [[(x+.006*np.sin(38*y+x*40), y*.5, .362-.16*max(0, abs(y)-.03)/.12-.03*(abs(x)/.07)**2+.004*np.sin(y*60+x*25)) for y in Y] for x in lin(-.07, .07, 9)]; m.grid(G, 'linen'); m.grid(A(G)-[0, 0, .004], 'linen', flip=True); return m
def sweeper():                                                         # carpet sweeper, its handle against the wall
    m = Mesh(); W = 'mahogany'; rb(m, (.10, -.18, .035), (.36, .18, .125), W, .022); rb(m, (.095, -.185, .050), (.365, .185, .062), 'black', .004); [m.cyl((x, s*.176, .045), (x, s*.196, .045), .045, 'black', 20) for x in (.15, .31) for s in (-1, 1)]; rb(m, (.16, -.09, .124), (.30, .09, .127), 'gilt', .001); a = lin(0, PI, 13); m.tube([(.23, .165*np.cos(t), .13+.13*np.sin(t)) for t in a], .006, 'nickel', 8); m.tube([(.23, 0, .255), (.16, 0, .72), (.06, 0, 1.33)], [.012, .012, .010], 'oak', 12); m.lathe([(0, -.02), (.016, -.012), (.018, 0), (.014, .014), (0, .02)], W, (.058, 0, 1.345), 14); m.col = [(.0, -.19, 0, .37, .19, .20)]; return m
def torchere(h=1.02):                                                  # pedestal for flowers: turned shaft, tripod of scrolls
    m = Mesh(); W = 'mahogany'; sl(m, [(.026, .16), (.050, .20), (.056, .24), (.030, .29), (.022, .34), (.026, .55), (.030, .72), (.040, .80), (.048, .84), (.026, .87), (.024, .92), (.060, h-.055), (.085, h-.040)], W, n=28, k=60, ribs=None); sl(m, [(0, h-.045), (.150, h-.040), (.165, h-.030), (.168, h-.018), (.160, h-.006), (.150, h-.002), (.135, h-.006), (0, h-.006)], W, n=44, k=30)
    for a in (0, 2*PI/3, 4*PI/3): t = lin(0, 1, 12); P = [(.025+.20*u+.035*np.sin(PI*u), 0, .20-.155*u+.055*np.sin(PI*u*1.1)) for u in t]; g = Mesh(); g.tube(P, [.022-.006*u for u in t], W, 10); g.lathe([(0, .0), (.022, .006), (.026, .020), (.018, .034), (0, .040)], W, (.228, 0, 0), 14); m.add(g, rotz(a))
    m.col = [(-.15, -.15, 0, .15, .15, h)]; return m
def hall_chair():                                                      # porter's chair with a shield back bearing the company's star
    m = Mesh(); W = 'oak'; __import__('props').legs(m, .40, .38, .44, .020, W, .03); rb(m, (-.20, -.215, .44), (.20, .215, .470), W, .010); rb(m, (-.185, -.19, .395), (.185, .19, .442), W, .004); sl(m, [(0, .470), (.13, .470), (.15, .473), (.155, .4745)], W, (.0, 0, 0), 32, 10)
    Y = [(-.06, .47), (-.13, .58), (-.19, .74), (-.205, .90), (-.17, 1.00), (-.10, .985), (0, 1.05), (.10, .985), (.17, 1.00), (.205, .90), (.19, .74), (.13, .58), (.06, .47)]; lean = lambda z: -.185-.10*(z-.47)
    for e in (-1, 1): c = (lean(.78)+e*.012, 0, .78); T = [[c, (lean(a[1])+e*.012, *a), (lean(b[1])+e*.012, *b)] for a, b in zip(Y, Y[1:]+Y[:1])]; k = np.cross(A(T[3][1])-T[3][0], A(T[3][2])-T[3][0])[0]; m.tris([t if k*e > 0 else t[::-1] for t in T], W)
    m.tube([(lean(z), y, z) for y, z in Y], .015, W, 10, closed=True); g = Mesh(); R_ = [(.055 if i % 2 == 0 else .022) for i in range(10)]; P = [(r*np.sin(i*PI/5), r*np.cos(i*PI/5)) for i, r in enumerate(R_)]; g.tris([[(.008, 0, 0), (0, *P[i]), (0, *P[(i+1) % 10])] for i in range(10)], 'gilt'); k = np.cross(A(g.P[0][0][1])-g.P[0][0][0], A(g.P[0][0][2])-g.P[0][0][0])[0]
    if k < 0: g = M1(lambda h_: h_.tris([[(.008, 0, 0), (0, *P[(i+1) % 10]), (0, *P[i])] for i in range(10)], 'gilt'))
    ringt(g, (.002, 0, 0), .075, .005, 'gilt', 33, 0); m.add(g, roty(-.10), (lean(.80)+.013, 0, .80)); m.col = [(-.21, -.22, 0, .21, .22, .48), (-.26, -.21, .48, -.17, .21, 1.05)]; return m
def vent_rose(r=.16):                                                  # ceiling ventilator: pierced disc with a regulating knob
    m = Mesh(); W = 'trim_white'; g = Mesh(); sl(g, [(r+.030, 0), (r+.034, .010), (r+.020, .022), (r+.004, .026), (r-.006, .020)], W, n=48, k=20); g.lathe([(r-.004, .004), (0, .004)], 'black', n=36); [ringt(g, (0, 0, .016), q, .0042, 'brass', 41) for q in lin(.045, r-.022, 5)]; [g.tube([(.02*np.cos(a), .02*np.sin(a), .017), ((r-.002)*np.cos(a), (r-.002)*np.sin(a), .017)], .0036, 'brass', 6) for a in np.arange(12)*PI/6]; sl(g, [(.026, .012), (.026, .024), (.014, .030), (.016, .042), (.008, .050), (0, .051)], 'brass', n=24, k=20); m.add(g, rotx(PI)); return m
def register(w=.34, h=.20):                                            # brass hot-air register in the skirting
    m = Mesh(); B = 'brass'; m.box((0, -w/2+.012, .012), (.002, w/2-.012, h-.012), 'black')
    for lo, hi in (((0, -w/2, 0), (.012, w/2, .018)), ((0, -w/2, h-.018), (.012, w/2, h)), ((0, -w/2, 0), (.012, -w/2+.018, h)), ((0, w/2-.018, 0), (.012, w/2, h))): rb(m, lo, hi, B, .003)
    nx, nz = 6, 3; a, b = (w-.036)/nx, (h-.036)/nz
    for i in range(nx):
        for j in range(nz): c = (.006, -w/2+.018+(i+.5)*a, .018+(j+.5)*b); ringt(m, c, a*.46, .0026, B, 21, 0); ringt(m, c, a*.20, .0020, B, 13, 0); [m.tube([(c[0], c[1]+a*.20*np.cos(t), c[2]+a*.20*np.sin(t)), (c[0], c[1]+a*.66*np.cos(t), c[2]+a*.66*np.sin(t))], .0019, B, 5) for t in np.arange(4)*PI/2+PI/4]
    return m
RUN = 1.6
def runner(mat, edge, w=.72):                                          # a length of corridor carpet; its weave repeats so that lengths join
    m = Mesh(); h = .009; a = RUN/2; b = w/2
    for y0, y1, c in ((-b, -b+.035, mat), (-b+.035, -b+.060, edge), (-b+.060, -b+.075, mat), (-b+.075, -b+.082, edge), (-b+.082, b-.082, mat), (b-.082, b-.075, edge), (b-.075, b-.060, mat), (b-.060, b-.035, edge), (b-.035, b, mat)): m.quads([[(-a, y0, h), (a, y0, h), (a, y1, h), (-a, y1, h)]], c)
    for s in (-1, 1): Q = [(-a, s*b, h), (a, s*b, h), (a, s*(b+.006), 0), (-a, s*(b+.006), 0)]; m.quads([Q[::-1] if s < 0 else Q], mat)
    return m
def runner_end(w=.74): m = Mesh(); rb(m, (-.022, -w/2, 0), (.022, w/2, .0125), 'brass', .004); [m.lathe([(.005, .0125), (.003, .0142), (0, .0146)], 'brass', (0, y, 0), 8) for y in lin(-w/2+.04, w/2-.04, 5)]; return m
def door_mat(sd=1):                                                    # coir mat with a coloured border
    m = Mesh(); c = ('carpet_red', 'carpet_green', 'carpet_blue')[sd % 3]; rb(m, (-.21, -.33, 0), (.21, .33, .014), c, .006); rb(m, (-.165, -.285, .002), (.165, .285, .018), 'rope', .004); return m
def wall_shelf(sd=1):                                                  # rack over the basin: water bottle and tumblers in holes, tooth brushes, soap
    m = Mesh(); W = 'mahogany'; w = .44; q = r_(sd+30); rb(m, (0, -w/2, 0), (.014, w/2, .17), W, .005); [rb(m, (0, -w/2, z), (.130, w/2, z+.013), W, .003) for z in (.012, .085)]; [rb(m, (.0, s*w/2-.006, 0), (.125, s*w/2+.006, .125), W, .004) for s in (-1, 1)]; m.tube([(.127, -w/2, .128), (.127, w/2, .128)], .0035, 'brass', 8)
    g = lambda y, P, mat, x=.068: sl(m, P, mat, (x, y, .026), 24, 30); g(-.12, [(0, .002), (.040, .002), (.043, .008), (.042, .09), (.036, .115), (.016, .135), (.014, .185), (.018, .190), (.015, .191)], 'china'); [g(y, [(0, .003), (.028, .003), (.030, .0), (.033, .088), (.0315, .088), (.028, .008), (0, .007)], 'china') for y in (.0, .09)]; m.add(M1(lambda k: rb(k, (-.03, -.02, 0), (.03, .02, .022), ('curtain_green', 'bone', 'satin')[sd % 3], .009)), rotz(.3), (.07, .175, .026))
    for k in range(2): a = q.uniform(-.25, .25); m.tube([(.068, .09, .032), (.068+.05*np.sin(a), .09+.03*np.cos(k*3), .165)], .0032, 'bone', 6)
    return m
def luggage_net(w=1.25):                                               # brass rack with a net over the berth
    m = Mesh(); B = 'brass'; d = .30; z = lambda x: -.07*np.sin(PI*np.clip(x/d, 0, 1))+.05*(x/d); m.tube([(.012, -w/2, 0), (.012, w/2, 0)], .007, B, 10); m.tube([(d, -w/2, .05), (d, w/2, .05)], .009, B, 10)
    for y in lin(-w/2+.05, w/2-.05, 3): m.tube([(.0, y, -.20), (.02, y, -.19), (.16, y, -.10), (d, y, .05)], .0075, B, 8); boss(m, (0, y, -.20), [(.022, 0), (.020, .006), (0, .010)], B, 16, 8); boss(m, (0, y, 0), [(.018, 0), (.016, .008), (0, .012)], B, 16, 8)
    n = int(w/.055)
    for i in range(n):
        for s in (-1, 1): y0 = -w/2+(i+.5)*w/n; t = lin(0, 1, 7); m.tube([(d*a, np.clip(y0+s*.16*a, -w/2, w/2), z(d*a)) for a in t], .0019, 'rope', 4, caps=False)
    return m
def reading_lamp():                                                    # brass bracket lamp at the head of the bed, pleated silk shade
    m = Mesh(); B = 'brass'; boss(m, (0, 0, 0), [(.040, 0), (.042, .005), (.034, .012), (.016, .018), (.012, .028), (0, .030)], B, 28, 24); m.tube([(.025, 0, 0), (.075, 0, -.012), (.125, 0, .020), (.135, 0, .070)], .0055, B, 10); m.lathe([(.012, .070), (.013, .095), (.010, .105)], B, (.135, 0, 0), 14); a = lin(0, 2*PI, 121); m.grid([[(.135+r*(1+.035*np.cos(30*t))*np.cos(t), r*(1+.035*np.cos(30*t))*np.sin(t), z) for t in a] for r, z in ((.082, .072), (.066, .125), (.042, .178))], 'satin', closed=True); m.grid([[(.135+(r-.002)*np.cos(t), (r-.002)*np.sin(t), z) for t in a] for r, z in ((.080, .073), (.040, .178))], 'satin', closed=True, flip=True); ringt(m, (.135, 0, .178), .042, .002, B, 25); return m
def sprig():                                                           # palm cross and a print of a saint tacked over a steerage berth
    m = Mesh(); rb(m, (0, -.085, -.11), (.010, .085, .11), 'pine_old', .003); m.box((.010, -.070, -.095), (.0115, .070, .095), 'page'); rb(m, (.0110, -.030, -.060), (.0125, .030, .040), 'cloth_blue', .0005); m.add(M1(lambda g: g.lathe([(.022, 0), (0, .0008)], 'gilt', n=20)), X, (.0116, 0, .052)); m.add(M1(lambda g: g.lathe([(.013, 0), (0, .001)], 'skin', n=16)), X, (.0124, 0, .050)); [m.tube(P, .0035, 'wicker', 5) for P in ([(.014, 0, .07), (.016, .004, .16)], [(.015, -.035, .125), (.015, .035, .13)])]; return m
def wall_pocket():                                                     # cretonne hold-all with combs, letters and a brush
    m = Mesh(); q = r_(8); w = .34; m.tube([(.010, -w/2-.02, .0), (.010, w/2+.02, .0)], .007, 'oak', 8); m.box((.002, -w/2, -.46), (.006, w/2, .0), 'curtain_green'); m.tube([(.010, -w/2, 0), (.006, 0, .075), (.010, w/2, 0)], .0025, 'rope', 5)
    for k, z in enumerate((-.20, -.42)):
        n = 21; Y = lin(-w/2, w/2, n); G = [[(.008+(.030 if u < 1 else .042)*np.sin(PI*((y/w+.5)*(2+k) % 1))**.6*(.55+.45*u), y, z+.15*u) for y in Y] for u in lin(0, 1, 5)]; m.grid(G, 'curtain_red' if k else 'linen'); m.grid(A(G)-[.0015, 0, 0], 'linen', flip=True)
        for j in range(3): y = -w/2+(j+.5)*w/3+q.uniform(-.02, .02); rb(m, (.014, y-.030, z+.02), (.018, y+.030, z+.16+q.uniform(0, .05)), ('page', 'paper', 'bone')[int(q.integers(3))], .001)
    return m
WS = (1.14, 1.29, 1.44, 1.75); HS = (2.16, 2.31, 2.42, 2.46, 2.62, 2.92)  # clear widths and heights of the passages
LIB = {**{f'rail_{int(l*10):02d}': (F(handrail, l), 0, 0, (.10, l), 0) for l in RAILS}, **{f'pipe_rail_{int(l*10):02d}': (F(handrail, l, 'x', True), 0, 0, (.18, l), 0) for l in RAILS}, **{'no_'+k: (F(numeral, k), 0, 0, (.01, .02), 0) for k in DIG},
    **{f'arch_{round(w*100)}_{round(h*100)}': (F(arch, w, h), 0, 0, (.22, w), 0) for w in WS for h in HS if h > 2.4}, **{f'beam_{round(w*100)}': (F(beam, w), 0, 0, (.18, w), 0) for w in WS},
    **{'runner_'+k: (F(runner, m, e), 0, 0, (RUN, .74), 0) for k, m, e in (('red', 'carpet_red', 'blanket'), ('green', 'carpet_green', 'blanket'), ('blue', 'carpet_blue', 'blanket'))}, **{f'door_mat{"" if i < 2 else i}': (F(door_mat, i), 0, 0, (.42, .66), 0) for i in (1, 2, 3)}, **{f'wall_shelf{"" if i < 2 else i}': (F(wall_shelf, i), 0, 0, (.14, .46), 0) for i in (1, 2)},
    'num_plate': (num_plate, 0, 0, (.01, .11), 0), 'transom': (transom, 0, 0, (.04, .64), 0), 'transom2': (transom2, 0, 0, (.04, .64), 0), 'switch': (switch, 0, 0, (.07, .09), 0), 'switch2': (F(switch, 2), 0, 0, (.07, .16), 0), 'bell_push': (bell_push, 0, 0, (.02, .08), 0), 'call_board': (call_board, 0, 0, (.12, .70), 0), 'fire_alarm': (fire_alarm, 0, 0, (.08, .18), 0),
    'water_can': (water_can, 1.2, .004, (.24, .20), 1), 'sweeper': (sweeper, 4, .012, (.38, .40), 1), 'torchere': (torchere, 9, .016, (.46, .46), 1), 'hall_chair': (hall_chair, 8, .012, (.50, .46), 1), 'vent_rose': (vent_rose, 0, 0, (.40, .40), 0), 'register': (register, 0, 0, (.02, .36), 0), 'runner_end': (runner_end, 0, 0, (.05, .74), 0),
    'luggage_net': (luggage_net, 0, 0, (.32, 1.30), 0), 'reading_lamp': (reading_lamp, 0, 0, (.22, .17), 0), 'sprig': (sprig, 0, 0, (.02, .18), 0), 'wall_pocket': (wall_pocket, 0, 0, (.06, .40), 0)}
if __name__ == '__main__': __import__('props').write(LIB)
