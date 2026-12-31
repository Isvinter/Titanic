"""Sixth set: the commonest small things made anew with care (boots, towels, suitcases, laid tables, coats, slippers, sacks) and the bronze cherub, sculpted. Conventions and LIB as in props.py."""
import numpy as np
from meshlib import *
from props import rb, cushion, legs, PI
from details import slab
from details3 import ring, X_
from sculpt import brick, cap, ell, chain, melt, cut, both, plane, folds, net, turn
import sculpt
import labels as LB
q_ = np.random.default_rng
F = lambda f, *a, **k: (lambda: f(*a, **k))
# ---- footwear
def boot(mat='leather_black', heel=.028, shaft=.235, buttons=False, w=1.):
    m = Mesh(); up = melt(.022, cap((.135, 0, .046), (.05, 0, .064), .037, .043), cap((.05, 0, .064), (-.03, 0, .125), .043, .043), ell((-.052, 0, .060), (.045, .036, .046)), cap((-.045, 0, .10), (-.050, 0, shaft), .042, .049)); sq = lambda p: up(p*[1, 1/w, 1])*min(1, w)
    f = cut(both(sq, plane((0, 0, -1), -.018)), plane((0, 0, -1), -shaft), .004); f = both(sq, plane((0, 0, -1), -.018)); f = both(f, plane((-.10, 0, 1), shaft), .004); f = cut(f, melt(.01, cap((-.044, 0, .13), (-.0505, 0, shaft), .026, .0365), cap((-.0505, 0, shaft), (-.053, 0, .40), .0365, .040)), .002)
    net(m, f, (-.115, -.062, .012), (.185, .062, shaft+.02), .0065, mat); t = np.linspace(0, 2*PI, 41); hw = lambda x: .0445*w*np.interp(x, [-.098, -.085, -.05, 0, .06, .11, .15, .178, .186], [0, .60, .84, .78, .93, 1.02, .86, .42, 0]); X = np.linspace(-.098, .186, 23); R = [(x, hw(x)) for x in X]+[(x, -hw(x)) for x in X[::-1]]
    m.grid([[(x, y, z) for x, y in R] for z in (.006, .020)], 'black', flip=True); m.grid([[(.044+(x-.044)*k, y*k, .006) for x, y in R] for k in (1, .02)], 'black'); m.grid([[(.044+(x-.044)*k, y*k, .020) for x, y in R] for k in (1, .02)], 'black', flip=True); H = [(x, y) for x, y in R if x < -.018]; H = H+H[:1]; m.grid([[(x*.96, y*.96, z) for x, y in H] for z in (0, heel*.6)], 'black', flip=True); m.tris([[(-.055, 0, 0), (*H[i+1], 0), (*H[i], 0)] for i in range(len(H)-1)], 'black')
    n = 6
    if buttons:
        for i in range(8): z = .085+(shaft-.10)*i/7; x = np.interp(z, [.08, .12, .15, .24], [.035, .002, -.012, -.010]); m.lathe([(0, 0), (.0045, .001), (.0035, .004), (0, .005)], 'brass', (x, .040*w, z), 8)
    else:
        P = [(np.interp(u, [0, .35, 1], [.075, .010, -.002]), np.interp(u, [0, .35, 1], [.106, .160, shaft-.012])) for u in np.linspace(0, 1, n)]
        for i, (x, z) in enumerate(P):
            for s in (-1, 1): m.lathe([(0, 0), (.0035, .0005), (.0035, .002), (0, .003)], 'brass', (x-.004, s*.016, z-.003), 7)
            if i+1 < n: a, b = P[i+1]; [m.tube([(x+.001, s*.016, z), ((x+a)/2+.006, 0, (z+b)/2+.002), (a+.001, -s*.016, b)], .0019, 'black', 4) for s in (-1, 1)]
        x, z = P[-1]; [m.tube([(x, s*.004, z), (x+.018, s*.022, z-.005), (x+.020, s*.034, z-.022), (x+.012, s*.022, z-.028), (x+.004, s*.004, z-.002)], .0018, 'black', 4) for s in (-1, 1)]
    return m
def pair(b, gap=.115, a=(.07, -.09), dx=.02): m = Mesh(); g = b(); m.add(g, rotz(a[0]), (0, -gap/2, 0)); m.add(g, rotz(a[1]), (dx, gap/2, 0)); return m
def fallen_boots(): m = Mesh(); g = boot('leather_brown', .032, .22, True, .88); m.add(g, rotz(.2), (0, -.07, 0)); m.add(g, rotz(-.7)@rotx(PI/2), (.02, .09, .045)); return m
def slippers():
    m = Mesh(); b = Mesh(); f = both(melt(.03, ell((.075, 0, .022), (.068, .046, .040)), ell((-.055, 0, .012), (.075, .036, .020))), plane((0, 0, -1), -.010)); f = cut(f, melt(.015, ell((-.040, 0, .050), (.085, .031, .036)), ell((.045, 0, .030), (.070, .036, .026))), .003); net(b, f, (-.14, -.055, .004), (.15, .055, .068), .005, 'blanket_red')
    t = np.linspace(0, 2*PI, 37); O = [(.005+.135*np.cos(a), .040*np.sin(a)*(1+.18*np.cos(a))) for a in t]; b.grid([[(x, y, z) for x, y in O] for z in (0, .012)], 'leather_brown', closed=True); b.grid([[(.005+(x-.005)*k, y*k, .012) for x, y in O] for k in (1, .02)], 'blanket', closed=True); b.lathe([(0, 0), (.012, .001), (.010, .008), (0, .010)], 'gold', (.075, 0, .058), 10)
    m.add(b, rotz(.10), (0, -.06, 0)); m.add(b, rotz(-.16), (.02, .06, 0)); return m
# ---- linen
def towel(m, y, w, front, back, x=.07, z=.0, r=.011, sd=0, band=None, seg=17):                     # over a rail along y
    r_ = q_(sd); ph = r_.uniform(0, 6, 3); u = np.linspace(-1, 1, seg); rows = [(-r-.002, -back*(1-k)) for k in np.linspace(0, .97, 7)]+[(r*np.cos(a)*1.05, r*np.sin(a)*1.05) for a in np.linspace(PI, 0, 7)]+[(r+.002, -front*k) for k in np.linspace(.03, 1, 11)]; G = []
    for dx, dz in rows: k = min(1, max(0, -dz/.35)); s = np.sign(dx) if dz < 0 else 0; G.append([(x+dx+s*k*(.010+.008*np.sin(5*v+ph[0])+.005*np.sin(11*v+ph[1])), y+w/2*v*(1-.05*k)+.006*k*np.sin(3*dz*9+ph[2]), z+dz-.012*k*np.cos(v*2+ph[1])*(1 if dz < -.3 else 0)) for v in u])
    G = A(G); m.grid(G, 'linen'); hem = lambda R: m.tube(R, .0028, 'linen', 5); hem(G[-1]); hem(G[0])
    if band:
        for i in (-3,): B = G[i-1:i+1 or None].copy(); B = np.stack([B[0]*(1-t)+B[1]*t for t in (.15, .75)]); B[..., 0] += .0016; m.grid(B, band)
def towels(sd=1, band='wool_navy'):
    m = Mesh(); [(m.lathe([(0, 0), (.020, 0), (.022, .004), (.012, .008), (0, .010)], 'brass', n=12) if 0 else None, m.cyl((0, s*.27, 0), (.012, s*.27, 0), .020, 'brass', 14), m.cyl((.01, s*.27, 0), (.07, s*.27, 0), .006, 'brass', 8), m.lathe([(0, -.012), (.011, -.006), (.011, .006), (0, .012)], 'brass', (.07, s*.285, 0), 10)) for s in (-1, 1)]; m.cyl((.07, -.285, 0), (.07, .285, 0), .0075, 'brass', 10)
    towel(m, -.125, .215, .50, .40, sd=sd, band=band); towel(m, .125, .20, .40, .36, sd=sd+7, band=band); return m
def cloth_top(m, l, w, h, drop=.31, r=.03, sd=3):                                                   # white cloth: falls straight along the sides, in cones at the corners
    P, N, C = [], [], []; hx, hy = l/2+.004, w/2+.004
    for cx, cy, a0 in ((hx-r, hy-r, 0), (-hx+r, hy-r, PI/2), (-hx+r, -hy+r, PI), (hx-r, -hy+r, 1.5*PI)):
        for a in np.linspace(0, PI/2, 9): n = (np.cos(a0+a), np.sin(a0+a)); P.append((cx+r*n[0], cy+r*n[1])); N.append(n); C.append((a-PI/4)*r)
        L = (2*hy-2*r) if a0 in (PI/2, 1.5*PI) and 0 else None; n = N[-1]; q = (P[-1][0], P[-1][1]); ln = 2*(hx-r) if abs(n[1]) > .5 else 2*(hy-r); d = (-n[1], n[0]); k = max(6, int(ln/.035))
        for i in range(1, k): s = ln*i/k; P.append((q[0]+d[0]*s, q[1]+d[1]*s)); N.append(n); C.append(min(s, ln-s)+PI/4*r)
    P, N, C = A(P+P[:1]), A(N+N[:1]), abs(A(C+C[:1])); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); S = s[-1]; q = q_(sd); ph = q.uniform(0, 6, 3); k1, k2 = round(S/.33), round(S/.19); wave = .6*np.sin(2*PI*k1*s/S+ph[0])+.4*np.sin(2*PI*k2*s/S+ph[1]); c = np.exp(-(C/.075)**2); pinch = np.exp(-((C-.125)/.05)**2); G = []
    for t in np.linspace(0, 1, 12): o = .004*min(1, t*8)+.016*t+.011*t*wave*(1-c)+.085*t**1.25*c-.026*t*pinch; z = h+.004-(drop*(1+.34*c))*t-(0 if t else 0); G.append(np.column_stack([P+N*o[:, None], z]))
    G = A(G); top = [np.column_stack([P*k, np.full(len(P), h+.0045)]) for k in (.02, .5, .9, 1)]; m.grid(np.concatenate([top, G[1:]]), 'linen', flip=True); m.tube(G[-1], .0022, 'linen', 4)
def fork(m, x, y, z, f, l=.19): Y = lambda t: y+f*(l/2-l*t); m.grid([[(x+e*w, Y(t), z+.0015+h_) for e in (-1, 0, 1)] for t, w, h_ in ((0, .003, .001), (.05, .0075, .002), (.3, .0035, .003), (.55, .003, .005), (.68, .009, .003), (.76, .011, .002))], 'silver', flip=f > 0); [m.tube([(x+e*.0033*1.0, Y(.75), z+.0035), (x+e*.0033, Y(.9), z+.004), (x+e*.0033, Y(1), z+.007)], .0013, 'silver', 4) for e in (-3, -1, 1, 3)]
def knife(m, x, y, z, f, l=.215): Y = lambda t: y+f*(l/2-l*t); m.tube([(x, Y(t), z+.004) for t in (0, .04, .25, .42)], [.004, .006, .0052, .0045], 'china', 7); m.grid([[(x-.0055*a, Y(t), z+.002), (x+.0045*b, Y(t), z+.0035), (x+.0075*b, Y(t), z+.002)] for t, a, b in ((.42, .8, .8), (.5, 1, 1), (.9, 1, 1), (.97, .9, .6), (1, .6, .1))], 'silver', flip=f > 0)
def spoon(m, x, y, z, f, l=.185): Y = lambda t: y+f*(l/2-l*t); m.grid([[(x+e*w, Y(t), z+.002+h_+abs(e)*d) for e in (-1, -.5, 0, .5, 1)] for t, w, h_, d in ((0, .003, .001, 0), (.05, .008, .002, 0), (.3, .0035, .003, 0), (.62, .003, .006, 0), (.70, .012, .002, .004), (.82, .0185, .0, .006), (.94, .013, .002, .004), (1, .002, .005, 0))], 'silver', flip=f > 0)
def dining_table(l=1.9, w=.95):
    m = Mesh(); h = .74; legs(m, w, l, h-.05, .035, 'oak', .10); rb(m, (-l/2+.08, -w/2+.08, h-.12), (l/2-.08, w/2-.08, h-.03), 'oak'); cloth_top(m, l, w, h)
    for x in np.linspace(-l/2+.35, l/2-.35, 3 if l > 1.8 else 2):
        for s in (-1, 1): y = s*(w/2-.165); z = h+.005; fork(m, x-s*.158, y, z, s); fork(m, x-s*.182, y+s*.004, z, s, .17); knife(m, x+s*.158, y, z, s); knife(m, x+s*.180, y+s*.004, z, s, .19); spoon(m, x+s*.203, y+s*.006, z, s)
    m.col = [(-l/2, -w/2, h-.10, l/2, w/2, h+.004)]+[(sx*(l/2-.14)-.03, sy*(w/2-.14)-.03, 0, sx*(l/2-.14)+.03, sy*(w/2-.14)+.03, h) for sx in (-1, 1) for sy in (-1, 1)]; return m
def dplate():                                                          # plate with gilt line and a napkin folded as a mitre
    m = Mesh(); m.lathe([(0, .003), (.07, 0), (.085, .004), (.125, .02), (.125, .024), (.08, .009), (0, .009)], 'china', n=30); m.lathe([(.1105, .0185), (.1155, .0213), (.1165, .0213)], 'gilt', n=30); t = np.linspace(0, 2*PI, 33); H = .036+.082*abs(np.cos(t))**1.7; g = Mesh()
    G = [[((.026+.010*k-.012*k*abs(np.cos(a))**2)*np.cos(a), (.050-.006*k+.008*np.sin(k*PI))*np.sin(a), .008+hh*k) for a, hh in zip(t, H)] for k in np.linspace(0, 1, 7)]; g.grid(G, 'linen', closed=True); g.tube(G[-1], .0016, 'linen', 4, closed=True); B = [[((.0275+.010*k)*np.cos(a), (.0525-.004*k)*np.sin(a), .009+(.030+.012*np.sin(a*2+.6))*k) for a in t] for k in (0, .5, 1)]; g.grid(B, 'linen', closed=True); m.add(g, rotz(.12)); return m
# ---- luggage
def suitcase(hide='hide_tan', edge='hide_dark', straps=True, tag=True, l=.64, h=.41, d=.19, label=(('wanted', -.02, .14, .17, .05), ('hotel1', .10, .27, .13, -.12))):
    m = Mesh(); y, x = l/2, d/2; rb(m, (-x, -y, .004), (.012, y, h), hide, .016); rb(m, (.015, -y, .004), (x, y, h), hide, .016); rb(m, (.006, -y+.004, .008), (.022, y-.004, h-.004), edge, .003)
    for sy in (-1, 1):
        for z0, z1 in ((0, .055), (h-.051, h+.004)):
            for a, b in ((-x-.003, .011), (.016, x+.003)): rb(m, (a, min(sy*(y-.05), sy*(y+.003)), z0+.001), (b, max(sy*(y-.05), sy*(y+.003)), z1), edge, .014)
    for sy in (-1, 1):
        rb(m, (-.012, sy*.125-.022, h-.002), (.040, sy*.125+.022, h+.006), 'brass', .002); rb(m, (.018, sy*.125-.013, h+.004), (.036, sy*.125+.013, h+.011), 'brass', .003); m.cyl((.030, sy*.125, h+.010), (.030, sy*.125, h+.013), .005, 'black', 8); m.tube([(.003, sy*.082, h), (.003, sy*.082, h+.014), (.003, sy*.066, h+.014), (.003, sy*.066, h)], .003, 'brass', 6)
        if straps:
            yy = sy*.215; w = .016; loop = [(-x-.004, h*.0), (-x-.004, h+.005), (x+.004, h+.005), (x+.004, 0), (-x-.004, 0)]
            for (a, b), (c, e) in zip(loop, loop[1:]): rb(m, (min(a, c)-.002, yy-w, max(0, min(b, e)-.001)), (max(a, c)+.002, yy+w, max(b, e)+.002), edge, .0015)
            rb(m, (x+.005, yy-w-.006, h*.62), (x+.010, yy+w+.006, h*.62+.045), 'brass', .002); rb(m, (x+.007, yy-w+.003, h*.62+.006), (x+.012, yy+w-.003, h*.62+.039), edge, .001); m.cyl((x+.011, yy, h*.62+.004), (x+.013, yy, h*.62+.040), .0025, 'brass', 6)
    t = np.linspace(0, PI, 13); m.tube([(.003, -.074*np.cos(a), h+.012+.040*np.sin(a)**.6) for a in t], [.007+.004*np.sin(a) for a in t], edge, 9)
    for n, a, b, c, t in label: LB.stick(m, (x+.001, a, b), (1, 0, 0), c, n, t)
    if tag: m.tube([(.003, .05, h+.045), (.03, .07, h+.02), (x+.012, .08, h-.02)], .0012, 'rope', 4); g = Mesh(); rb(g, (-.0008, -.022, -.075), (.0008, .022, 0), 'kraft', .0004); m.add(g, rotx(.10), (x+.013, .08, h-.02))
    return m
def suitcase2(): return suitcase('hide_dark', 'leather_black', False, True, .58, .37, .17, (('cabin', -.13, .13, .17, -.05), ('hotel2', .12, .11, .14, .10), ('hotel3', -.02, .25, .13, .04)))
def suitcase3(): return suitcase('canvas', 'hide_tan', True, False, .66, .42, .20, (('initials3', 0, .30, .24, 0), ('notwanted', .04, .15, .18, .08)))
# ---- clothes on hooks
def coat(mat='wool_black', but='black', long=1.05, collar=None, belt=False, sd=1):
    m = Mesh(); a = np.linspace(-PI/2, PI/2, 41); q = q_(sd); ph = q.uniform(0, 6, 2); G = []
    for z, w, d in ((-.02, .05, .05), (.0, .075, .062), (.03, .13, .075), (.06, .175, .085), (.10, .20, .10), (.18, .205, .115), (.30, .198, .122), (.45, .190, .122), (.60, .202, .130), (.75, .218, .138), (.90, .234, .146), (1.05, .250, .152)):
        z = z*long/1.05 if z > .3 else z; k = max(0, z-.35)/.7; G.append([(.02+d*(.55+.45*np.cos(t))*(1+(.03+.10*k)*np.sin(8*t+ph[0]+z*2)+.05*k*np.sin(15*t+ph[1])), w*np.sin(t)*(1+.03*k*np.sin(9*t)), -z-.012*k*np.sin(8*t+ph[0])) for t in a])
    m.grid(G, mat, flip=True); m.tube(G[-1], .004, mat, 5)
    for s in (-1, 1): P = [(.06, s*.14, -.05), (.072, s*.185, -.10), (.09, s*.214, -.20), (.108, s*.224, -.33), (.122, s*.216, -.46), (.132, s*.200, -.58), (.134, s*.197, -.62)]; m.tube(P, [.035, .053, .055, .051, .047, .045, .046], mat, 16); m.tube([(P[-2][0], P[-2][1], -.57), (P[-1][0], P[-1][1], -.63)], [.049, .050], collar or mat, 16)
    front = lambda y, z: (.02+np.interp(z, [.0, .03, .06, .10, .18, .30, .45, .60, .75, 1.05], [.062, .075, .085, .10, .115, .122, .122, .130, .138, .152])*(.55+.45*np.sqrt(max(0, 1-(y/.215)**2)))*1.0+.006, y, -z); cm = collar or mat
    for s in (-1, 1): L = [front(s*.012, .30), front(s*.045, .20), front(s*.078, .12), front(s*.070, .05), front(s*.055, .0)]; I = [front(s*.006, .29), front(s*.010, .20), front(s*.018, .12), front(s*.026, .05), front(s*.034, .0)]; Q = A([[A(p)+[.007, 0, 0] for p in L], [A(p)+[.010, 0, 0] for p in I]]); m.grid(Q, cm); m.grid(Q, cm, flip=True); m.tube([A(p)+[.006, 0, 0] for p in L], .0035, cm, 5); m.box((front(s*.12, .52)[0]-.02, s*.12-.055, -.545), (front(s*.12, .52)[0]+.004, s*.12+.055, -.50), mat)
    m.tube([(.028, -.07, .012), (.045, -.05, .028), (.050, 0, .032), (.045, .05, .028), (.028, .07, .012)], .016, cm, 8); m.tube([front(.004, z) for z in np.linspace(.29, long-.02, 9)], .0022, mat, 4)
    for z in (.33, .43, .53, .63): p = front(.022, z); m.cyl((p[0]+.001, p[1], p[2]), (p[0]+.006, p[1], p[2]), .010, but, 12)
    if belt: m.grid([[(.02+.130*(.55+.45*np.cos(t))*1.07, .200*np.sin(t), z) for t in a] for z in (-.475, -.43)], mat); [m.tube([(.02+.131*(.55+.45*np.cos(t))*1.07, .201*np.sin(t), z) for t in a], .004, mat, 5) for z in (-.475, -.43)]; rb(m, (.146, -.02, -.482), (.154, .02, -.424), 'brass', .002)
    m.tube([(0, 0, .03), (.05, 0, .02), (.06, 0, .06)], .006, 'brass', 6); return m
def oilskin(): return coat('oilskin', 'black', .95, None, False, 5)
# ---- sacks
def flour_sack(m, M, t, r, l=.86, w=.48, h=.21, kind=None, K=('flour', 'sugar', 'rice', 'coffee', 'potatoes', 'southampton')):                       # lying sack: sagging, a stitched mouth with two ears
    a = np.linspace(-1, 1, 15); b = np.linspace(0, 2*PI, 33); ph = r.uniform(0, 6, 4); G = []
    for u in a: k = (1-abs(u)**5)**.5*.94+.06; e = abs(u)**3; G.append([(l/2*u, w/2*(1-.10*e)*np.sign(np.cos(t_))*abs(np.cos(t_))**.62*(1+.03*np.sin(5*u+ph[0])), h*.5+h/2*k*np.sign(np.sin(t_))*abs(np.sin(t_))**.75*(1+.05*np.sin(4*u+3*t_+ph[1]))-(.0)) for t_ in b])
    g = Mesh(); g.grid(G, 'sackcloth', flip=False, closed=True); y = np.linspace(-w*.44, w*.44, 15)
    for s in (-1, 1): g.tube([(s*(l/2+.004+.006*np.sin(9*q+ph[2])), q, h*.5+.008*np.sin(14*q+ph[3])) for q in y], .009, 'sackcloth', 6); [g.lathe([(0, 0), (.022, .012), (.018, .045), (.026, .070), (0, .074)], 'sackcloth', n=9) if 0 else g.tube([(s*l/2*.97, e*w*.43, h*.5), (s*(l/2+.035), e*w*.50, h*.5+.012), (s*(l/2+.060), e*w*.53, h*.5-.004)], [.030, .017, .024], 'sackcloth', 8) for e in (-1, 1)]
    r.random() < .8 and LB.drape(g, (0, 0, h), (0, 0, 1), w*.86, K[kind if kind is not None else r.integers(len(K))], 0 if r.random() < .5 else PI)
    [LB.drape(g, (s*0, s*w*.5, h*.5), (0, s, 0), w*.36, 'southampton') for s in (-1, 1)] if 0 else None; m.add(g, M, t)
def sack_pile(sd=4, mail=False):
    m = Mesh(); r = q_(sd)
    for k in range(5):
        n = 5-k//2
        for i in range(n):
            for j in range(2): x, y = (j-.5)*.98+r.uniform(-.04, .04), (i-(n-1)/2)*.475+r.uniform(-.03, .03); flour_sack(m, rotz((0 if j else PI)+r.uniform(-.09, .09)), (x, y, .185*k), r, kind=None if mail else (0, 0, 0, 0, 4)[k], **(dict(K=('royalmail', 'usmail', 'royalmail', 'registered')) if mail else {}))
    m.col = [(-1.0, -1.2, 0, 1.0, 1.2, .55), (-1.0, -.95, 0, 1.0, .95, 1.0)]; return m
def mailbag(sd=1, lying=False):                                        # stamped canvas bag with its label at the neck
    m = __import__('props').sack('sackcloth', sd, lying)
    if lying: LB.drape(m, (.02, 0, .45), (0, 0, 1), .34, ('usmail', 'royalmail')[sd % 2], PI/2)
    else: LB.drape(m, (.26, 0, .33), (1, 0, 0), .34, 'royalmail'); LB.drape(m, (-.26, 0, .33), (-1, 0, 0), .32, 'usmail' if sd % 2 else 'registered'); g = Mesh(); rb(g, (-.001, -.045, -.05), (.001, .045, 0), 'kraft', .0005); LB.stick(g, (.001, 0, -.025), (1, 0, 0), .088, 'mailtag'); m.add(g, roty(-.5), (.115, .02, .725))
    return m
def trunk2(kind=0):                                                    # steamer trunk with stickers and initials
    m = __import__('props').trunk(); S = ((('cabin', -.315, .30, .22, .03), ('hotel1', .315, .20, .20, -.1), ('wanted', .31, .40, .20, .06)), (('initials3', 0, .20, .24, 0), ('notwanted', -.315, .34, .22, -.05), ('hotel2', .32, .32, .21, .09)), (('hotel3', -.315, .22, .21, .08), ('wanted', .315, .33, .22, -.04)))[kind]
    for n, y, z, w, t in S: LB.stick(m, (.271, y, z), (1, 0, 0), w, n, t); LB.stick(m, (-.271, -y, z), (-1, 0, 0), w, n, -t)
    LB.stick(m, (0, .315, .5605), (0, 0, 1), .22, 'hotel2', .3); return m
def crate2(kind=0):
    m = __import__('props').crate(); K = (('southampton', 'number'), ('fragile', 'sideup'), ('machinery', 'newyork'), ('wine', 'fragile'))[kind]
    for i, n in enumerate(((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))): LB.stick(m, (n[0]*.402, n[1]*(.402+.024*0), .32), n, .54, K[i % 2])
    return m
# ---- motor car
def renault():                                                         # 35 hp coupe de ville of 1912: sloping bonnet with the radiator behind it, open driver's seat, closed cabin. Front +x
    m = Mesh(); C, K, B = 'car_red', 'car_black', 'brass'; r = q_(3); t = np.linspace(0, 2*PI, 37)
    def skin(G, mat, both=False): G = A(G, float); m.grid(G, mat); m.grid(G, mat, flip=True)
    for x in (-1.42, 1.46):                                             # artillery wheels on leaf springs
        for s in (-1, 1):
            c = A([x, s*.68, .42]); m.tube([c+[.375*np.cos(a), 0, .375*np.sin(a)] for a in t[:-1]], .047, 'car_tyre', 12, closed=True); m.tube([c+[.322*np.cos(a), 0, .322*np.sin(a)] for a in t[:-1]], .021, 'car_cream', 8, closed=True)
            for a in np.arange(12)*PI/6: d = A([np.cos(a), 0, np.sin(a)]); m.tube([c+d*.05, c+d*.15, c+d*.31], [.021, .016, .013], 'car_cream', 7)
            g = Mesh(); g.lathe([(0, -.07), (.075, -.065), (.080, -.02), (.080, .02), (.050, .055), (.040, .095), (.022, .105), (0, .107)], B, n=20); [g.cyl((.062*np.cos(a), .062*np.sin(a), .02), (.062*np.cos(a), .062*np.sin(a), .034), .007, 'steel', 6) for a in np.arange(8)*PI/4]; m.add(g, rotx(-s*PI/2), c)
            for k in range(5): L = .46-.075*k; m.tube([(x+u*L, s*.44, .50+.014*k-.075*(1-u*u)*(1-.0*k)+.06) for u in np.linspace(-1, 1, 9)], .0085, 'black', 5)
        m.cyl((x, -.62, .42), (x, .62, .42), .028, 'steel_dark', 12)
    g = Mesh(); g.lathe([(0, -.13), (.06, -.13), (.13, -.06), (.13, .06), (.06, .13), (0, .13)], 'steel_dark', n=20); m.add(g, rotx(PI/2), (-1.42, 0, .42)); m.cyl((-1.32, 0, .44), (.4, 0, .60), .026, 'steel_dark', 10)
    for s in (-1, 1):
        rb(m, (-1.95, s*.40-.03, .56), (1.85, s*.40+.03, .66), K, .008); m.tube([(1.80, s*.40, .61), (1.98, s*.40, .56), (2.02, s*.40, .50)], .024, K, 8)
        P = [(1.99, .60), (1.93, .80), (1.76, .945), (1.52, .985), (1.27, .945), (1.06, .80), (.90, .58), (.72, .435), (.55, .40), (-.65, .40), (-.82, .47), (-.93, .66), (-1.10, .87), (-1.36, .965), (-1.62, .925), (-1.82, .78), (-1.93, .58)]
        from scipy.interpolate import PchipInterpolator as pc; u = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(A(P), axis=0).T))]); v = np.linspace(0, u[-1], 90); X, Z = pc(u, A(P)[:, 0])(v), pc(u, A(P)[:, 1])(v)   # mudguards sweeping into the running board
        skin([[(x, s*(.52+e), z+dz) for x, z in zip(X, Z)] for e, dz in ((0, -.03), (.005, 0), (.10, .012), (.20, .012), (.285, -.004), (.295, -.035))], K); m.tube([(x, s*.815, z-.035) for x, z in zip(X, Z)], .007, B, 5)
        [m.box((-.55, s*(.56+.045*k)-.004, .412), (.55, s*(.56+.045*k)+.004, .420), B) for k in range(5)]
        skin([[(x, s*.44, z) for x in (-.65, .6)] for z in (.42, .62)], K)
    S = []                                                              # coal-scuttle bonnet: low at the nose, bevelled top
    for x, w, z0, z1, h in ((1.90, .20, .66, .72, .75), (1.84, .27, .62, .80, .86), (1.70, .315, .61, .92, 1.00), (1.35, .335, .61, 1.01, 1.115), (.86, .345, .61, 1.07, 1.19)): S.append([(x, y, z) for y, z in ((-w, z0), (-w, (z0+z1)/2), (-w, z1-.02), (-w*.96, z1+.01), (-w*.60, h-.015), (-w*.5, h), (0, h+.012), (w*.5, h), (w*.60, h-.015), (w*.96, z1+.01), (w, z1-.02), (w, (z0+z1)/2), (w, z0))])
    m.grid(S, C); m.tris([[S[0][6], S[0][k+1], S[0][k]] for k in range(12)], C); m.tris([[S[0][6], S[0][k], S[0][k+1]] for k in range(12)], C); m.tube([(x, 0, z) for x, z in ((1.89, .765), (1.70, 1.015), (1.35, 1.13), (.86, 1.205))], .008, B, 6)
    for s in (-1, 1): [m.box((1.05+.075*k, min(s*.340, s*.349), .74), (1.075+.075*k, max(s*.340, s*.349), .93), K) for k in range(7)]; [m.tube([(x, s*.352, .70), (x, s*.365, .74), (x, s*.352, .78)], .008, B, 6) for x in (.97, 1.64)]
    rb(m, (.72, -.50, .62), (.86, .50, 1.24), B, .05); [m.box((.865, y-.004, .68), (.872, y+.004, 1.16), 'black') for y in np.concatenate([np.linspace(-.47, -.37, 6), np.linspace(.37, .47, 6)])]; m.lathe([(0, 0), (.035, 0), (.040, .02), (.022, .045), (.026, .06), (0, .07)], B, (.79, 0, 1.24), 16)   # radiator behind the engine
    rb(m, (.60, -.56, .60), (.72, .56, 1.26), 'mahogany', .02); D3 = __import__('details3').dial; g = Mesh(); D3(g, (0, 0, 0), .045); m.add(g, rotz(PI), (.60, -.15, 1.12)); m.box((-.40, -.56, .60), (.62, .56, .64), 'mahogany')
    m.tube([(.62, .24, .82), (.34, .24, 1.16)], .018, B, 8); g = Mesh(); g.tube([(.19*np.cos(a), .19*np.sin(a), 0) for a in t[:-1]], .013, 'mahogany', 8, closed=True); [g.tube([(0, 0, -.02), (.19*np.cos(a), .19*np.sin(a), 0)], .008, B, 6) for a in (.5, 2.6, 4.7)]; m.add(g, roty(-.69), (.33, .24, 1.17)); [m.tube([(.42+.05*k, .60, .62), (.36+.05*k, .62, 1.02)], [.011, .009], B, 8) for k in range(2)]
    rb(m, (-.36, -.54, .64), (.06, .54, .86), C, .02); cushion(m, (-.36, -.53, .84), (.10, .53, 1.00), 'leather_green'); cushion(m, (-.40, -.53, .96), (-.28, .53, 1.42), 'leather_green')
    for s in (-1, 1):                                                   # cabin side: curved lower panel, waist moulding, door, windows
        W = [(-1.70, .60), (-1.66, .56), (-.42, .56), (-.40, .60)]; prof = ((.60, .52), (.70, .59), (.85, .635), (1.05, .645), (1.17, .64)); skin([[(x, s*w, z) for x in np.linspace(-1.72, -.40, 9)] for z, w in prof], C); rb(m, (-1.735, min(s*.63, s*.655), 1.155), (-.39, max(s*.63, s*.655), 1.19), K, .006)
        for x0, x1 in ((-1.735, -1.69), (-1.17, -1.11), (-.45, -.39)): rb(m, (x0, min(s*.605, s*.645), 1.18), (x1, max(s*.605, s*.645), 1.93), K, .006)
        rb(m, (-1.73, min(s*.60, s*.65), 1.88), (-.39, max(s*.60, s*.65), 1.97), K, .008); m.quads([[(x0, s*.625, 1.19), (x1, s*.625, 1.19), (x1, s*.625, 1.89), (x0, s*.625, 1.89)][::s] for x0, x1 in ((-1.69, -1.17), (-1.11, -.45))], 'crystal'); [m.tube([(x, s*.648, z) for z in (.62, .85, 1.16)], .004, K, 4) for x in (-1.12, -.44)]; m.tube([(-1.03, s*.655, 1.07), (-1.03, s*.69, 1.07), (-.93, s*.69, 1.07)], .009, B, 7)
        g = Mesh(); rb(g, (-.055, -.045, -.10), (.055, .045, .10), B, .012); g.box((.056, -.032, -.075), (.058, .032, .075), 'glassy'); g.box((-.04, s*.046-.001, -.075), (.04, s*.046+.001, .075), 'glassy'); g.lathe([(.04, .10), (.028, .14), (.012, .17), (0, .19)], B, n=12); m.add(g, None, (-.33, s*.70, 1.38)); m.tube([(-.38, s*.645, 1.33), (-.33, s*.70, 1.27)], .010, B, 6)      # carriage lamp
        c = (1.72, s*.56, .98); g = Mesh(); g.lathe([(0, -.13), (.05, -.125), (.09, -.08), (.115, .0), (.118, .05), (.128, .055), (.128, .075), (.108, .078)], B, n=28); g.lathe([(0, .055), (.108, .060)], 'glassy', n=28); g.cyl((0, 0, -.02), (0, 0, .03), .018, 'porcelain', 10); m.add(g, roty(PI/2), c); m.lathe([(.035, .10), (.030, .15), (0, .17)], B, c, 12); m.tube([(1.72, s*.56, .87), (1.72, s*.50, .72), (1.72, s*.42, .64)], .014, B, 8)
    skin([[(-1.72-.03*np.sin(PI*(z-.6)/.6), y, z) for y in np.linspace(-.60, .60, 7)] for z in np.linspace(.60, 1.17, 6)], C); rb(m, (-1.75, -.62, 1.155), (-1.70, .62, 1.19), K, .006); [rb(m, (-1.74, y0, 1.18), (-1.69, y1, 1.93), K, .006) for y0, y1 in ((-.64, -.36), (.36, .64))]; rb(m, (-1.74, -.64, 1.78), (-1.69, .64, 1.97), K, .006); m.quad((-1.71, .36, 1.19), (-1.71, -.36, 1.19), (-1.71, -.36, 1.79), (-1.71, .36, 1.79), 'crystal')
    m.box((-.44, -.62, .60), (-.40, .62, 1.18), C); [rb(m, (-.44, y0, 1.17), (-.40, y1, 1.93), K, .005) for y0, y1 in ((-.62, -.57), (-.02, .02), (.57, .62))]; m.quad((-.42, -.57, 1.18), (-.42, .57, 1.18), (-.42, .57, 1.92), (-.42, -.57, 1.92), 'crystal'); m.box((-1.70, -.58, .62), (-.44, .58, .66), 'carpet_red')
    cushion(m, (-1.66, -.56, .80), (-1.12, .56, 1.00), 'leather_red'); cushion(m, (-1.70, -.56, .98), (-1.54, .56, 1.58), 'leather_red'); m.box((-1.66, -.55, .64), (-1.16, .55, .82), 'leather_red')
    skin([[(x, y, 1.985+.055*(1-(y/.68)**2)-.012*((x+.5)/1.3)**2) for y in np.linspace(-.68, .68, 11)] for x in np.linspace(-1.79, .74, 12)], K); m.tube([(.74, y, 1.985+.055*(1-(y/.68)**2)-.012*(1.24/1.3)**2) for y in np.linspace(-.68, .68, 11)], .012, K, 6); [m.tube([(x, s*.68, 1.982-.012*((x+.5)/1.3)**2) for x in np.linspace(-1.79, .74, 9)], .013, K, 6) for s in (-1, 1)]
    for s in (-1, 1): m.tube([(.66, s*.55, 1.26), (.70, s*.60, 1.97)], .012, B, 8)
    [m.tube([(.665+dx, -.55, z), (.665+dx, .55, z)], .010, B, 7) for dx, z in ((0, 1.27), (.018, 1.60), (.035, 1.92))]; m.quad((.665, -.55, 1.27), (.665, .55, 1.27), (.700, .55, 1.92), (.700, -.55, 1.92), 'crystal')
    c = A([-.10, -.74, .80]); m.tube([c+[.33*np.cos(a), 0, .33*np.sin(a)] for a in t[:-1]], .048, 'car_tyre', 12, closed=True); m.tube([c+[.28*np.cos(a), 0, .28*np.sin(a)] for a in t[:-1]], .018, 'steel', 8, closed=True); [m.tube([(-.10+dx, -.56, .84), (-.10+dx, -.80, .84)], .012, 'hide_dark', 6) for dx in (-.33, .33)]
    m.tube([(.50, .62, .98), (.62, .66, 1.02), (.78, .68, 1.0), (.92, .68, .96)], [.012, .012, .016, .045], B, 12); m.lathe([(0, -.05), (.035, -.03), (.04, .02), (0, .055)], 'black', (.46, .62, .97), 12); m.tube([(1.92, 0, .60), (2.03, 0, .60), (2.03, 0, .46), (2.09, 0, .46)], .013, 'steel', 8)
    m.col = [(-1.95, -.82, .1, 2.0, .82, 1.0), (-1.75, -.65, 1.0, -.38, .65, 2.03), (-.38, -.68, 1.92, .74, .68, 2.03), (.60, -.56, 1.0, .88, .56, 1.28)]; return m
# ---- electrics
def _knife(m, y, z, h=.26, open_=False, w=.05):                         # knife switch, two blades: hinge below, jaws above, insulated handle
    for s in (-1, 1):
        for zz in (z, z+h): rb(m, (.0, y+s*w-.016, zz-.022), (.030, y+s*w+.016, zz+.022), 'copper', .003); m.cyl((.030, y+s*w-.010, zz), (.030, y+s*w+.010, zz), .009, 'brass', 8)
        g = Mesh(); rb(g, (.0, -.0035, 0), (.026, .0035, h+.02), 'copper', .001); m.add(g, roty(.95 if open_ else 0), (.030, y+s*w, z))
    a = .95 if open_ else 0; P = lambda k, d: A([.030+k*np.sin(a)+d*np.cos(a), y, z+k*np.cos(a)-d*np.sin(a)]); e = P(h*.80, .026); m.tube([e-[0, w+.006, 0], e+[0, w+.006, 0]], .009, 'black', 8); f = P(h*.80, .115); m.tube([e, e*.6+f*.4, f], [.008, .013, .016], 'black', 10)
def switchboard(w=5.0):                                                # main board of the electric engine room: slate panels on an iron frame, meters, breakers, feeders, fuses
    m = Mesh(); n = max(2, int(round(w/.98))); b = w/n; r = q_(2); D3 = __import__('details3').dial; [rb(m, (-.16, y-.03, 0), (-.10, y+.03, 2.42), 'iron', .006) for y in np.linspace(-w/2+.03, w/2-.03, n+1)]; [rb(m, (-.15, -w/2, z), (-.09, w/2, z+.06), 'iron', .006) for z in (.10, 1.15, 2.36)]
    for i in range(n):
        y0 = -w/2+b*i; yc = y0+b/2; gen = i % 2 == 0
        for z0, z1 in ((.18, .78), (.80, 1.62), (1.64, 2.36)): rb(m, (-.055, y0+.012, z0), (0, y0+b-.012, z1), 'marble_dark', .010); [m.cyl((-.001, y, z), (.007, y, z), .012, 'brass', 8) for y in (y0+.045, y0+b-.045) for z in (z0+.04, z1-.04)]
        if gen: D3(m, (.0, yc-.24, 2.06), .150, 'china', 16, r.uniform(.35, .6)); D3(m, (.0, yc+.24, 2.06), .150, 'china', 16, r.uniform(.6, .7)); D3(m, (.0, yc, 1.80), .085, 'china', 10, .5)
        else: [D3(m, (.0, yc+dy, 2.12), .100, 'china', 11, r.uniform(.2, .7)) for dy in (-.30, 0, .30)]; [_knife(m, yc+dy, 1.70, .17, r.random() < .3, .035) for dy in (-.30, -.10, .10, .30)]
        if gen:                                                         # generator panel: circuit breaker with arms and trip coils, field regulator wheel
            for s in (-1, 1): rb(m, (0, yc+s*.20-.085, 1.10), (.05, yc+s*.20+.085, 1.50), 'black', .012); [rb(m, (.05, yc+s*.20-.055, z), (.10, yc+s*.20+.055, z+.05), 'copper', .008) for z in (1.14, 1.41)]; m.tube([(.09, yc+s*.20, 1.19), (.135, yc+s*.20, 1.30), (.09, yc+s*.20, 1.41)], .017, 'copper', 8); m.tube([(.10, yc+s*.20, 1.24), (.19, yc+s*.20, 1.18), (.27, yc+s*.20, 1.15)], [.010, .012, .018], 'black', 9); ring(m, (.02, yc+s*.33, 1.30), .045, .013, 'copper', 21)
            t = np.linspace(0, 2*PI, 25)[:-1]; m.tube([(.10, yc+.12*np.cos(a), .95+.12*np.sin(a)) for a in t], .011, 'black', 8, closed=True); [m.tube([(.10, yc, .95), (.10, yc+.12*np.cos(a), .95+.12*np.sin(a))], .007, 'brass', 6) for a in (0, 2.09, 4.19)]; m.cyl((0, yc, .95), (.115, yc, .95), .014, 'brass', 10); [_knife(m, yc+dy, .34, .28, False, .06) for dy in (-.25, .25)]
        else: [_knife(m, yc+dy, z, .24, r.random() < .22) for z in (.90, 1.28) for dy in (-.33, -.11, .11, .33)]; [(rb(m, (0, yc+dy-.035, z), (.055, yc+dy+.035, z+.115), 'porcelain', .012), [m.cyl((.0, yc+dy, z+e), (.05, yc+dy, z+e), .010, 'copper', 8) for e in (-.02, .135)]) for z in (.28, .54) for dy in (-.36, -.18, 0, .18, .36)]
        [rb(m, (.0, yc+dy-.06, z), (.004, yc+dy+.06, z+.028), 'brass', .001) for dy, z in (((-.24, 1.865), (.24, 1.865)) if gen else ((-.30, 1.985), (0, 1.985), (.30, 1.985)))]
    for z in (1.0, 1.9, 2.2): m.cyl((-.20, -w/2+.1, z), (-.20, w/2-.1, z), .022, 'copper', 8)
    for y in np.linspace(-w/2+b, w/2-b, max(2, n-1)): m.tube([(-.10, y, 2.42), (-.08, y, 2.60), (.12, y, 2.66), (.24, y, 2.58)], .010, 'brass', 8); g = Mesh(); g.lathe([(.075, -.09), (.055, -.03), (.018, .0), (0, .005)], 'enamel_green', n=20); g.lathe([(0, -.085), (.030, -.07), (.030, -.045), (.012, -.02)], 'lamp', n=14); m.add(g, roty(-.25), (.25, y, 2.58))
    for z in (.55, .98): m.cyl((.62, -w/2+.05, z), (.62, w/2-.05, z), .017, 'brass', 10)
    for y in np.linspace(-w/2+.08, w/2-.08, n): m.cyl((.62, y, 0), (.62, y, .98), .015, 'steel', 8); m.lathe([(0, .96), (.026, .97), (.030, .99), (.020, 1.012), (0, 1.02)], 'brass', (.62, y, 0), 12); m.lathe([(.045, 0), (.045, .012), (.018, .02)], 'steel', (.62, y, 0), 12)
    m.box((.05, -w/2+.05, 0), (.58, w/2-.05, .012), 'black'); m.col = [(-.18, -w/2, 0, .05, w/2, 2.42), (.59, -w/2, 0, .65, w/2, 1.0)]; return m
# ---- life jackets, meat, washing
def _panel(m, M, t, r, mat='canvas'):                                  # canvas panel with six cork blocks sewn into pockets, .42 x .50, lying flat
    X, Y = np.linspace(-.25, .25, 41), np.linspace(-.21, .21, 37); ph = r.uniform(0, 6, 4); H = r.uniform(.9, 1.1, (2, 3)); g = Mesh(); G = []
    for x in X:
        R = []
        for y in Y:
            i, j = min(1, int((x+.25)/.25)), min(2, int((y+.21)/.14)); u, v = ((x+.25)/.25-i)*2-1, ((y+.21)/.14-j)*2-1; b = max(0, 1-abs(u)**7)**.5*max(0, 1-abs(v)**6)**.5; e = min(1, (.25-abs(x))/.012, (.21-abs(y))/.012); R.append((x*(1+.015*np.sin(9*y+ph[0])), y*(1+.02*np.sin(8*x+ph[1])), max(0, e)*(.012+.046*b*H[i, j]*(1+.05*u*np.sin(ph[2]+j)))+.0025*np.sin(60*x+ph[3])*np.sin(47*y)*b))
        G.append(R)
    g.grid(G, mat, flip=True); g.quad((-.25, .21, 0), (.25, .21, 0), (.25, -.21, 0), (-.25, -.21, 0), mat); [g.tube([(x, s*.212, .008) for x in (-.25, .25)], .005, mat, 5) for s in (-1, 1)]; [g.tube([(s*.252, y, .008) for y in (-.21, .21)], .005, mat, 5) for s in (-1, 1)]; m.add(g, M, t)
def _tape(m, P, w=.013, mat='linen'):                                   # tie tape lying about
    P = A(P, float); t = np.gradient(P, axis=0); n = norm(np.cross(t, [0, 0, 1.])); G = [P-n*w, P+n*w]; m.grid(G, mat); m.grid(G, mat, flip=True)
def vest(sd=1, crossed=.10):                                           # cork life jacket thrown down: back panel, front panel on top, shoulder straps, tapes
    m = Mesh(); r = q_(sd); a = r.uniform(-crossed, crossed); _panel(m, np.eye(3), (0, 0, 0), r); _panel(m, rotz(a), (.012, .02*np.sin(sd), .054), r)
    for s in (-1, 1): m.grid([[(-.235-d*1.0, s*.12+w, z) for w in (-.035, .035)] for d, z in ((0, .022), (.030, .030), (.045, .055), (.030, .082), (-.01, .092))], 'canvas'); m.grid([[(-.235-d*1.0, s*.12+w, z) for w in (-.035, .035)] for d, z in ((0, .022), (.030, .030), (.045, .055), (.030, .082), (-.01, .092))], 'canvas', flip=True)
    u = np.linspace(0, 1, 14)
    for s, x0 in ((-1, .02), (1, .06), (1, -.10)): p = r.uniform(0, 6, 2); L = r.uniform(.16, .26); _tape(m, [(x0+.05*k*np.sin(3*k+p[0])+.03*np.sin(7*k+p[1])*k, s*(.20+L*k), max(.004, .055*(1-k*3.2))) for k in u])
    m.col = [(-.27, -.215, 0, .27, .215, .115)]; return m
def vest_hung():                                                       # hanging by its straps from a hook, origin at the hook
    m = Mesh(); r = q_(9); g = Mesh(); _panel(g, np.eye(3), (0, 0, 0), r); M = A([[0, 0, 1.], [0, 1, 0], [-1, 0, 0]]); m.add(g, M, (.075, 0, -.40)); m.add(g, M@np.diag([1, 1, 1.]), (.018, .01, -.42))
    for s in (-1, 1): m.tube([(.05, s*.12, -.17), (.07, s*.08, -.06), (.055, s*.015, .0), (.03, s*.08, -.08), (.02, s*.12, -.19)], .012, 'canvas', 6)
    m.tube([(0, 0, .02), (.05, 0, .01), (.07, 0, .045)], .006, 'brass', 6); [_tape(m, [(.10, s*(.20+.02*np.sin(5*k)), -.42-.32*k) for k in np.linspace(0, 1, 12)]) for s in (-1, 1)]; return m
def carcass():                                                         # side of beef on its hook, 1.5 m; cut face towards +y with the ribs
    m = Mesh(); m.tube([(0, 0, 0), (0, 0, -.06), (.03, 0, -.10), (.035, 0, -.15), (.0, 0, -.18), (-.03, 0, -.15)], .008, 'steel', 7)
    f = melt(.05, cap((0, 0, -.13), (.01, 0, -.34), .024, .050), ell((.02, 0, -.50), (.135, .105, .20)), cap((.0, 0, -.62), (-.02, 0, -.90), .105, .115), ell((.02, 0, -1.02), (.185, .125, .30)), cap((-.03, 0, -1.22), (-.05, 0, -1.42), .095, .055), cap((.12, 0, -1.10), (.17, -.02, -1.40), .055, .024)); f = cut(f, ell((.05, .11, -1.00), (.125, .115, .27)), .02); f = cut(f, plane((0, -1, 0), -.035), .012)
    f = folds(f, .0065, lambda p: np.sin(p[:, 2]*95+p[:, 0]*22)*np.clip((p[:, 1]+.02)/.03, 0, 1)*((p[:, 2] < -.72) & (p[:, 2] > -1.28))); s = __import__('bedding').field(q_(3), 5, (9, 26))
    net(m, f, (-.24, -.17, -1.52), (.26, .10, -.09), .007, 'meat', 'fat', lambda c, n: (s(c[:, 0]+c[:, 1], c[:, 2])*.45 < .33-.9*(n[:, 1] > .15)) & ~((c[:, 1] > .0) & (n[:, 1] > .3) & (np.sin(c[:, 2]*95+c[:, 0]*22) < .2))); return m
def laundry(sd=1):                                                     # wicker basket heaped with washing
    from bedding import field; from details import basket
    m = Mesh(); m.add(basket(), np.diag([1.5, 1.6, 1.8])); r = q_(sd); B, C = field(r, 5, (12, 26)), field(r, 4, (30, 60)); a = np.linspace(0, 2*PI, 49)
    for k, mt in enumerate(('linen', 'linen', 'blanket')):
        R, z0, o = (.31, .30, (0, 0)) if k == 0 else (.17, .44, (r.uniform(-.08, .08), r.uniform(-.08, .08))); G = []
        for q in np.linspace(1, 0, 15): w = .11*(1-q**2.2) if k == 0 else .085*(1-q**2.0); G.append([((R*q*np.cos(t)*1.06*(1+.10*(k > 0)*np.sin(5*t+k)))+o[0], R*q*np.sin(t)*(.88 if k == 0 else 1.05)+o[1], z0+w+.105*B(q*R*np.cos(t)+k, q*R*np.sin(t))*(1-q**4)+.030*C(q*R*np.cos(t), q*R*np.sin(t)+k)-(.05 if q == 1 and k else 0)) for t in a])
        G = A(G); G[-1] = G[-1].mean(0); m.grid(G, mt, closed=True)
    u = np.linspace(0, 1, 12); w = np.linspace(-.09, .09, 9); G = [[(.27+.10*np.sin(min(1, q*2.2)*PI/2)+.010*np.sin(40*v+3*q), v*(1+.25*q)+.05, .43+.05*np.sin(q*PI)*(q < .5)-.24*max(0, q-.28)) for v in w] for q in u]; m.grid(G, 'linen'); m.grid(G, 'linen', flip=True); return m
# ---- boats
def lifeboat(l=9.14, w=2.77, d=1.22, cover=True):                      # clinker built: every strake laps over the one below. Bow at +x
    m = Mesh(); n = 53; u = np.sin(np.linspace(-PI/2, PI/2, n))*.35+np.linspace(-1, 1, n)*.65; K = 13; q = np.linspace(0, 1, 70); hw = (w/2)*(1-abs(u)**3.2)**.75+.02; sh = d+.38*abs(u)**2.6
    S = A([[(x*l/2*(1+.02*(1-k)), y*k**.62, s*k**2.3+.12*x**4*(1-k)) for k in q] for x, y, s in zip(u, hw, sh)]); g = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(S, axis=1), axis=2), axis=1)], 1); g /= g[:, -1:]
    P = lambda t: A([[np.interp(t, g[i], S[i, :, k]) for k in range(3)] for i in range(n)])
    def N(t): a, b = P(max(0, t-.02)), P(min(1, t+.02)); v = np.cross(np.gradient(P(t), axis=0), b-a); v = norm(v+[0, 0, 1e-9]); return v*np.where(v[:, 1:2] < 0, -1, 1)
    flip = lambda G, s: A(G)*[1, s, 1]
    def skin(G, mat, s, out=1): G = flip(G, s); i, j = G.shape[0]//2, G.shape[1]//2; i = min(i, G.shape[0]-2); v = np.cross(G[i, j+1]-G[i, j], G[i+1, j]-G[i, j]); m.grid(G, mat, flip=bool(v[1]*s*out+(-v[2] if abs(v[1]) < abs(v[2])*.3 else 0)*out < 0))
    for s in (-1, 1):
        for i in range(K): a, c, b = i/K, (i+.5)/K, (i+1)/K; skin([P(a)+N(a)*.019, P(c)+N(c)*.0095, P(b)], 'hull_white', s); i and skin([P(a)-N(a)*.002, P(a)+N(a)*.019], 'hull_white', s, 1 if i > 4 else 1)
        T = np.linspace(0, 1, 12); skin([P(t)-N(t)*.022 for t in T], 'hull_white' if cover else 'teak', s, -1); e = P(1); m.tube(flip(e+N(1)*.004+[0, 0, .01], s), .034, 'teak', 9); t = 1-1/K; m.tube(flip(P(t)+N(t)*.018, s), .021, 'teak', 7)
    E = [np.column_stack([S[i][::3, 0], 0*S[i][::3, 0], S[i][::3, 2]]) for i in (0, -1)]; m.tube(np.concatenate([[E[0][-1]+[0, 0, .12]], E[0][::-1], [(x, 0, float(np.interp(x, S[:, 0, 0], S[:, 0, 2]))-.025) for x in np.linspace(-l/2+.25, l/2-.25, 15)], E[1], [E[1][-1]+[0, 0, .12]]]), .052, 'teak', 9)
    half = lambda x, z: float(np.interp(z, S[(i := int(np.argmin(abs(u*l/2-x))))][:, 2], S[i][:, 1]))                                 # half breadth of the skin at station x and height z
    for s in (-1, 1):                                                   # name at the bow, port of registry at the stern
        for nm, x0, x1 in (('titanic', .46, .80), ('liverpool', -.74, -.46)):
            X = np.linspace(x0, x1, 12); I = np.interp(X, u, np.arange(n)); R = []
            for t in np.linspace(.815, .685, 4): p, v = P(t), N(t); R.append([[np.interp(i, np.arange(n), (p+v*.024)[:, k]) for k in range(3)] for i in I])
            G = flip(R, s); right = s > 0; U = [[LB.uv(nm, (j/11 if right else 1-j/11), .28+.44*i/3) for j in range(12)] for i in range(4)]; v = np.cross(G[1, 6]-G[1, 5], G[2, 5]-G[1, 5]); m.grid(G, 'labels', U=U, flip=bool(v[1]*s < 0))
    a = np.linspace(-l/2+.3, l/2-.3, 13); yo = lambda x: half(x, d*.70)+.045
    for x0, x1 in zip(a, a[1:]):
        for s in (-1, 1): m.tube([(x0, s*yo(x0), .87*d/1.22), (x0*.7+x1*.3, s*(yo(x0*.7+x1*.3)+.015), .70*d/1.22), (x0*.3+x1*.7, s*(yo(x0*.3+x1*.7)+.015), .70*d/1.22), (x1, s*yo(x1), .87*d/1.22)], .009, 'rope', 5, caps=False); m.cyl(((x0+x1)/2, s*(yo((x0+x1)/2)+.02), .69*d/1.22), ((x0+x1)/2+.10, s*(yo((x0+x1)/2)+.02), .69*d/1.22), .022, 'cork', 8)
    for x in (-l/2+.95, l/2-.95): m.cyl((x, 0, .15), (x, 0, d+.30), .022, 'steel', 8); m.tube([(x, 0, d+.30), (x+.05, 0, d+.36), (x, 0, d+.42), (x-.05, 0, d+.36)], .016, 'steel', 8, closed=True)
    if cover:
        X = np.linspace(-.955, .955, 85); G = []; H = np.interp(X, u, hw); Z = np.interp(X, u, sh); sag = np.sin(X*l/2*PI/.92)**2
        for k in np.concatenate([[-1.10, -1.06, -1.0], np.linspace(-.94, .94, 19), [1.0, 1.06, 1.10]]):
            o = abs(k); s = np.sign(k); zz = Z+.045+.40*(1-min(o, 1)**1.45)*(1-abs(X)**7)-sag*.030*min(o, 1)*(1-min(o, 1)**6) if o <= 1 else Z-.02-(o-1)*1.25*(1+.10*sag); y = s*(H*min(o, 1)+(.055 if o >= 1 else 0)+(o-1)*.12*(o > 1)); G.append(np.column_stack([X*l/2, y if k else 0*X, zz]))
        G = A(G); v = np.cross(G[12, 41]-G[12, 40], G[13, 40]-G[12, 40]); m.grid(G, 'canvas', flip=bool(v[2] < 0)); [m.tube(G[i], .008, 'rope', 5) for i in (0, -1)]; m.tube(G[len(G)//2]+[0, 0, .004], .014, 'canvas', 6)
        for s, r_ in ((-1, 0), (1, -1)): [m.tube([G[r_][i]+[0, s*.004, 0], (G[r_][i][0]+.12, s*(yo(G[r_][i][0]+.12)), .87*d/1.22)], .004, 'rope', 4, caps=False) for i in range(4, 82, 4)]
        return m
    f = d/1.22
    for x in np.arange(-l/2+.55, l/2-.5, .36):                          # steamed timbers
        i = int(np.argmin(abs(u*l/2-x))); T = np.linspace(.03, .985, 9); [m.tube([(*(P_ := A([np.interp(t, g[i], S[i, :, k]) for k in range(3)]))[:1], s*max(0, P_[1]-.036), P_[2]+.018*(1-t)) for t in T], .013, 'pine', 5, caps=False) for s in (-1, 1)]
    for x in np.linspace(-l/2+1.4, l/2-1.4, 6): y = half(x, .80*f)-.03; rb(m, (x-.13, -y, .775*f), (x+.13, y, .815*f), 'pine', .008); m.cyl((x, 0, .05), (x, 0, .775*f), .022, 'pine', 8)
    for s in (-1, 1):                                                   # side benches, bottom boards, oars, crutches
        X = np.linspace(-l/2+.95, l/2-.95, 21); o = A([half(x, .74*f)-.03 for x in X]); B = [[(x, s*(y-e), .72*f+h) for x, y in zip(X, o)] for e, h in ((0, 0), (.30, 0), (.30, -.03), (0, -.03))]; [m.grid(A(B)[[i, (i+1) % 4]], 'pine', flip=bool((s > 0) ^ 0)) for i in range(4)]
        for y in (.09, .30, .51): L = (l/2-1.1)*(1-.25*y); rb(m, (-L, s*y-.085, .20+.10*y), (L, s*y+.085, .225+.10*y), 'pine', .004)
        for k in range(3): y = .28+.085*k; x = -.25*k; m.tube([(-2.35+x, s*y, .845*f), (1.35+x, s*y*1.02, .845*f)], .023, 'pine', 8); rb(m, (1.30+x, s*y*1.02-.065, .835*f), (2.15+x, s*y*1.02+.065, .855*f), 'pine', .006)
        for x in np.linspace(-l/2+1.75, l/2-1.75, 5): z = float(np.interp(x, u*l/2, sh)); y = half(x, z)-.0; m.tube([(x, s*y, z+.02), (x, s*y, z+.07)], .010, 'steel', 6); m.tube([(x+.045*np.cos(t), s*y, z+.115+.045*np.sin(t)) for t in np.linspace(-PI*1.2, PI*.2, 11)], .008, 'steel', 6)
    c = Mesh(); c.lathe([(0, 0), (.13, 0), (.165, .16), (.165, .30), (.13, .46), (0, .46)], 'oak', n=16); [c.lathe([(.150, z), (.158, z+.015), (.150, z+.03)], 'iron', n=16) for z in (.07, .36)]; [m.add(c, roty(PI/2), (x, 0, .42*f)) for x in (-l/2+1.75, l/2-2.3)]; rb(m, (-l/2+1.0, -.24, .24), (-l/2+1.34, .24, .56*f), 'pine', .01)
    rb(m, (-l/2-.30, -.018, .10), (-l/2-.05, .018, d+.10), 'teak', .008); m.tube([(-l/2-.10, 0, d+.12), (-l/2+.75, 0, d+.30)], .020, 'oak', 8); m.tube([(l/2-1.2+.13*np.cos(t)*(1+.03*k), .13*np.sin(t), .86*f+.018*k) for k in range(4) for t in np.linspace(0, 2*PI, 13)[:-1]], .012, 'rope', 6); return m
# ---- bronze
def cherub():                                                          # torch bearer on the newel of the grand staircase
    m = Mesh(); m.lathe([(.16, 0), (.18, .03), (.18, .08), (.15, .10), (.12, .16), (.105, .24), (.115, .29), (.145, .31), (.145, .335), (.10, .345), (0, .345)], 'oak', n=32); m.lathe([(.095, .340), (.100, .350), (.085, .366), (0, .372)], 'bronze', n=28); b = []
    leg = lambda P, R: chain(P, R); b.append(leg([(0, -.046, .640), (.022, -.056, .505), (-.004, -.052, .395)], [.056, .039, .024])); b.append(cap((-.012, -.052, .383), (.062, -.062, .380), .022, .017)); b.append(cap((-.004, -.052, .47), (0, -.055, .47), .036)); b.append(leg([(0, .046, .640), (.062, .064, .520), (-.020, .074, .420)], [.056, .038, .023])); b.append(cap((-.028, .074, .412), (.026, .088, .384), .021, .016)); b.append(cap((.008, .070, .480), (.010, .070, .480), .034))
    b += [ell((-.004, 0, .665), (.074, .086, .066)), ell((-.050, -.036, .640), (.044, .042, .044)), ell((-.050, .036, .640), (.044, .042, .044)), ell((.020, 0, .728), (.068, .074, .070)), ell((.004, 0, .800), (.060, .078, .058)), cap((0, -.066, .838), (0, .068, .848), .033), cap((0, 0, .85), (.008, 0, .90), .030)]
    b.append(leg([(0, .078, .845), (.022, .138, .935), (.030, .104, 1.045)], [.036, .030, .021])); b.append(ell((.030, .102, 1.066), (.027, .025, .030))); b.append(leg([(0, -.078, .838), (-.020, -.142, .765), (.040, -.112, .690)], [.036, .030, .020])); b.append(ell((.052, -.100, .682), (.026, .020, .018)))
    body = melt(.022, *b); head = melt(.018, ell((.014, 0, .972), (.080, .072, .084)), ell((.056, -.032, .945), (.032, .029, .028)), ell((.056, .032, .945), (.032, .029, .028)), ell((.070, 0, .918), (.024, .024, .018)), ell((.004, .072, .955), (.016, .010, .020)), ell((.004, -.072, .955), (.016, .010, .020))); face = melt(.007, head, ell((.096, 0, .950), (.012, .011, .013)), cap((.088, 0, .957), (.080, 0, .985), .007, .006), cap((.090, -.011, .925), (.090, .011, .925), .0055), cap((.088, -.008, .917), (.088, .008, .917), .0055))
    for s in (-1, 1): face = cut(face, ell((.092, s*.028, .971), (.014, .014, .010)), .008); face = melt(.004, face, ell((.074, s*.028, .970), (.011, .011, .009)), cap((.084, s*.014, .985), (.074, s*.044, .984), .006, .004))
    r = q_(6); C = []
    for i in range(70):
        a, t = r.uniform(0, 2*PI), r.uniform(-.15, 1); n = np.array([np.sqrt(1-t*t)*np.cos(a), np.sqrt(1-t*t)*np.sin(a), t])
        if n[0] > .55 and n[2] < .62 or n[2] < .1 and n[0] > .05: continue
        C.append(cap(A([.010, 0, .980])+n*[.080, .074, .080], A([.010, 0, .980])+n*[.090, .083, .092]+r.normal(0, .010, 3), .019, .010))
    f = melt(.010, melt(.016, body, face), melt(.006, *C)); t = np.linspace(0, 2*PI, 15); sash = chain([(.012+.088*np.cos(a), .098*np.sin(a), .672+.022*np.sin(a+.8)) for a in t], [.015]*15); tail = chain([(.060, -.085, .665), (.050, -.104, .600), (.030, -.108, .535), (.036, -.112, .485)], [.020, .024, .026, .010]); cl = folds(melt(.012, sash, tail), .0035, lambda p: np.sin(p[:, 2]*170+np.arctan2(p[:, 1], p[:, 0])*5)); f = melt(.004, f, cl)
    wing = [chain([(-.050, s*.030, .860-.010*k), (-.085, s*(.085+.012*k), .905-.022*k), (-.085, s*(.125+.012*k-.004*k*k), .880-.045*k), (-.070, s*(.125+.004*k-.004*k*k), .835-.052*k)], [.013, .012, .011, .004]) for s in (-1, 1) for k in range(5)]; f = melt(.006, f, *wing)
    net(m, f, (-.13, -.19, .355), (.13, .19, 1.11), .005, 'bronze'); m.lathe([(0, -.075), (.010, -.070), (.013, -.03), (.016, .04), (.030, .10), (.034, .13), (.046, .165), (.040, .175), (0, .175)], 'bronze', (.032, .102, 1.085), 18); u = np.linspace(0, 1, 18); m.lathe([(.082*np.sin(PI*k**.80)**.85*(1 if k < 1 else 0)+1e-5, .245*k) for k in u], 'lamp', (.032, .102, 1.262), 36); m.col = [(-.16, -.16, 0, .16, .16, 1.1)]; return m
def woman(mat, arms, knee=(.05, .10), look=0., nod=.0, wings=False, extra=(), sd=1):                 # carved classical figure, 1.5 m, feet at 0, front +x; arms = ((shoulder.. hand) points left (-y), right (+y))
    m = Mesh(); q = q_(sd); ph = q.uniform(0, 6, 4); ang = lambda p: np.arctan2(p[:, 1], p[:, 0]+.10)
    skirt = melt(.09, cap((0, -.055, .84), (.0, -.085, .06), .098, .100), cap((0, .055, .84), (knee[0], .075, .52), .098, .088), cap((knee[0], .075, .52), (knee[0]*.3, knee[1], .06), .088, .096), cap((-.02, 0, .60), (-.03, 0, .05), .10, .15)); skirt = both(skirt, plane((0, 0, -1), -.022), .012)
    skirt = folds(skirt, .011, lambda p: (np.sin(15*ang(p)+ph[0]+1.6*np.sin(4*p[:, 2]+ph[1]))+.5*np.sin(29*ang(p)+ph[2]+3*p[:, 2]))*np.clip((.92-p[:, 2])/.5, .12, 1))
    over = both(melt(.05, cap((0, 0, 1.00), (0, 0, .76), .092, .142), cap((.0, .03, .95), (.02, .07, .72), .09, .115)), lambda p: (.735+.045*np.sin(5*ang(p)+ph[3])+.02*np.sin(13*ang(p)))-p[:, 2], .008); over = folds(over, .008, lambda p: np.sin(20*ang(p)+ph[1]+2*np.sin(6*p[:, 2]))*np.clip((1.04-p[:, 2])/.2, .15, 1))
    bust = melt(.035, ell((0, 0, 1.105), (.088, .118, .125)), ell((.052, -.052, 1.115), (.050, .052, .052)), ell((.052, .052, 1.115), (.050, .052, .052)), cap((-.01, -.112, 1.212), (-.01, .112, 1.212), .041)); bust = folds(bust, .0045, lambda p: np.sin(46*p[:, 1]+9*np.sin(9*p[:, 2]))*np.clip((1.19-p[:, 2])/.12, 0, 1)); t = np.linspace(0, 2*PI, 17); belt = chain([(.088*np.cos(a), .108*np.sin(a), 1.030+.004*np.sin(3*a)) for a in t], [.011]*17)
    f = melt(.010, melt(.012, skirt, over), bust, belt, cap((0, 0, 1.22), (.008, 0, 1.31), .040, .036))
    for P in arms:
        f = melt(.016, f, chain(P[:3], [.040, .030, .0195])); h = A(P[2], float); d = norm(h-A(P[1], float)); f = melt(.010, f, ell(h+d*.030, (.024, .024, .026)), *[cap(h+d*.040+A([0, (k-1.5)*.011, 0]), h+d*(.080-.006*abs(k-1.5))+A([.008, (k-1.5)*.013, -.004]), .0085, .0065) for k in range(4)])
        s_, e_ = A(P[0], float), A(P[1], float); f = melt(.012, f, folds(cap(s_, s_+(e_-s_)*.52, .043, .050), .005, lambda p: np.sin(70*p[:, 2]+20*p[:, 0])))
    H = melt(.020, ell((0, 0, 1.405), (.076, .063, .088)), ell((.022, 0, 1.352), (.046, .040, .040)), ell((.044, 0, 1.330), (.020, .021, .016))); H = melt(.006, H, chain([(.074, 0, 1.418), (.090, 0, 1.385), (.083, 0, 1.379)], [.0065, .0085, .009]), cap((.070, -.011, 1.359), (.070, .011, 1.359), .0055), cap((.067, -.008, 1.351), (.067, .008, 1.351), .006))
    for s in (-1, 1): H = cut(H, ell((.082, s*.026, 1.405), (.016, .016, .011)), .007); H = melt(.003, H, ell((.062, s*.026, 1.404), (.011, .0125, .009)), cap((.077, s*.012, 1.422), (.062, s*.043, 1.421), .005, .003))
    hair = cut(melt(.02, ell((-.016, 0, 1.425), (.088, .079, .086)), ell((-.095, 0, 1.415), (.038, .036, .034)), cap((-.03, -.066, 1.37), (-.05, -.05, 1.32), .020, .012), cap((-.03, .066, 1.37), (-.05, .05, 1.32), .020, .012)), ell((.095, 0, 1.375), (.080, .062, .085)), .012); hair = folds(hair, .0042, lambda p: np.sin(95*p[:, 2]+24*abs(p[:, 1])+3*np.sin(40*p[:, 0]))); H = melt(.005, H, hair, chain([(-.012+.084*np.cos(a), .080*np.sin(a), 1.452+.016*np.cos(a)) for a in t], [.0085]*17))
    c = A([0, 0, 1.30]); drop_ = A([0, 0, -.022]); M = rotz(look)@roty(nod); f = melt(.010, f, turn(H, M, c-M@c+drop_))
    f = melt(.006, f, cap((.060, -.075, .030), (.125, -.095, .022), .030, .022), cap((knee[0]*.3+.06, knee[1], .030), (knee[0]*.3+.125, knee[1]+.02, .022), .030, .022), *extra)
    if wings:
        for s in (-1, 1):
            K = []
            for k in range(9): a = 1.38-.135*k; L = .47-.026*k; o = A([-.075, s*(.085+.012*k), 1.20-.028*k]); d = A([0, s*np.cos(a), np.sin(a)]); K.append(turn(cap((0, 0, 0), (0, L, 0), .030, .016), np.column_stack([[1, 0, 0], d, np.cross([1., 0, 0], d)]) if 0 else np.eye(3), o) if 0 else cap(o, o+d*L, .034, .011))
            for k in range(6): a = 1.30-.19*k; o = A([-.050, s*(.08+.014*k), 1.20-.028*k]); K.append(cap(o, o+A([0, s*np.cos(a), np.sin(a)])*(.25-.014*k), .029, .010))
            f = melt(.004, f, *K, chain([(-.045, s*.07, 1.16), (-.040, s*.105, 1.30), (-.045, s*.125, 1.44)], [.032, .032, .022]))
    g = lambda p: f(p*[1.18, 1, 1])/1.18; net(m, g, (-.16, -.62 if wings else -.36, .0), (.36, .62 if wings else .36, 1.80 if wings else 1.60), .0075, mat); return m
def honour(mat='oak'):                                                 # writes the hour on a tablet that leans against her hip
    M = rotz(-.12)@roty(-.22); tab = melt(0, turn(brick((0, 0, 0), (.012, .115, .165), .006), M, (.155, .120, .930)), turn(cut(brick((0, 0, 0), (.018, .125, .175), .006), brick((.02, 0, 0), (.02, .108, .158), .004)), M, (.155, .120, .930))); post = both(cap((.03, .21, .60), (.03, .21, .0), .062, .070), plane((0, 0, 1), .66), .01)
    return woman(mat, [[(-.01, -.150, 1.205), (.055, -.225, .985), (.185, -.035, 1.010)], [(-.01, .150, 1.205), (.020, .262, .975), (.125, .215, .835)]], (.07, .11), .30, .20, extra=(tab, melt(.012, post, brick((.03, .21, .665), (.085, .085, .018))), cap((.190, .020, 1.035), (.215, -.030, 1.115), .006, .004)), sd=2)
def glory(mat='oak'):                                                  # winged, a laurel wreath held out towards the dial, one foot on the globe
    c = A([.105, -.300, 1.330]); t = np.linspace(0, 2*PI, 23); W = [chain([(c[0], c[1]+.082*np.cos(a), c[2]+.082*np.sin(a)) for a in t], [.009]*23)]
    for a in t[:-1]: e = A([0, np.cos(a), np.sin(a)]); u = A([0, -np.sin(a), np.cos(a)]); W += [cap(c+e*.082, c+e*(.082+s*.026)+u*.036+A([.010, 0, 0]), .011, .004) for s in (-1, 1)]
    return woman(mat, [[(-.01, -.150, 1.205), (.060, -.250, 1.090), (.100, -.300, 1.235)], [(-.01, .150, 1.205), (.035, .235, .985), (.115, .150, .830)]], (.115, .12), -.35, .10, True, (*W, ell((.095, .135, .055), (.075, .075, .070)), chain([(.130, .135, .800), (.150, .120, .93), (.120, .20, 1.06), (.070, .30, 1.15)], [.008, .010, .009, .004]), *[cap((.145-.004*k, .125+.012*k, .90+.024*k), (.155-.004*k, .125+.012*k+s*.060, .955+.024*k), .010, .003) for k in range(8) for s in (-1, 1)]), sd=5)
def garland(mat='oak'):                                                # leaves and fruit hanging in a bow below the dial, .9 m wide, origin at its middle top
    m = Mesh(); q = q_(8); K = []
    for y in np.linspace(-.45, .45, 27):
        z = -.17*(1-(y/.45)**2); w = .6+.55*(1-(abs(y)/.45)**1.5); c = A([.02, y, z]); K.append(ell(c, A([.026, .024, .028])*w))
        for s in (-1, 1): d = A([.25, .55*np.sign(-y or 1)*.6, s*.9]); d = norm(d+q.normal(0, .15, 3)); K.append(ell(c+d*.034*w, A([.013, .020, .034])*w))
        if q.random() < .55: K.append(ell(c+A([.026*w, 0, q.uniform(-.02, .02)]), A([.017, .017, .017])*w))
    for s in (-1, 1): K += [cap((.015, s*.46, .02), (.015, s*.47, -.20), .016, .026), cap((.015, s*.46, .02), (.015, s*.52, -.13), .012, .020), ell((.03, s*.46, .02), (.030, .036, .036))]
    net(m, melt(.006, *K), (-.03, -.56, -.27), (.09, .56, .07), .0055, mat); return m
LIB = dict(boots=(F(pair, boot), 1.4, .003, (.32, .26), 1), boots2=(F(pair, F(boot, 'leather_brown', .034, .22, True, .88), .10), 1.1, .003, (.32, .26), 1), boots3=(fallen_boots, 1.1, .003, (.32, .34), 1), slippers=(slippers, .4, .002, (.30, .25), 1), towels=(towels, 0, 0, (.1, .6), 0), towels2=(F(towels, 4, 'curtain_red'), 0, 0, (.1, .6), 0), table_dining=(dining_table, 0, 0, (1.9, .95), 1), table_dining4=(F(dining_table, 1.3, .95), 0, 0, (1.3, .95), 1), dplate=(dplate, .55, .0003, (.25, .25), 1),
    suitcase=(suitcase, 12, .050, (.25, .66), 1), suitcase2=(suitcase2, 9, .036, (.25, .66), 1), suitcase3=(suitcase3, 11, .052, (.25, .70), 1), coat=(F(coat, 'wool_grey', 'black', 1.05, 'wool_black', False, 1), 0, 0, (.2, .5), 0), coat2=(F(coat, 'wool_navy', 'brass', 1.05, None, False, 2), 0, 0, (.2, .5), 0), coat3=(F(coat, 'wool_brown', 'oak', 1.0, 'velvet_green', True, 3), 0, 0, (.2, .5), 0), oilskin=(oilskin, 0, 0, (.2, .5), 0), sack_pile=(sack_pile, 0, 0, (2.1, 2.45), 1), mail_pile=(F(sack_pile, 11, True), 0, 0, (2.1, 2.45), 1), cherub=(cherub, 0, 0, (0, 0), 1), vest=(vest, 2.5, .022, (.58, .46), 1), vest2=(F(vest, 4, .5), 2.5, .022, (.58, .50), 1), vest_hung=(vest_hung, 0, 0, (.17, .44), 0), carcass=(carcass, 0, 0, (.45, .3), 1), laundry=(laundry, 9, .1, (.85, .72), 1), laundry2=(F(laundry, 5), 9, .1, (.85, .72), 1), switchboard=(__import__('details5').mid(switchboard, -.23), 0, 0, (.86, 5.), 1), renault=(renault, 0, 0, (4.1, 1.75), 1), mailbag=(mailbag, 22, .06, (.60, .52), 1), mailbag2=(F(mailbag, 6), 19, .06, (.60, .52), 1), mailbag3=(F(mailbag, 9, True), 21, .06, (.86, .56), 1), trunk2=(F(trunk2, 0), 45, .28, (.58, 1.0), 1), trunk3=(F(trunk2, 1), 45, .28, (.58, 1.0), 1), trunk4=(F(trunk2, 2), 45, .28, (.58, 1.0), 1),
    crate2=(F(crate2, 0), 60, .40, (.85, .85), 1), crate3=(F(crate2, 1), 60, .40, (.85, .85), 1), crate4=(F(crate2, 2), 60, .40, (.85, .85), 1), crate5=(F(crate2, 3), 60, .40, (.85, .85), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    import time
    for n, (f, *r) in LIB.items(): t = time.time(); P = f().arrays()[0]; V = P.reshape(-1, 3); print(f'{n:14s} {len(P):6d} tris lo {V.min(0).round(2)} hi {V.max(0).round(2)} foot {r[2]} {time.time()-t:.1f} s', '' if np.isfinite(V).all() else 'NAN')
