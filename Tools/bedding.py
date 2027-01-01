"""Beds as people leave them: mattress, pillow, turned-down sheet, blanket and eiderdown as cloth lying over what is below. Head of the bed at -x."""
import numpy as np
from meshlib import *
PI = np.pi; A = np.asarray; sm = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1))
def field(q, n=5, f=(3, 9)):                                           # smooth random folds: ridges running in various directions
    K = [(q.uniform(*f), q.uniform(0, 2*PI), q.uniform(0, 2*PI), q.uniform(.5, 1)) for _ in range(n)]; T = sum(k[3] for k in K)
    return lambda x, y: sum(a*(1-abs(np.sin(w*(x*np.cos(t)+y*np.sin(t))*.5+p+.9*np.sin(2.1*x+1.7*y+p))))**2.2 for w, t, p, a in K)/T
def sheet(m, G, mat, up=True):
    G = A(G, float); i, j = G.shape[0]//2, G.shape[1]//2; v = np.cross(G[i, j+1]-G[i, j], G[i+1, j]-G[i, j]); m.grid(G, mat, flip=bool((v[2] < 0) == up)); return m
def pillow(m, c, l, w, h, q, mat='linen', dent=.0, yaw=0.):             # l along y, w along x
    f = field(q, 4, (12, 26)); u, v = np.linspace(-1, 1, 23), np.linspace(-1, 1, 31); g = Mesh(); ph = q.uniform(0, 6)
    for s in (1, -1):
        G = []
        for a in u:
            R = []
            for b in v:
                e = max(0, 1-abs(a)**2.6)**.55*max(0, 1-abs(b)**2.8)**.55; pull = 1-.07*(1-abs(a*b))*max(abs(a), abs(b))**4; x, y = a*w/2*pull, b*l/2*pull; z = e*h/2*(1-(.55*dent*np.exp(-(a**2/.25+(b-.1)**2/.12)) if s > 0 else 0))+.010*f(x, y)*e*(s > 0); R.append((x, y, s*z*(1 if s > 0 else .75)+.004*np.sin(5*b+ph)*(1-e)))
            G.append(R)
        sheet(g, G, mat, s > 0)
    m.add(g, rotz(yaw), c); return m
def bedding(m, x0, x1, y0, y1, z, th, blanket='blanket', made=True, drop=(.0, .0), foot=.0, quilt=None, sd=1, under='linen', clear=.0):      # clear: how far the hanging sides keep off, for a side rail
    q = np.random.default_rng(sd); L, W = x1-x0, y1-y0; zt = z+th; cy = (y0+y1)/2; B = field(q, 5, (5, 13)); C = field(q, 4, (14, 30)); r = .03
    side = q.integers(2)*2-1 if min(drop) == max(drop) else (1 if drop[1] > drop[0] else -1)
    xb = lambda k: x0+.52+(0 if made else (.16+(.62*L-.52)*sm((side*k+.55)/1.35)+.05*np.sin(4*k+sd)))                                 # upper hem of the blanket across the bed
    low = lambda x, k: .035*sm((x-xb(k)-.10)/.08)*(1-sm((x-x1+.12)/.08))*min(1, (1-min(abs(k), 1))/.12)                         # the mattress gives way where the blanket hides it, so coarse reflections do not mix the two
    X, Y = np.linspace(x0, x1, 60), np.linspace(-1, 1, 30); edge = lambda k: 1-max(0, abs(k)-.86)/.14                                    # mattress in its sheet
    sheet(m, [[(x, cy+W/2*np.sign(k)*min(abs(k), 1), zt-.030*(1-min(edge(k), 1))**2-.030*(1-min(1, min(x-x0, x1-x)/.05))**2+(.010 if made else .020)*C(x, k*W/2)*min(edge(k), 1)-low(x, k)) for k in Y] for x in X], 'linen')
    for a, b, n in (((x0, y0), (x1, y0), -1), ((x1, y0), (x1, y1), 0), ((x1, y1), (x0, y1), 1), ((x0, y1), (x0, y0), 0)): P = [(*a, z), (*b, z), (*b, zt-.03), (*a, zt-.03)]; m.quads([P], under)
    pw = min(W*.86, .70); xp = x0+.235; made and (pillow(m, (xp, cy, zt+.075), pw, .42, .17, q, dent=.12), 0) or (not made) and pillow(m, (xp+q.uniform(-.01, .03), cy+q.uniform(-.03, .03), zt+.066), pw, .43, .15, q, dent=.75, yaw=q.uniform(-.16, .16))
    p1, p2 = q.uniform(0, 6, 2); amp = .010 if made else .036; T = np.linspace(0, 1, 56)
    def lie(x, y, lift=0., am=1.): return zt+(.016 if made else .028)+lift+am*amp*B(x, y)*(1+(0 if made else .8*np.exp(-((x-xb(np.clip((y-cy)/(W/2), -1, 1)))/.22)**2)))+.006*C(x, y)
    def across(lift, dr, ks=27):                                        # stations across the bed: (k inside, side, how far down)
        S = []; [S.append((-1, -1, d)) for d in (np.linspace(dr[0], .02, 7) if dr[0] > .02 else [.05])]; [S.append((k, 0, 0)) for k in np.linspace(-1, 1, ks)]; [S.append((1, 1, d)) for d in (np.linspace(.02, dr[1], 7) if dr[1] > .02 else [.05])]; return S
    def cloth(mat, hem, end, lift, dr, off, am=1., puff=None):
        G = []; S = across(lift, dr)
        for t in T:
            R = []
            for k, s, d in S:
                h = hem(k); x = h+(end-h)*t; y = cy+k*W/2; e = max(0, abs(k)-.90)/.10; zz = lie(x, np.clip(y, y0, y1), lift, am)-.020*e**2+(puff(x, y) if puff and not s else 0)
                f = x-max(0, x-(x1-.02)); over = max(0, x-(x1-.02))                                                                    # the foot end falls over the mattress
                if s: w = d/max(dr[0 if s < 0 else 1], .05); w = min(1, d/.24) if dr[0 if s < 0 else 1] > .02 else 0; y += s*(off+.012+clear*min(1, d/.05)+w*(.014+.022*np.sin(7.5*x+p1)+.012*np.sin(17*x+p2)) if dr[0 if s < 0 else 1] > .02 else .008); zz = zt+.01+lift*.5-d-.02*np.sin(3.1*x+p2)*w
                if over: x = x1+.012+lift*.5; zz = min(zz, zt+lift)-over*(1 if not s else .9)
                R.append((x, y, zz))
            G.append(R)
        G = A(G); sheet(m, G, mat); m.grid(G[:, :], mat, flip=not _up(G)) if max(dr) > .02 or foot > .02 else None; m.tube(G[0], .0065, mat, 6); max(dr) > .02 and [m.tube(G[:, j], .005, mat, 5) for j in (0, -1) if dr[0 if j == 0 else 1] > .02]; return G
    end = x1+foot if foot > .02 else x1-.015; G = cloth(blanket, xb, end, 0., drop, .004)
    if made:                                                            # sheet turned down over the blanket
        hem = lambda k: xb(k)-.015; e2 = x0+.52+.24; cloth('linen', hem, e2, .009, tuple(max(0, d-.03) for d in drop), .016)
    else:                                                               # thrown back: a thick fold with the sheet showing
        P = G[0]; w = np.linspace(0, 1, len(P)); ed = np.minimum(1, np.minimum(w, 1-w)/.16); F = field(q, 3, (3, 7)); wob = A([F(3.1*a, .4) for a in w])
        r_ = (.013+.016*wob)*(.35+.65*ed); fl = (.10+.20*wob+.07*np.sin(5*w+sd))*(.45+.55*ed)
        def flap(mat, ext, lift, sink):                                 # round the fold, then lying back over the blanket to its free edge
            H = []
            for a in np.linspace(-PI/2, PI/2, 9): H.append(np.stack([P[:, 0]-(r_-sink)*np.cos(a), P[:, 1], P[:, 2]+.002+r_+(r_-sink)*np.sin(a)], 1))
            for t in np.linspace(.06, 1, 15):
                x = P[:, 0]+(fl+ext)*t; yy = np.clip(P[:, 1], y0, y1); base = A([max(lie(x_+a, y_+b) for a in (-.025, 0, .025) for b in (-.03, 0, .03)) for x_, y_ in zip(x, yy)])-A([lie(x_, y_) for x_, y_ in zip(P[:, 0], yy)])*1.+P[:, 2]
                H.append(np.stack([x, P[:, 1], base+lift+(2*r_-sink)*(1-sm(t*1.05))+.010*sm(t*4)*(1-t)*np.sin(23*w+4*t+sd)*ed+.004], 1))
            H = A(H); m.grid(H, mat); m.grid(H, mat, flip=True); m.tube(H[-1], .0045, mat, 6)
        flap(blanket, .028, .008, .006); flap('linen', 0, .018, 0)
    if quilt:                                                           # eiderdown across the foot, stitched in squares
        qx = x1-.66; pf = lambda x, y: .050*(abs(np.sin((x-qx)*PI/.165))*abs(np.sin((y-y0)*PI/(W/5))))**.55+.006; cloth(quilt, lambda k: qx+.01*np.sin(3*k), x1-.03, .012, tuple(min(d, .16) for d in drop), .024, .5, pf)
    return m
def _up(G): i, j = G.shape[0]//2, G.shape[1]//2; return bool(np.cross(G[i, j+1]-G[i, j], G[i+1, j]-G[i, j])[2] < 0)
