"""Riveted plate work on the upper decks: funnels with whistles and stays, their casings, the breakwater. Conventions as in props.py."""
import numpy as np
from meshlib import *
from props import rb
from smalls import sl, UP, M1, spout
PI = np.pi; lin = np.linspace; r_ = np.random.default_rng; A_, B_, K_, H_ = 3.73, 2.90, .155, 19.2      # half axes, rake and height of a funnel
def heads(m, C, N, mat, r=.016, h=.011, n=5):                            # many rivet heads at once: small faceted domes at the points C with normals N
    C, N = np.asarray(C, float).reshape(-1, 3), norm(np.asarray(N, float).reshape(-1, 3)); U = np.cross(N, [0, 0, 1.]); bad = np.linalg.norm(U, axis=1) < .1; U[bad] = np.cross(N[bad], [1., 0, 0]); U = norm(U); V = np.cross(N, U); a = np.arange(n)*2*PI/n
    R = [C+U*r*np.cos(t)+V*r*np.sin(t)-N*.002 for t in a]; S = [C+(U*np.cos(t)+V*np.sin(t))*r*.62+N*h for t in a]
    for i in range(n): j = (i+1) % n; m.quads(np.stack([R[i], R[j], S[j], S[i]], 1), mat)
    for i in range(1, n-1): m.tris(np.stack([S[0], S[i], S[i+1]], 1), mat)
P = lambda t, z, o=0.: np.stack(np.broadcast_arrays((A_+o)*np.cos(t)-K_*np.asarray(z), (B_+o)*np.sin(t), np.asarray(z, float)), -1)
Nt = lambda t: norm(np.stack([B_*np.cos(t), A_*np.sin(t), 0*t+.10], -1))
def even(n, o=0., a=A_, b=B_):                                           # angles at equal distances along the ellipse
    t = lin(0, 2*PI, 1441); s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(a*np.cos(t)), np.diff(b*np.sin(t))))]); return np.interp((np.arange(n)+o)/n*s[-1], s, t)
def landing(x0):                                                         # where the stays of the funnel at x0 meet deck or roof, seen from the foot of the funnel
    import json, pathlib; from gen_mesh import zf; R = [r for r in json.load(open(pathlib.Path(__file__).resolve().parent.parent/'Data/rooms.json'))['rooms'] if r['deck'] == 'BOAT']; up = 1.0 if x0 < -50 else 2.62; z0 = float(zf('BOAT', x0))+up; out = []
    for dx, y in ((9, 8.0), (-9, 8.0), (2, 8.2)):
        for s in (-1, 1):
            r = next((r for r in R if r['x0'] <= x0+dx <= r['x1'] and r['y0'] <= s*y <= r['y1']), None); t = r['type'] if r else 'deck'; h = 0. if t in ('deck', 'bridge') else 1.0 if t == 'roof' else 2.62; out.append((dx, s*y if h else s*(y+1.3), float(zf('BOAT', x0+dx))+h-z0+.02))
    return out
def funnel(x0):                                                           # 24'6" x 19', raked aft: in-and-out strakes with double riveted laps, steam pipes, whistles on their platform, ladder, stays with bottle screws
    m = Mesh(); top = .78*H_; Z = [*lin(0, top, 10), *lin(top, H_, 4)[1:]]; T = lin(0, 2*PI, 97); q = r_(2)
    for i, (za, zb) in enumerate(zip(Z, Z[1:])):
        o = .014 if i % 2 else 0.; mat = 'funnel' if i < 9 else 'hull_black'; ea, eb = (.055 if i % 2 else 0), (.055 if i % 2 else 0); a, b = max(0, za-ea), min(H_, zb+eb)
        m.grid([P(T, z, o) for z in lin(a, b, 4)], mat, closed=True)
        if i % 2: m.grid([P(T, a, -.002), P(T, a, o)], mat, closed=True); m.grid([P(T, b, o), P(T, b, -.002)], mat, closed=True); t = even(190, .25); [heads(m, P(t, z, o), Nt(t), mat) for z in (a+.030, b-.030)]; t = even(190, .75); [heads(m, P(t, z, o), Nt(t), mat) for z in (a+.078, b-.078)]
        for t0 in even(7, .5*(i % 2)+.18):                               # butt straps
            dt = .085/np.hypot(A_*np.sin(t0), B_*np.cos(t0)); tt = lin(t0-dt, t0+dt, 4); z = [a+.11, b-.11] if i % 2 else [za+.07, zb-.07]; m.grid([P(tt, v, o+.011) for v in z], mat); [m.grid([[P(e, z[0], o-.002), P(e, z[0], o+.011)], [P(e, z[1], o-.002), P(e, z[1], o+.011)]], mat, flip=f) for e, f in ((tt[0], False), (tt[-1], True))]; zz = np.arange(z[0]+.05, z[1], .11); [heads(m, P(np.full(len(zz), t0+dt*e), zz, o+.011), Nt(np.full(len(zz), t0)), mat) for e in (-.55, .55)]
    m.tube(P(T[:-1], H_, .02), .075, 'hull_black', 12, closed=True); m.tube(P(T[:-1], top, .016), .030, 'hull_black', 8, closed=True); m.grid([P(T, z, -.06) for z in (H_, H_*.72)], 'hull_black', closed=True); m.grid([P(T, H_*.80, -.05), P(T, H_*.80, -A_*.0-B_+.02)], 'black', closed=True)
    m.grid([P(T, z, -.42) for z in (H_*.82, H_-.35)], 'hull_black', closed=True); m.grid([P(T, z, -.45) for z in (H_-.35, H_*.82)], 'hull_black', closed=True); m.tube(P(T[:-1], H_-.35, -.435), .03, 'hull_black', 8, closed=True); [rb(m, tuple(np.minimum(p := P(t, H_-.55, -.40), g := P(t, H_-.48, -.05))-.012), tuple(np.maximum(p, g)+.012), 'hull_black', .003) for t in even(16)]      # inner funnel carried by brackets
    for s in (-1, 1):                                                  # waste steam pipes before and abaft, held by bands
        x = s*(A_+.28); f = lambda z, y=0., x=x: A([x-K_*z, y, z]); m.tube([f(0), f(top), f(top+.01), f(H_+.25)], .165, 'funnel', 20); m.tube([f(top), f(H_+.25)], .168, 'hull_black', 20); sl(m, [(.168, 0), (.215, .02), (.225, .09), (.205, .12), (.160, .10), (.150, -.3)], 'hull_black', tuple(f(H_+.20)), 24, 24)
        for y in (-.40, .40): m.tube([f(0, y, x-s*.10), f(top, y, x-s*.10)], .070, 'funnel', 14); m.tube([f(top, y, x-s*.10), f(H_-.3, y, x-s*.10)], .070, 'hull_black', 14)
        for z in np.arange(1.2, H_, 1.66): mat = 'funnel' if z < top else 'hull_black'; c = f(z); rb(m, (min(c[0], c[0]-s*.30), -.50, z-.035), (max(c[0], c[0]-s*.30), .50, z+.035), mat, .008); m.tube([c+A([.185*np.cos(v), .185*np.sin(v), 0]) for v in lin(0, 2*PI, 25)[:-1]], .022, mat, 8, closed=True); heads(m, [c+A([-s*(.10 if abs(y) > .3 else .0)+s*.0, y, .036]) for y in (-.47, -.27, .27, .47)], [(0, 0, 1)]*4, mat, .016, .016, 6)
    z = .60*H_; x = A_-K_*z                                              # whistles: three domes on a platform on the fore side, steam from below
    for y in lin(-.95, .95, 20): rb(m, (x+.02, y-.010, z), (x+1.30, y+.010, z+.035), 'steel_grey', .002)
    [rb(m, a, b, 'steel_grey', .006) for a, b in (((x-.0, -1.0, z-.05), (x+1.34, -.94, z+.045)), ((x-.0, .94, z-.05), (x+1.34, 1.0, z+.045)), ((x+1.28, -1.0, z-.05), (x+1.34, 1.0, z+.045)))]; [m.tube([(x+1.25, s*.97, z-.03), (x+.02+.155*.9, s*.80, z-1.0)], .028, 'steel_grey', 10) for s in (-1, 1)]
    R = [(x+.05, -.97), (x+1.31, -.97), (x+1.31, .97), (x+.05, .97)]; [m.tube([(*p, z+h) for p in R], .014, 'steel_grey', 8) for h in (.45, .92)]; [m.cyl((px, py, z), (px, py, z+.93), .016, 'steel_grey', 10) for px, py in (*R[1:3], (x+.68, -.97), (x+.68, .97), (x+1.31, 0))]
    for y, r, h in ((0, .190, .78), (-.52, .145, .58), (.52, .145, .58)):
        c = (x+.66, y, z); sl(m, [(.050, -.55), (.050, .10), (.085, .12), (.085, .16), (.055, .18), (.055, .24), (r*.72, .30), (r*1.02, .335), (r*1.02, .365), (r*.55, .380), (.03, .385)], 'brass', c, 32, 60); sl(m, [(r*.90, .450), (r, .452), (r, .44+h*.72), (r*.94, .44+h*.84), (r*.66, .44+h*.95), (.040, .44+h), (.030, .46+h), (.046, .50+h), (.030, .54+h), (0, .55+h)], 'brass', c, 36, 70); m.cyl((c[0], y, z+.36), (c[0], y, z+.47), .024, 'brass', 14); m.disc((c[0], y, z+.452), r*.92, 'black', 28, -1)
    m.tube([(x+.66, -.54, z-.50), (x+.66, .54, z-.50)], .055, 'funnel', 14); m.tube([(x+.66, 0, z-.50), (x+.44, 0, z-.62), (x+.33, 0, z-.70)], .060, 'funnel', 14); m.tube([(x+.60, .18, z+.20), (x+.20, .20, z+.10), (x+.12, .22, z-.6), (x+.12+.155*(z-1), .22, .8)], .006, 'iron', 6)
    t = PI-.36; y = B_*np.sin(t); e = .065; W = [P(np.array(t+s*.075), zz, .18) for s in (-1, 1) for zz in (0.3, H_+.25)]      # ladder up the after side
    m.tube([W[0], W[1]], .021, 'steel_grey', 8); m.tube([W[2], W[3]], .021, 'steel_grey', 8); [m.cyl(W[0]+(W[1]-W[0])*u, W[2]+(W[3]-W[2])*u, .0125, 'steel_grey', 7, caps=False) for u in np.arange(.01, .985, .0165)]; [m.tube([W[j]+(W[j+1]-W[j])*u, P(np.array(t+s*.075), .3+(H_-.05)*u, .0)], .014, 'steel_grey', 6) for u in lin(.04, .96, 12) for j, s in ((0, -1), (2, 1))]
    for x, yb, zb in landing(x0):                                       # wire stays: eye plates under the black top, bottle screws at the deck
            s = np.sign(yb); zt = H_*.86; t = np.arctan2(s*B_*.95/B_, x*.3/A_); p = P(np.array(t), zt, .02); d = A([x, yb, zb]); u = norm(p-d); rb(m, tuple(d-[.07, .07, .03]), tuple(d+[.07, .07, .012]), 'hull_black', .003); m.cyl(d, d+u*.10, .020, 'hull_black', 10); m.tube([p, d+u*1.25], .0135, 'iron', 7, caps=False); rb(m, tuple(p-[.05, .012, .05]), tuple(p+[.05, .012, .05]), 'hull_black', .004); m.cyl(d+u*.30, d+u*1.10, .030, 'galvan', 12); [m.cyl(d+u*v, d+u*(v+.06), .040, 'galvan', 6) for v in (.30, 1.04)]; m.cyl(d+u*.05, d+u*.32, .016, 'steel', 8); m.cyl(d+u*1.08, d+u*1.28, .016, 'steel', 8)
    m.col = [(-K_*z-a_, -b_, z, -K_*(z+1.6)+a_, b_, z+1.6) for z in np.arange(0, H_, 1.6) for a_, b_ in ((A_*.95, B_*.55), (A_*.62, B_*.90))]; return m
def funnel_base():                                                      # casing round the foot of a funnel; it stays when the funnel has gone, with the torn stump inside
    m = Mesh(); C = 'hull_white'; T = lin(0, 2*PI, 97); E = lambda t, o, z: np.stack(np.broadcast_arrays((A_+o)*np.cos(t), (B_+o*.9)*np.sin(t), np.asarray(z, float)), -1); N = lambda t: norm(np.stack([B_*np.cos(t), A_*np.sin(t), 0*t], -1))
    m.grid([E(T, o, z) for o, z in ((1.07, 0), (1.07, .012), (1.00, .018), (1.00, .10))], C, closed=True); m.grid([E(T, 1.0-.10*(z-.1), z) for z in lin(.10, 1.10, 4)], C, closed=True); m.grid([E(T, o, z) for o, z in ((.90, 1.10), (.925, 1.11), (.925, 1.16), (.90, 1.175), (.45, 1.23), (.06, 1.29), (.05, 1.36), (.02, 1.36))], C, closed=True)
    t = even(150); heads(m, E(t, 1.035, .016), [(0, 0, 1)]*150, C); heads(m, E(t, 1.0, .06), N(t), C); heads(m, E(t, .905, 1.06), N(t), C); t = even(120); heads(m, E(t, .84, 1.185), [(0, 0, 1)]*120, C); heads(m, E(t, .12, 1.285), [(0, 0, 1)]*120, C)
    for t0 in even(12, .4):
        dt = .08/np.hypot(A_*np.sin(t0), B_*np.cos(t0)); tt = lin(t0-dt, t0+dt, 4); m.grid([E(tt, 1.011-.10*(z-.1), z) for z in (.11, 1.07)], C); [m.grid([[E(e, .99, .11), E(e, 1.011, .11)], [E(e, .893, 1.07), E(e, .914, 1.07)]], C, flip=f) for e, f in ((tt[0], False), (tt[-1], True))]; zz = np.arange(.17, 1.04, .105); [heads(m, E(np.full(len(zz), t0+dt*e), 1.011-.10*(zz-.1), zz), N(np.full(len(zz), t0)), C) for e in (-.55, .55)]
    for s in (-1, 1):                                                  # doors to the uptake space, closed by dogs, with louvres
        y = s*(B_+.855); g = Mesh(); rb(g, (-.36, -.030, .20), (.36, .006, .95), C, .012); [rb(g, (-.24, .004, .34+.085*k), (.24, .022, .375+.085*k), C, .006) for k in range(6)]; [(rb(g, (px-.02, .004, pz-.05), (px+.02, .030, pz+.05), 'steel_grey', .006), g.cyl((px, .0, pz), (px, .045, pz), .012, 'brass', 10)) for px in (-.30, .30) for pz in (.30, .575, .85)]; m.add(g, rotz(0 if s > 0 else PI), (.9, y-.02*s, 0))
    a, b = A_-.12, B_-.12; q = r_(4); t = lin(0, 2*PI, 193); hh = .30+.42*np.interp(t, lin(0, 2*PI, 41), np.append(w := q.random(40), w[0]))+.10*np.interp(t, lin(0, 2*PI, 131), np.append(v := q.random(130), v[0])); be = .10*np.interp(t, lin(0, 2*PI, 23), np.append(w2 := q.uniform(0, 1, 22), w2[0]))
    L = [np.stack([(a-be*u**2*2)*np.cos(t), (b-be*u**2*2)*np.sin(t), .02+(1.15+hh-.02)*u], -1) for u in lin(0, 1, 7)]; m.grid(L, 'rust', closed=True); m.grid(L, 'hull_black', flip=True, closed=True); m.tube(L[-1][:-1], .008, 'rust', 5, closed=True)
    m.grid([E(T, -.12, .05), E(T, -B_*.98, .05)], 'black', closed=True); [m.cyl((-3.0*np.sqrt(1-(y/2.9)**2), y, .55), (3.0*np.sqrt(1-(y/2.9)**2), y, .55), .035, 'rust', 8) for y in (-1.4, 0, 1.4)]
    m.col = [(-A_-.9*k, -B_-.85*l, 0, A_+.9*k, B_+.85*l, 1.25) for k, l in ((1., -.9), (.0, .3), (-.95, 1.))]; return m
def breakwater(w=17.):                                                  # plated V on the forecastle, its arms follow the sheer: lapped and riveted plates, rounded top, flanged knees abaft
    m = Mesh(); C = 'hull_white'; drop = lambda x: .054*x; L = float(np.hypot(4.5, w/2))
    for s in (-1, 1):
        d = A([-4.5, s*w/2])/L; n = A([-abs(d[1]), s*d[0]]); n = n if n[0] < 0 else -n                       # n points aft
        Q = lambda u, z, o=0.: A([d[0]*u*L+n[0]*o-.12*z, d[1]*u*L+n[1]*o, drop(d[0]*u*L)+z]); H = lambda u: 1.30-.25*u; F = A([-n[0], -n[1], .12]); flip = s > 0; row = lambda U, fz, o, nn, r=.014: heads(m, [Q(u, fz(u), o) for u in U], [nn]*len(U), C, r, .010)
        for k in range(4):
            a, b = k/4, (k+1)/4+(.012 if k < 3 else 0); o = -.010*(k % 2)
            for off, f in ((o-.008, flip), (o+.008, not flip)): m.grid([[Q(u, -.06+(H(u)+.06)*v, off) for u in lin(a, b, 5)] for v in lin(0, 1, 5)], C, flip=f)
            if k: zz = np.arange(.10, H(a)-.05, .09); [heads(m, [Q(a+e, z, -.019) for z in zz], [F]*len(zz), C, .014, .010) for e in (.003, .010)]
        U = np.arange(.006, .996, .0105); row(U, lambda u: .035, -.030, F); row(U, lambda u: .035, .032, -F); row(U, lambda u: H(u)-.10, -.019, F)
        for o0, o1, f in ((-.030, -.008, False), (.008, .032, True)): rbq = [[Q(u, z, o) for u in lin(0, 1, 9)] for z, o in ((-.05, o0 if not f else o1), (.07, o0 if not f else o1), (.078, o1 if not f else o0))]; m.grid(rbq, C, flip=flip if not f else not flip)
        m.tube([Q(u, H(u), 0) for u in lin(0, 1, 9)], .042, C, 12); m.tube([Q(1, z, 0) for z in lin(-.05, H(1), 3)], .034, C, 12)
        for u in lin(.07, .96, 9):                                     # knees: triangular webs with a flange along the sloping edge
            h = H(u)-.14; e = A([d[0], d[1], 0]); W = [Q(u, .0, .02), Q(u, .0, .66), Q(u, .10, .66), Q(u, h, .10), Q(u, h, .02)]
            for off, fl in ((-.006, 1), (.006, -1)): T_ = [p+e*off for p in W]; sg = fl*s; m.tris([[T_[0], T_[i], T_[i+1]][::1 if sg > 0 else -1] for i in range(1, 4)], C)
            a_, b_ = Q(u, .10, .66), Q(u, h, .10); G = [[p-e*.045, p+e*.045] for p in (a_, b_)]; m.grid(G, C); m.grid(G, C, flip=True); nn = np.cross(b_-a_, e); nn = nn if nn[2] > 0 else -nn; zz = lin(.06, .94, 8); [heads(m, [a_+(b_-a_)*v+e*c for v in zz], [nn]*8, C, .012, .009) for c in (-.028, .028)]; rb(m, tuple(Q(u, 0, .34)-[.05, .05, .0]-[.0, .0, .004]), tuple(Q(u, 0, .34)+[.05, .05, .012]), C, .003)
    m.tube([(-.12*z, 0, z) for z in lin(-.05, 1.32, 4)], .055, C, 14); return m
def cable(l=9.):                                                       # stud-link anchor cable of 3 3/8 inch iron, every link lying at right angles to the next
    m = Mesh(); R = .043; a, b = .215, .112; p = 2*(a-R); n = int(l/p); q = r_(4); t = lin(0, 2*PI, 29)[:-1]; c, s = np.cos(t), np.sin(t)
    for i in range(n):
        g = Mesh(); g.tube(np.column_stack([a*np.sign(c)*abs(c)**.80, b*np.sign(s)*abs(s)**.72, 0*t]), R*(1+.10*abs(c)**6), 'iron', 10, closed=True); g.tube([(0, y, 0) for y in (-b+.02, -b+.05, 0, b-.05, b-.02)], [.034, .026, .021, .026, .034], 'iron', 10)
        w = (PI/4 if i % 2 else -PI/4)+q.uniform(-.09, .09); m.add(g, rotx(w)@roty(q.uniform(-.03, .03)), ((i-(n-1)/2)*p, 0, b*abs(np.sin(w))+R+.001))
    return m
def collapsible(l=8.36, w=2.44):                                       # Engelhardt boat: clinker built float, canvas bulwark folded down under its rail, thwarts, stays and oars lashed on the sole
    m = Mesh(); n, K = 57, 6; u = .55*np.sin(lin(-PI/2, PI/2, n))+.45*lin(-1, 1, n); hw = lambda u: (w/2)*(1-abs(u)**2.7)**.62; top = lambda u: .43+.17*abs(u)**2.6; W = 'hull_white'; q_ = r_(8)
    P = lambda t, o=0.: np.column_stack([u*l/2*(1-.055*(1-t)**2), (hw(u)+o)*np.sin(t*PI/2)**.62, .02+.10*abs(u)**4*(1-t)+(top(u)-.02)*(1-np.cos(t*PI/2))**1.15-o*.35*(1-t)]); fl = lambda G, s: A(G)*[1, s, 1]
    for s in (-1, 1):
        for i in range(K): a, b = .04+.96*i/K, .04+.96*(i+1)/K; m.grid(fl([P(a, .017), P((a+b)/2, .009), P(b)], s), W, flip=s > 0); i and m.grid(fl([P(a), P(a, .017)], s), W, flip=s > 0)
        m.grid(fl([P(.0)*[1, 0, 1], P(.045, .017)], s), W, flip=s > 0); m.tube(fl(P(1)+[0, .008, -.012], s), .030, 'teak', 9); m.tube(fl(P(.80, .022), s), .016, 'teak', 7)
    k = P(0)[:, [0, 2]]; m.tube([(x, 0, z-.012) for x, z in k], .034, 'teak', 9); [m.tube([(s*l/2*(1-.055*(1-t)**2)+s*.004, 0, .12+(top(1)-.06)*t) for t in lin(0, 1, 7)], .034, 'teak', 9) for s in (-1, 1)]
    for y in np.arange(-1.12, 1.13, .14):                               # planked sole over the kapok and cork
        v = (max(0., 1-(min(abs(y)+.07, 1.2)/(w/2))**(1/.62)))**(1/2.7)*l/2-.05; m.box((-v, y-.067, .36), (v, y+.067, .395+q_.uniform(0, .004)), 'pine')
    t = lin(0, 2*PI, 161)[:-1]; E = lambda o, z: np.column_stack([(l/2-o*1.6)*np.sign(np.cos(t))*abs(np.cos(t))**.86, 0*t, 0*t])+np.column_stack([0*t, np.sign(np.sin(t))*np.maximum(0, hw(np.clip((l/2-o*1.6)*abs(np.cos(t))**.86/(l/2), 0, 1))-o), top(abs(np.cos(t))**.86)+z])
    for o, z, r, f in ((.075, .025, .046, 17), (.10, .085, .040, 23), (.065, .125, .034, 29)): m.tube(E(o, z)+np.column_stack([0*t, .007*np.sin(f*t), .006*np.cos(f*1.0*t+1)]), r*(1+.13*np.sin(f*t)+.08*np.sin(2.0*f*t+1)), 'canvas', 9, closed=True)      # folds of the bulwark
    e = E(.085, .175); m.tube(e, .027, 'teak', 9, closed=True)
    for i in range(5, 160, 10):                                         # lashings round canvas and rail
        c = e[i]+[0, 0, -.068]; r = norm(A([0, np.sign(e[i][1]+1e-9), 0]) if abs(e[i][0]) < l/2-.35 else A([np.sign(e[i][0]), 0, 0])); m.tube([c+r*.078*np.cos(a)+A([0, 0, 1])*.108*np.sin(a) for a in lin(0, 2*PI, 15)[:-1]], .007, 'rope', 5, closed=True)
    for x in (-2.5, -1.25, 0., 1.25, 2.5):                                # thwarts folded flat with their hinged legs; steel stays of the bulwark
        b = hw(x/(l/2))-.20; rb(m, (x-.13, -b, .402), (x+.13, b, .430), 'oak', .006); [rb(m, (x+e-.016, s*.52-.20, .430), (x+e+.016, s*.52+.20, .438), 'steel_dark', .002) for s in (-1, 1) for e in (-.085, .085)]; [m.cyl((x-.11, s*.72, .440), (x+.11, s*.72, .440), .008, 'steel_dark', 8) for s in (-1, 1)]
    for x in np.arange(-3.1, 3.2, .62):
        for s in (-1, 1): b = hw(x/(l/2))-.17; g = Mesh(); g.box((-.23, -.013, 0), (.23, .013, .007), 'steel_dark'); g.cyl((-.21, 0, .007), (-.21, 0, .016), .012, 'steel', 8); g.cyl((.21, 0, .007), (.21, 0, .016), .012, 'steel', 8); m.add(g, rotz(s*.20), (x+.05, s*(b-.03), .432))
    for k in range(4):                                                  # two pairs of oars and a boat-hook under three lashings
        y = -.20+.10*k; d = 1 if k % 2 else -1; m.tube([(-d*2.25, y, .462), (d*1.35, y, .462)], .023, 'pine', 10); g = Mesh(); g.tube([(0, 0, 0), (.14, 0, 0), (.50, 0, 0), (.86, 0, 0), (.90, 0, 0)], [.022, .026, .020, .012, .004], 'pine', 8); rb(g, (.10, -.055, -.007), (.88, .055, .007), 'pine', .005); m.add(g, rotz(0 if d > 0 else PI), (d*1.33, y, .462))
    m.tube([(-1.9, .24, .458), (2.05, .24, .458)], .018, 'oak', 9); m.tube([(2.05, .24, .458), (2.16, .24, .458), (2.22, .20, .458), (2.17, .165, .458)], [.016, .013, .010, .005], 'iron', 7); [m.tube([(x, -.27, .434), (x, -.25, .488), (x, 0, .494), (x, .26, .486), (x, .29, .434)], .008, 'rope', 6) for x in (-1.6, .1, 1.65)]
    for s in (-1, 1):                                                   # grab lines with corks, rowlock plates, ring bolts
        X = lin(-3.5, 3.5, 11); Y = lambda x: s*(hw(x/(l/2))+.045); z = lambda x: float(top(x/(l/2)))-.055
        for x0, x1 in zip(X, X[1:]): xm = (x0+x1)/2; m.tube([(x0, Y(x0), z(x0)), (x0*.75+x1*.25, Y(x0*.75+x1*.25)+s*.006, z(x0)-.12), (xm, Y(xm)+s*.008, z(xm)-.15), (x0*.25+x1*.75, Y(x0*.25+x1*.75)+s*.006, z(x1)-.12), (x1, Y(x1), z(x1))], .009, 'rope', 6, caps=False); m.cyl((xm-.05, Y(xm)+s*.010, z(xm)-.150), (xm+.05, Y(xm)+s*.010, z(xm)-.150), .024, 'cork', 9)
        [m.tube([(x+.0, Y(x)-s*.02, z(x)+.014), (x, Y(x)+s*.006, z(x)+.010), (x, Y(x)+s*.004, z(x)-.012)], .008, 'iron', 6) for x in X]
        x = s*(l/2-.55); m.cyl((x, 0, .395), (x, 0, .47), .016, 'iron', 8); m.tube([(x+.045*np.cos(a), 0, .505+.045*np.sin(a)) for a in lin(0, 2*PI, 15)[:-1]], .010, 'iron', 7, closed=True)
    from deckgear import rope; a = lin(0, 2*PI*3.6, 90); rope(m, np.column_stack([-3.05+(.25-.012*a/PI/2)*np.cos(a), (.25-.012*a/PI/2)*np.sin(a), .415+.021*(a/(2*PI))]), .011)      # painter coiled at the stern
    return m
FUNNELS = {'funnel': 245, 'funnel2': 366, 'funnel3': 490, 'funnel4': 611}      # feet from the bow
LIB = dict(**{n: ((lambda f=f: funnel((425-f)*.3048)), 0, 0, (0, 0), 1) for n, f in FUNNELS.items()}, funnel_base=(funnel_base, 0, 0, (0, 0), 1), breakwater=(breakwater, 0, 0, (0, 0), 1), chain=(cable, 0, 0, (0, 0), 1), collapsible=(collapsible, 0, 0, (0, 0), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    for k, v in LIB.items(): T = v[0]().arrays()[0]; assert np.isfinite(T).all(), k; print(f'{k:15s}{len(T):7d} tris lo {T.reshape(-1, 3).min(0).round(3)} hi {T.reshape(-1, 3).max(0).round(3)} foot {v[3]}')
