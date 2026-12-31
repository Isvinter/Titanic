"""Upholstered and carved seating: buttoned sofas and easy chairs with rolled arms, saloon chairs in oak and leather, carved mahogany armchairs, steerage chairs, stools, couches. Origin on the floor, back towards -x, sitter faces +x."""
import numpy as np
from meshlib import *
from props import rb, legs
F = lambda f, *a, **k: (lambda: f(*a, **k))
PI = np.pi; lin = np.linspace; r_ = np.random.default_rng
def ease(n, k=3.): u = lin(-1, 1, n); return np.sign(u)*(1-(1-abs(u))**1.0)*1.0 if k == 1 else np.sin(u*PI/2)*.55+u*.45          # samples closer together at the edges
def tufts(s, t, a, b):                                                 # diamond buttoning: 0 on the pleats and buttons, 1 on the pillows; s along, t across, buttons a apart across and b apart along
    p, q = t/a+s/b, t/a-s/b; f = np.clip(abs(np.sin(PI*p)*np.sin(PI*q)), 0, 1)**.36; g = lambda v: v-np.round(v); u = np.hypot(g(p), g(q)); return f-.55*np.exp(-(u/.085)**2)
def panel(m, w, h, t, mat, M=None, c=(0, 0, 0), tuft=None, depth=.02, crown=.18, cord=.0045, bend=None, p=9., n=(33, 33), nails=None):
    """Upholstered panel: width w along y, height h along z, thickness t towards +x, then bent, turned by M and moved to c."""
    if tuft: n = (max(n[0], int(w/tuft[0]*13)|1), max(n[1], int(h/tuft[1]*13)|1))
    U, V = np.meshgrid(ease(n[0]), ease(n[1])); e = np.clip((1-abs(U)**p)*(1-abs(V)**p), 0, 1)**.42; X = t*e*(1-crown+crown*(1-U*U)*(1-V*V)); edge = np.clip(np.minimum((1-abs(U))*w/2, (1-abs(V))*h/2)/.05, 0, 1)
    if tuft: X = X-depth*(1-tufts(V*h/2, U*w/2, *tuft))*edge
    B = (lambda P: P) if bend is None else bend; M = np.eye(3) if M is None else A(M, float); T = lambda P: B(A(P, float))@M.T+A(c, float); m.grid(T(np.stack([X, U*w/2, V*h/2], -1)), mat)
    k = np.concatenate([[(u, -1) for u in lin(-1, 1, 25)[:-1]], [(1, v) for v in lin(-1, 1, 25)[:-1]], [(u, 1) for u in lin(1, -1, 25)[:-1]], [(-1, v) for v in lin(1, -1, 25)[:-1]]])
    if cord: m.tube(T([(.002, u*w/2, v*h/2) for u, v in k]), cord, mat, 6, closed=True)
    if tuft:
        i = np.arange(-40, 41); P = [(a+b, a-b) for a in i for b in i if abs(a+b)*tuft[0]/2 < w/2-.035 and abs(a-b)*tuft[1]/2 < h/2-.035]
        for a, b in P: y, z = a*tuft[0]/2, b*tuft[1]/2; u, v = 2*y/w, 2*z/h; x = t*((1-abs(u)**p)*(1-abs(v)**p))**.42*(1-crown+crown*(1-u*u)*(1-v*v))-depth*1.5; g = Mesh(); g.lathe([(.011, -.002), (.0105, .003), (.006, .006), (0, .007)], mat, n=10); o, q = T([(x, y, z)])[0], T([(x+.01, y, z)])[0]; m.add(g, frame(q-o), o)
    if nails: L = 2*(w+h); N = int(L/nails); [m.add(NAIL, frame(M@A([1., 0, 0])), T([(.001, *pt)])[0]) for pt in around(w-.012, h-.012, N)]
    return m
def frame(n): n = norm(A(n, float)); a = norm(np.cross(n, [0, 1., 0] if abs(n[1]) < .9 else [1., 0, 0])); return np.stack([a, np.cross(n, a), n], 1)      # turns +z into n
def around(w, h, n):
    for d in lin(0, 2*(w+h), n, endpoint=False):
        yield (d-w/2, -h/2) if d < w else (w/2, d-w-h/2) if d < w+h else (w/2-(d-w-h), h/2) if d < 2*w+h else (-w/2, h/2-(d-2*w-h))
NAIL = Mesh(); NAIL.lathe([(.0052, 0), (.0044, .0022), (.0022, .0038), (0, .0042)], 'brass', n=7)
def rrect(x0, x1, y0, y1, r, n=6):                                     # rounded rectangle, counter-clockwise
    return A([(cx+r*np.cos(a), cy+r*np.sin(a)) for cx, cy, a0 in ((x1-r, y1-r, 0), (x0+r, y1-r, PI/2), (x0+r, y0+r, PI), (x1-r, y0+r, 1.5*PI)) for a in lin(a0, a0+PI/2, n)])
def squab(m, lo, hi, mat, crown=.022, r=.045, cord=.005, sag=.0, taper=1., sd=1, box=True):          # loose or tight seat cushion with piped edges; taper: width at the back over width at the front
    x0, y0, z0 = lo; x1, y1, z1 = hi; O = rrect(x0, x1, y0, y1, r, 7); O = np.concatenate([[p+(q-p)*t for t in lin(0, 1, max(2, int(np.hypot(*(q-p))/.03)+1), endpoint=False)] for p, q in zip(O, np.roll(O, -1, 0))]); O = np.vstack([O, O[:1]]); c = A([(x0+x1)/2, (y0+y1)/2]); q = r_(sd); ph = q.uniform(0, 6, 6)
    def W(P): P = A(P, float); k = taper+(1-taper)*np.clip((P[..., 0]-x0)/(x1-x0), 0, 1); P[..., 1] = c[1]+(P[..., 1]-c[1])*k; return P
    def ringz(s, z): return [(c[0]+(x-c[0])*s, c[1]+(y-c[1])*s, z+(0 if s > .999 else crown*(1-s**2.4)-sag*(1-s*s)*np.exp(-((x-c[0])*s/.16)**2-((y-c[1])*s/.17)**2)+.0025*(1-s)*np.sin(17*x*s+ph[0])*np.sin(15*y*s+ph[1]))) for x, y in O]
    h = z1-z0; S = [(1, z0)]+[(1+.012*np.sin(PI*k), z0+h*k) for k in lin(.15, .85, 6)]+[(1, z1)]; m.grid(W([ringz(1., z) if s == 1 else [(c[0]+(x-c[0])*s, c[1]+(y-c[1])*s, z) for x, y in O] for s, z in S]), mat, closed=True); T = W([ringz(s, z1) for s in (1, .985, .95, .9, .8, .68, .54, .40, .26, .12, 0)]); m.grid(T, mat, closed=True, U=T[..., [1, 0]])
    m.grid(W([[(x, y, z0) for x, y in O], [(*c, z0) for _ in O]]), mat, closed=True, flip=True); [m.tube(W([(x, y, z) for x, y in O[:-1]]), cord, mat, 6, closed=True) for z in ((z0+.006, z1) if box else (z1,))]; return m
def sweep(m, prof, t0, t1, fn, mat, nt=25, tuft=None, span=(0, 1e9), depth=.02, puff=.0, rise=None, ends=(1, 1), cord=.005):
    """Closed profile (points p, q, counter-clockwise) drawn along t from t0 to t1, buttoned between the lengths span; fn(p, q, t) -> xyz arrays; ends closed with flat faces and piping."""
    P = A(prof, float); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.vstack([P, P[:1]]), axis=0).T))]); k = max(60, int(L[-1]/(.0095 if tuft else .02))); s = lin(0, L[-1], k+1); Q = np.stack([np.interp(s, L, np.append(P[:, i], P[0, i])) for i in (0, 1)], 1); d = np.gradient(Q, axis=0); d[0] = d[-1] = Q[1]-Q[-2]; N = norm(np.stack([d[:, 1], -d[:, 0]], 1))
    if tuft: nt = max(nt, int((t1-t0)/tuft[0]*13)|1)
    t = t0+(t1-t0)*(ease(nt)+1)/2; S, Tm = np.meshgrid(s, t, indexing='ij'); D = np.zeros_like(S); tm, sm = (t0+t1)/2, (max(span[0], 0)+min(span[1], L[-1]))/2; e = np.minimum(np.clip((S-span[0])/.05, 0, 1), np.clip((span[1]-S)/.05, 0, 1))*np.clip(np.minimum(Tm-t0, t1-Tm)/.05, 0, 1)
    if tuft: D = D-depth*(1-tufts(S-sm, Tm-tm, *tuft))*e
    D = D-puff*(1-np.clip(np.minimum(Tm-t0, t1-Tm)/.03, 0, 1))**2; p, q = Q[:, None, 0]+N[:, None, 0]*D, Q[:, None, 1]+N[:, None, 1]*D
    if rise is not None: q = rise(q, Tm)
    G = np.stack(fn(p, q, Tm), -1); c = G[:-1].reshape(-1, 3).mean(0); g = Mesh(); g.grid(G.transpose(1, 0, 2), mat, closed=True); T, NN = g.arrays()[:2]; out = ((T.mean(1)-c)*NN.mean(1)).sum(1).mean() > 0
    if not out: g = Mesh(); g.grid(G.transpose(1, 0, 2), mat, closed=True, flip=True)
    m.add(g)
    for i, on in zip((0, -1), ends):
        if not on: continue
        R = G[:-1, i]; o = R.mean(0); n = norm(G[:-1, i].mean(0)-G[:-1, i-1 if i else 1].mean(0)); K = [(R[a], R[(a+1) % len(R)]) for a in range(len(R))]; f = ear(Q[:-1]); TT = [[R[a], R[b], R[d_]] for a, b, d_ in f]; nn = np.cross(TT[0][1]-TT[0][0], TT[0][2]-TT[0][0]); TT = TT if np.dot(nn, n) > 0 else [t_[::-1] for t_ in TT]; m.tris(TT, mat); cord and m.tube(R[::2], cord, mat, 6, closed=True)
    if tuft:
        i = np.arange(-60, 61); w, h = t1-t0, min(span[1], L[-1])-max(span[0], 0)
        for a in i:
            for b in i:
                y, z = (a+b)*tuft[0]/2, (a-b)*tuft[1]/2
                if abs(y) < w/2-.035 and abs(z) < h/2-.03: k_ = np.interp(sm+z, s, np.arange(len(s))); j = int(round(k_)); x = Q[j]-N[j]*depth*1.45; xo = x+N[j]*.01; f = lambda v: A([float(np.squeeze(u)) for u in fn(A([v[0]]), A([v[1] if rise is None else rise(A([v[1]]), A([tm+y]))[0]]), A([tm+y]))]); g = Mesh(); g.lathe([(.011, -.002), (.0105, .003), (.006, .006), (0, .007)], mat, n=10); m.add(g, frame(f(xo)-f(x)), f(x))
    return m
def ear(P):                                                            # triangles of a simple polygon
    P = A(P, float); I = list(range(len(P))); ar = (P[:, 0]*np.roll(P[:, 1], -1)-np.roll(P[:, 0], -1)*P[:, 1]).sum(); I = I if ar > 0 else I[::-1]; T = []; cr = lambda a, b, c: (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    while len(I) > 3:
        for k in range(len(I)):
            a, b, c = I[k-1], I[k], I[(k+1) % len(I)]
            if cr(P[a], P[b], P[c]) <= 1e-12: continue
            O = P[[j for j in I if j not in (a, b, c)]]
            if len(O) and ((((P[b]-P[a])[0]*(O[:, 1]-P[a][1])-(P[b]-P[a])[1]*(O[:, 0]-P[a][0])) > 1e-9) & (((P[c]-P[b])[0]*(O[:, 1]-P[b][1])-(P[c]-P[b])[1]*(O[:, 0]-P[b][0])) > 1e-9) & (((P[a]-P[c])[0]*(O[:, 1]-P[c][1])-(P[a]-P[c])[1]*(O[:, 0]-P[c][0])) > 1e-9)).any(): continue
            T.append((a, b, c)); I.pop(k); break
        else: I.pop(min(range(len(I)), key=lambda k: abs(cr(P[I[k-1]], P[I[k]], P[I[(k+1) % len(I)]]))))      # only straight runs left
    T.append(tuple(I)); return T
def castor(m, x, y, h, wood, r=.028):
    m.lathe([(.012, .035), (.017, .045), (.014, .060), (r*.72, .075), (r*.62, h*.52), (r*1.15, h*.62), (r*.85, h*.68), (r*1.2, h*.80), (r*1.25, h)], wood, (x, y, 0), 16); m.lathe([(.016, .040), (.019, .044), (.018, .066), (.014, .072)], 'brass', (x, y, 0), 12); m.cyl((x-.008, y-.009, .016), (x-.008, y+.009, .016), .016, 'brass', 14)
def arc(c, r, a0, a1, n=11): return [(c[0]+r*np.cos(a), c[1]+r*np.sin(a)) for a in lin(a0, a1, n)]
def sofa(w=1.7, mat='velvet_red', wood='mahogany', tuft=(.155, .19), D=.80, fringe=True, camel=.05, seat=None):      # rolled arms, buttoned back, piped squabs
    m = Mesh(); xf, xb = D-.42, -.42; ai = w/2-.175
    for s in (-1, 1): castor(m, xf-.06, s*(w/2-.075), .20, wood); m.tube([(xb+.10, s*(w/2-.08), .20), (xb+.075, s*(w/2-.075), .10), (xb+.03, s*(w/2-.07), 0)], [.028, .023, .017], wood, 8)
    rb(m, (xb+.06, -w/2+.035, .185), (xf-.02, w/2-.035, .225), wood, .008); m.tube([(xf-.018, y, .205) for y in (-w/2+.04, w/2-.04)], .009, wood, 8); m.box((xb+.07, -w/2+.05, .22), (xf-.035, w/2-.05, .325), mat); panel(m, w-.10, .105, .020, mat, c=(xf-.038, 0, .278), n=(25, 9), p=14)
    if fringe:
        for y in np.arange(-w/2+.055, w/2-.05, .0125): m.tube([(xf-.012, y, .222), (xf-.010, y+.002, .178), (xf-.011, y, .150)], [.0035, .0045, .0055], 'gilt' if fringe == 'gilt' else mat, 5)
    n = seat or max(1, round((2*ai)/.62))
    for i in range(n): a, b = -ai+2*ai*i/n, -ai+2*ai*(i+1)/n; squab(m, (-.235, a+.004, .325), (xf-.012, b-.004, .452), mat, sd=i, sag=.012)
    back = [(-.205, .30), (-.215, .46), (-.255, .72), (-.285, .84), *arc((-.345, .845), .062, .10, PI*.98, 12), (-.392, .76), (-.375, .22), (-.30, .22)]; k = lambda q, y: np.where(q > .5, q+(q-.5)/.4*camel*(1-(2*y/w)**2), q)
    sweep(m, back, -w/2+.06, w/2-.06, lambda p, q, t: (p+0*t, t+0*p, q+0*t), mat, tuft=tuft, span=(.13, .66), depth=.024, rise=k)
    for s in (-1, 1):
        prof = [(0, .30), (0, .50), (.006, .545), *arc((.076, .560), .070, PI*.95, -PI*.42, 16), (.098, .44), (.100, .22), (.02, .22)][::-1]
        sweep(m, prof, -.33, xf-.03, lambda p, q, t, s=s: (t+0*p, s*(ai+p)+0*t, q+0*t), mat, nt=15, puff=.004)
        x = xf-.030; g = Mesh(); g.lathe([(.040, 0), (.043, .006), (.034, .012), (.022, .009), (.014, .015), (0, .018)], wood, n=20); m.add(g, frame((1, 0, 0)), (x, s*(ai+.076), .560))
    m.col = [(xb, -w/2, 0, xf, w/2, .46), (xb, -w/2, .46, -.20, w/2, .92), *[(xb, min(s*ai, s*w/2), .46, xf-.03, max(s*ai, s*w/2), .62) for s in (-1, 1)]]; return m
def armchair(mat='velvet_green', wood='mahogany', fringe=True, tuft=(.135, .17), camel=.045): return sofa(.76, mat, wood, tuft, .78, fringe, camel, 1)
def bar_(m, P, w, t, wood, up=(1, 0, 0)):                              # shaped rail: path with width w (list) across it and thickness t
    P = A(P, float); w = np.broadcast_to(A(w, float), len(P)); T = norm(np.gradient(P, axis=0)); n = norm(np.cross(T, np.broadcast_to(A(up, float), P.shape))); u = np.cross(n, T); a = lin(0, 2*PI, 17); q = lambda v, e: np.sign(v)*abs(v)**e
    G = [p+np.outer(q(np.cos(a), .5)*W/2, e)+np.outer(q(np.sin(a), .5)*t/2, f) for p, W, e, f in zip(P, w, n, u)]; m.grid(G, wood, closed=True); [m.tris([[P[i], G[i][(k+1) if j else k], G[i][k if j else k+1]] for k in range(16)], wood) for i, j in ((0, 1), (-1, 0))]; return m
def nails(m, P, n, axis): [m.add(NAIL, frame(axis), p) for p in A(P)]
def saloon(wood='oak', mat='leather_green', arm=True):                 # chair of the first-class dining saloon: carved oak, turned front legs, padded back, brass nails
    m = Mesh(); wf, wb = .245, .205
    for s in (-1, 1):
        m.lathe([(.017, 0), (.021, .012), (.015, .035), (.019, .055), (.013, .085), (.021, .20), (.024, .255), (.014, .275), (.025, .290), (.025, .305), (.018, .315)], wood, (.195, s*wf, 0), 18); rb(m, (.170, s*wf-.025, .315), (.220, s*wf+.025, .425), wood, .004); bar_(m, [(-.262, s*wb, 0), (-.225, s*wb, .22), (-.215, s*wb, .43), (-.235, s*wb, .66), (-.292, s*wb, 1.02)], [.030, .034, .038, .034, .030], .036, wood); m.lathe([(.017, 0), (.022, .010), (.013, .022), (.020, .040), (.012, .058), (0, .064)], wood, (-.292, s*wb, 1.018), 14); m.tube([(-.225, s*(wb-.0), .16), (.0, s*(wb+wf)/2, .15), (.19, s*wf, .145)], [.010, .016, .010], wood, 9)
        bar_(m, [(-.215, s*wb, .392), (.20, s*wf, .392)], .062, .026, wood, (0, 1, 0))
    m.tube([(-.01, -(wb+wf)/2, .15), (-.01, 0, .15), (-.01, (wb+wf)/2, .15)], [.010, .018, .010], wood, 9); bar_(m, [(.20, -wf, .392), (.20, wf, .392)], .062, .026, wood); bar_(m, [(-.215, -wb, .392), (-.215, wb, .392)], .062, .026, wood)
    squab(m, (-.21, -.252, .422), (.226, .252, .468), mat, .020, .02, .004, taper=.84, box=False); nails(m, [(.227, y, .430) for y in lin(-.235, .235, 24)], 0, (1, 0, 0)); [nails(m, [(x, s*(.252*(.84+.16*(x+.21)/.436)+.0005), .430) for x in lin(-.19, .21, 20)], 0, (0, s, 0)) for s in (-1, 1)]
    a = .155; M = roty(-a); c = A([-.262, 0, .765]); bar_(m, [c+M@A([0, y, -.185]) for y in (-wb, wb)], .045, .028, wood); y = lin(-wb-.005, wb+.005, 25); bar_(m, [c+M@A([-.004, v, .205+.026*np.cos(v/wb*PI*.5)**2]) for v in y], .062+.040*np.cos(y/wb*PI/2)**2, .030, wood)
    panel(m, 2*wb-.045, .335, .030, mat, M, c+M@A([.004, 0, .002]), nails=.021); panel(m, 2*wb-.045, .335, .016, mat, M@rotz(PI), c-M@A([.010, 0, 0]))
    g = Mesh(); g.lathe([(.034, 0), (.036, .005), (.029, .009), (.024, .006), (.012, .012), (0, .014)], wood, n=20); [g.tube([(.030*np.cos(b), .030*np.sin(b), .006), (.019*np.cos(b), .019*np.sin(b), .012)], [.004, .006], wood, 6) for b in np.arange(8)*PI/4]; m.add(g, M@frame((1, 0, 0)), c+M@A([.012, 0, .232]))
    for s in (-1, 1): g = [c+M@A([.012, s*v, .222+z]) for v, z in ((.045, 0), (.075, .010), (.105, .002), (.130, -.012), (.150, -.004), (.140, .008), (.128, .002))]; m.tube(g, [.007, .008, .007, .006, .005, .004, .003], wood, 7)      # carved scrolls beside the rosette
    if arm:
        for s in (-1, 1): bar_(m, [(-.243, s*(wb+.004), .685), (-.15, s*(wb+.022), .690), (-.02, s*(wf+.008), .682), (.10, s*(wf+.014), .672), (.150, s*(wf+.012), .672), (.172, s*(wf+.010), .660)], [.030, .036, .048, .054, .050, .036], .026, wood, (0, 0, 1)); m.cyl((.162, s*(wf+.010)-.026, .652), (.162, s*(wf+.010)+.026, .652), .020, wood, 14); m.lathe([(.018, 0), (.020, .02), (.012, .04), (.020, .12), (.013, .17), (.019, .19), (.017, .235)], wood, (.135, s*wf, .425), 14); panel(m, .20, .040, .014, mat, np.stack([A([0, 0, 1.]), A([1., 0, 0]), A([0, 1., 0])], 1), (-.02, s*(wf+.004), .694), cord=.0025, n=(21, 9))
    return m
def louis(wood='mahogany', mat='velvet_red'):                          # carved armchair with oval back, scrolled arms and cabriole legs
    m = Mesh(); L = [(0, .40), (.022, .33), (.016, .24), (-.004, .13), (.004, .045), (.020, .012)]; R = [.027, .032, .024, .016, .0135, .020]
    from scipy.interpolate import CubicSpline as CS; u = lin(0, 5, 26); f = CS(range(6), A(L)); g_ = np.interp(u, range(6), R)
    for s in (-1, 1):
        m.tube([(.185+.8*d, s*(.215+.5*d), z) for d, z in f(u)], g_, wood, 12); m.lathe([(0, 0), (.020, .003), (.024, .014), (.016, .026), (0, .03)], wood, (.203, s*.226, 0), 14)
        m.tube([(-.268, s*.180, 0), (-.225, s*.185, .22), (-.212, s*.190, .42), (-.232, s*.172, .56), (-.250, s*.140, .625)], [.015, .020, .024, .018, .015], wood, 11)
        m.tube([(-.268, s*.196, .745), (-.18, s*.246, .735), (-.05, s*.268, .712), (.06, s*.262, .690), (.110, s*.252, .672), (.118, s*.250, .648), (.098, s*.250, .642)], [.013, .016, .018, .019, .018, .015, .010], wood, 11); m.tube([(.085, s*.256, .680), (.055, s*.262, .60), (.085, s*.250, .51), (.125, s*.236, .425)], [.013, .015, .017, .019], wood, 10)
        G = [[(-.055+.085*np.cos(t)*np.cos(p), s*.262+.024*np.sin(t)*np.cos(p)-.012*s*(np.cos(t)*np.cos(p)*.5), .722-.10*(np.cos(t)*np.cos(p)*.085)+.022*np.sin(p)) for t in lin(0, 2*PI, 21)] for p in lin(-.2, PI/2, 7)]; m.grid(G, mat, closed=True)
    y = lin(-1, 1, 21); bar_(m, [(.205+.018*(1-v*v), v*.222, .392-.012*np.cos(v*PI)) for v in y], .060+.014*np.cos(y*PI), .028, wood); bar_(m, [(-.212, -.19, .395), (-.212, .19, .395)], .055, .026, wood); [bar_(m, [(-.21, s*.192, .395), (.20, s*.222, .395)], .055, .026, wood, (0, 1, 0)) for s in (-1, 1)]
    squab(m, (-.20, -.232, .420), (.222, .232, .478), mat, .026, .03, .004, taper=.86, box=False); nails(m, [(.224, v, .431) for v in lin(-.205, .205, 24)], 0, (1, 0, 0))
    M = roty(-.17); c = A([-.272, 0, .800]); t = lin(0, 2*PI, 49); E = lambda k, x: [c+M@A([x-.030*np.cos(b)**2*0, .205*k*np.cos(b), .190*k*np.sin(b)]) for b in t[:-1]]; m.tube(E(1, 0), .0165, wood, 10, closed=True); m.tube(E(.925, .010), .005, wood, 6, closed=True)
    for sgn, th in ((1, .034), (-1, .018)): G = [[c+M@A([sgn*(.002+th*(1-k**2.6)), .190*k*np.cos(b), .175*k*np.sin(b)]) for b in t] for k in (1, .97, .92, .84, .72, .56, .38, .2, 0)]; m.grid(G, mat, closed=True, flip=sgn < 0, U=A(G)[..., [1, 2]])
    nails(m, [c+M@A([.004, .183*np.cos(b), .168*np.sin(b)]) for b in lin(0, 2*PI, 46, endpoint=False)], 0, M@A([1., 0, 0]))
    for s in (-1, 1): m.tube([c+M@A([.004, s*a, .196+b]) for a, b in ((0, .030), (.022, .022), (.045, .006), (.066, .004), (.078, -.012), (.068, -.018))], [.011, .010, .009, .007, .005, .003], wood, 8)      # crest: a bow with a shell
    [m.tube([c+M@A([.006, 0, .196]), c+M@A([.012, .026*np.sin(b), .196+.034*np.cos(b)])], [.004, .0065], wood, 6) for b in lin(-1.2, 1.2, 7)]; return m
def steerage(wood='pine', plate=True):                                  # third-class chair: saddle seat, turned legs with stretchers, spindle back with bent crest rail
    m = Mesh(); O = [(.215*np.cos(b)*(1 if np.cos(b) > 0 else .92), (.222-.022*(np.cos(b) < 0)*abs(np.cos(b)))*np.sign(np.sin(b))*abs(np.sin(b))**.72) for b in lin(0, 2*PI, 49)]; dish = lambda x, y: .440-.013*np.exp(-((x+.05)/.10)**2-((abs(y)-.085)/.075)**2)+.004*np.exp(-(y/.03)**2)*(x > 0)
    m.grid([[(x*k, y*k, .403) for x, y in O] for k in (0, 1.0)][::-1], wood, closed=True, flip=True); T = A([[(x*.94, y*.94, .403) for x, y in O], [(x, y, .414) for x, y in O], [(x, y, .430) for x, y in O], [(x*.975, y*.975, .439) for x, y in O]]+[[(x*k, y*k, dish(x*k, y*k)) for x, y in O] for k in (.92, .82, .7, .56, .42, .28, .14, 0)]); m.grid(T, wood, closed=True, U=np.stack([T[..., 1]+T[..., 2], T[..., 0]], -1))
    prof = lambda k: .0105+.0065*np.sin(PI*min(1, k*1.15))**2+.003*np.exp(-((k-.42)/.03)**2)+.003*np.exp(-((k-.72)/.03)**2)
    for x, y, ex, ey in ((.145, -.150, .215, -.200), (.145, .150, .215, .200), (-.145, -.140, -.235, -.185), (-.145, .140, -.235, .185)): k = lin(0, 1, 21); m.tube([(ex+(x-ex)*q, ey+(y-ey)*q, .405*q) for q in k], [prof(q) for q in k], wood, 10)
    P = lambda x, y, ex, ey, q: A([ex+(x-ex)*q, ey+(y-ey)*q, .405*q]); f, b = [P(.145, s*.150, .215, s*.200, .36) for s in (-1, 1)], [P(-.145, s*.140, -.235, s*.185, .36) for s in (-1, 1)]; [m.tube([a, (a+c)/2, c], [.008, .013, .008], wood, 8) for a, c in zip(f, b)]; m.tube([(f[0]+b[0])/2, (f[0]+b[0]+f[1]+b[1])/4, (f[1]+b[1])/2], [.008, .013, .008], wood, 8)
    cr = lambda y, z: A([-.285-.0*z-.030*(1-(y/.205)**2)+.03, y, z]); y = lin(-.215, .215, 21); bar_(m, [cr(v, .868+.012*np.cos(v/.215*PI/2)) for v in y], .072+.012*np.cos(y/.215*PI/2), .019, wood, (1, 0, 0))
    for i, v in enumerate(lin(-.098, .098, 5)): e = cr(v*1.32, .840); o = A([-.168+.010*(v/.098)**2, v, .432]); k = lin(0, 1, 13); m.tube([o+(e-o)*q for q in k], [.0062+.0035*np.sin(PI*q)**2 for q in k], wood, 8)
    for s in (-1, 1): e = cr(s*.196, .880); o = A([-.128, s*.146, .432]); k = lin(0, 1, 17); m.tube([o+(e-o)*q for q in k], [.0085+.0045*np.sin(PI*q)**2+.003*np.exp(-((q-.3)/.03)**2) for q in k], wood, 9)
    return m
def stool(mat='velvet_red', wood='mahogany'):
    m = Mesh()
    for x in (-.13, .13):
        for y in (-.16, .16): m.lathe([(.011, 0), (.017, .012), (.012, .03), (.016, .06), (.010, .08), (.017, .22), (.020, .26), (.013, .275), (.021, .29), (.021, .31)], wood, (x, y, 0), 14); rb(m, (x-.022, y-.022, .31), (x+.022, y+.022, .405), wood, .004)
    [bar_(m, [(x, -.16, .372), (x, .16, .372)], .060, .024, wood) for x in (-.13, .13)]; [bar_(m, [(-.13, y, .372), (.13, y, .372)], .060, .024, wood, (0, 1, 0)) for y in (-.16, .16)]; [m.tube([(-.13, s*.16, .13), (0, s*.16, .13), (.13, s*.16, .13)], [.007, .012, .007], wood, 8) for s in (-1, 1)]; m.tube([(0, -.16, .13), (0, 0, .13), (0, .16, .13)], [.007, .012, .007], wood, 8)
    squab(m, (-.160, -.190, .402), (.160, .190, .452), mat, .028, .025, .004, box=False); [nails(m, [(s*.1605, y, .411) for y in lin(-.175, .175, 18)], 0, (s, 0, 0)) for s in (-1, 1)]; [nails(m, [(x, s*.1905, .411) for x in lin(-.145, .145, 15)], 0, (0, s, 0)) for s in (-1, 1)]; return m
def chaise(mat='velvet_green', wood='mahogany'):                       # day bed with a rolled head, buttoned
    m = Mesh(); [castor(m, x, y, .20, wood) for x in (-.70, .72) for y in (-.27, .27)]; rb(m, (-.76, -.31, .185), (.79, .31, .225), wood, .008); m.box((-.75, -.30, .22), (.775, .30, .31), mat); squab(m, (-.56, -.315, .31), (.795, .315, .43), mat, .020, .05, sag=.008)
    head = [(-.50, .28), (-.545, .46), (-.60, .62), (-.625, .72), *arc((-.690, .735), .068, .12, PI*1.10, 14), (-.735, .56), (-.76, .24), (-.62, .22)]; sweep(m, head, -.315, .315, lambda p, q, t: (p+0*t, t+0*p, q+0*t), mat, tuft=(.135, .16), span=(.17, .62), depth=.020)
    g = Mesh(); g.lathe([(0, -.24), (.012, -.236), (.050, -.225), (.066, -.205), (.068, 0), (.066, .205), (.050, .225), (.012, .236), (0, .24)], mat, n=24); m.add(g, rotx(PI/2), (-.475, 0, .505)); [m.lathe([(0, 0), (.012, .003), (0, .010)], mat, (-.475, s*.24, .505), 10) for s in (-1, 1)]; return m
S = (.80, .76); LIB = dict(sofa=(sofa, 0, 0, (.85, 1.75), 1), sofa2=(F(sofa, 1.7, 'velvet_green'), 0, 0, (.85, 1.75), 1), sofa3=(F(sofa, 1.7, 'brocade_gold', 'mahogany', None, .80, 'gilt', .09), 0, 0, (.85, 1.75), 1), sofa_leather=(F(sofa, 1.9, 'club_green', 'mahogany', (.15, .17), .80, False, .0), 0, 0, (.85, 1.95), 1),
    armchair=(armchair, 24, .09, S, 1), armchair2=(F(armchair, 'brocade_blue', 'mahogany', 'gilt', None, .07), 24, .09, S, 1), armchair_red=(F(armchair, 'velvet_red'), 24, .09, S, 1), armchair_red2=(F(armchair, 'brocade_gold', 'mahogany', 'gilt', None, .07), 24, .09, S, 1), armchair_leather=(F(armchair, 'club_red', 'mahogany', False, (.14, .16), .0), 30, .09, S, 1),
    chair_leather=(saloon, 14, .02, (.58, .55), 1), chair_oak=(F(saloon, 'oak', 'leather_green', False), 8, .012, (.55, .5), 1), chair_mah=(louis, 11, .016, (.58, .55), 1), chair_mah2=(F(louis, 'mahogany', 'brocade_blue'), 11, .016, (.58, .55), 1), chair_mah3=(F(louis, 'mahogany', 'velvet_green'), 11, .016, (.58, .55), 1), chair_3rd=(steerage, 6, .010, (.55, .5), 1),
    stool=(stool, 5, .02, (.36, .42), 1), stool2=(F(stool, 'brocade_blue'), 5, .02, (.36, .42), 1), chaise=(chaise, 0, 0, (1.68, .7), 1), chaise2=(F(chaise, 'brocade_gold'), 0, 0, (1.68, .7), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    import time
    for k, v in LIB.items(): t = time.time(); T = v[0]().arrays()[0]; assert np.isfinite(T).all(), k; print(f'{k:18s}{len(T):7d} tris lo {T.reshape(-1, 3).min(0).round(2)} hi {T.reshape(-1, 3).max(0).round(2)} foot {v[3]} {time.time()-t:.1f} s')
