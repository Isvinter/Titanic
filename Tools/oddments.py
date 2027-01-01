"""Terrestrial globe, cotton bales, propellers, plates, towel rail. Conventions as in props.py."""
import numpy as np
from meshlib import *
from props import rb
from smalls import sl, UP, M1
from fittings import ringt, screw
from household import xl, yl, rod
import labels as LB
PI = np.pi; lin = np.linspace; r_ = np.random.default_rng; B, N = 'brass', 'nickel'
def globe():                                                            # library globe on a turned tripod: printed gores (gen_globe.py), brass meridian with degree marks, horizon ring, compass below
    m = Mesh(); R = .190; c = A([0, 0, .93]); nl, nb = 96, 48; lo = lin(-PI, PI, nl+1); la = lin(-PI/2, PI/2, nb+1); g = Mesh(); p = lambda a, b: np.stack([np.cos(b)*np.cos(-a), np.cos(b)*np.sin(-a), np.sin(b)], -1)
    a0, b0 = [q.ravel() for q in np.meshgrid(lo[:-1], la[:-1], indexing='ij')]; a1, b1 = a0+2*PI/nl, b0+PI/nb; C = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]; V = np.stack([p(a, b) for a, b in C], 1); U = np.stack([np.stack([(a+PI)/(2*PI), .5-b/PI], -1) for a, b in C], 1); g.quads((V*R)[:, ::-1], 'globe', V[:, ::-1], U[:, ::-1])
    sl(g, [(.016, 0), (.012, .010), (.006, .016), (.005, .030)], B, (0, 0, R), 20, 16); tilt = roty(.41); m.add(g, tilt@rotz(.9), c)
    for r0, r1, w in ((R+.012, R+.030, .004),):                          # meridian ring standing in the plane y = 0
        a = lin(0, 2*PI, 121); [m.grid([[(r*np.cos(t), y, .93+r*np.sin(t)) for t in a] for r, y in Q], B) for Q in (((r0, -w), (r0, w)), ((r1, w), (r1, -w)))]; m.grid([[(r*np.cos(t), w, .93+r*np.sin(t)) for t in a] for r in (r0, r1)], B); m.grid([[(r*np.cos(t), -w, .93+r*np.sin(t)) for t in a] for r in (r1, r0)], B)
        for k in range(72): t = k*PI/36; q = r1-(.010 if k % 2 == 0 else .006); [m.quads([[(r1*np.cos(t-.004), y, .93+r1*np.sin(t-.004)), (r1*np.cos(t+.004), y, .93+r1*np.sin(t+.004)), (q*np.cos(t+.004), y, .93+q*np.sin(t+.004)), (q*np.cos(t-.004), y, .93+q*np.sin(t-.004))][::s]], 'black') for y, s in ((w+.0004, 1), (w+.0004, -1), (-w-.0004, 1), (-w-.0004, -1))]
    sl(m, [(R+.036, -.012), (R+.072, -.012), (R+.080, -.006), (R+.080, .004), (R+.072, .011), (R+.068, .012), (R+.036, .012), (R+.034, 0), (R+.036, -.012)], 'mahogany', (0, 0, .93), 72, 48); ringt(m, (0, 0, .9425), R+.054, .0022, B, 72); [rod(m, ((R+.040)*np.cos(t), (R+.040)*np.sin(t), .9424), ((R+.050)*np.cos(t), (R+.050)*np.sin(t), .9424), .0007, 'black', 4) for t in lin(0, 2*PI, 73)[:-1]]
    for k in range(3):                                                  # turned legs with brass castors, curved braces to the compass
        t = .5+k*2*PI/3; e = A([np.cos(t), np.sin(t), 0]); L = [(.011, 0), (.016, .012), (.012, .024), (.019, .05), (.021, .09), (.014, .16), (.018, .22), (.0125, .23), (.0205, .245), (.0125, .26), (.018, .28), (.022, .40), (.024, .52), (.015, .60), (.022, .615), (.015, .63), (.021, .66), (.023, .73), (.023, .83)]
        q = A([0, 0, .088]); g = M1(lambda h: sl(h, L, 'mahogany', n=28, k=110)); lean = .10; Rl = rotz(t)@roty(-lean); m.add(g, Rl, e*(R+.057+.83*np.sin(lean))+q); f = e*(R+.057+.83*np.sin(lean)); sl(m, [(.0135, 0), (.0135, .030), (.010, .034)], B, f+[0, 0, .058], 20, 12); m.add(M1(lambda h: (yl(h, [(.0, -.009), (.020, -.009), (.023, 0), (.020, .009), (0, .009)], 'bone', (0, 0, .023), 28, 20), [h.tube([(0, s*.012, .023), (0, s*.012, .045), (0, 0, .060)], .0035, B, 8) for s in (-1, 1)])), rotz(t), f)
        a = lin(0, 1, 14); m.tube([e*((R+.085)*(1-u)+.060*u)+[0, 0, .40-.13*np.sin(PI*u/2)+.02*np.sin(PI*u)] for u in a], [.011+.004*np.sin(PI*u) for u in a], 'mahogany', 12)
    sl(m, [(0, .238), (.012, .240), (.020, .252), (.014, .262), (.060, .268), (.082, .274), (.085, .285), (.085, .300), (.080, .304), (.074, .304), (.072, .298), (0, .298)], 'mahogany', (0, 0, 0), 48, 60); ringt(m, (0, 0, .304), .077, .004, B, 48); m.disc((0, 0, .2985), .071, 'paper', 48); [rod(m, (.05*np.cos(t), .05*np.sin(t), .2988), (.068*np.cos(t), .068*np.sin(t), .2988), .0006, 'black', 4) for t in lin(0, 2*PI, 33)[:-1]]
    [m.tris([[(.058*s*np.cos(.4), .058*s*np.sin(.4), .3025), (.006*np.cos(.4+j*PI/2), .006*np.sin(.4+j*PI/2), .3025), (.006*np.cos(.4-j*PI/2), .006*np.sin(.4-j*PI/2), .3025)][::j]], mt) for s, mt in ((1, 'enamel_blue'), (-1, 'steel')) for j in (1, -1)]; sl(m, [(.004, 0), (.003, .005), (0, .007)], B, (0, 0, .2985), 12, 8); return m
def _bale(m, c, l, w, h, r, sd):                                        # pressed bale: jute cloth bulging between six hoops, sewn ends with ears at the corners
    q = r_(sd); nb = 6; nu, nv = 97, 88; U = lin(-1, 1, nu); hoops = lin(-.82, .82, nb); t = lin(0, 2*PI, nv+1); ph = q.uniform(0, 6, 6); se = lambda a, p: np.sign(a)*np.abs(a)**p; Cy, Cz = se(np.cos(t), .30), se(np.sin(t), .30)
    d = np.min(np.abs(U[:, None]-hoops[None]), 1); bulge = .022*(1-np.exp(-(d/.055)**2)); shrink = 1-.10*np.clip((np.abs(U)-.90)/.10, 0, 1)**2.2; G = []
    for i, u in enumerate(U): k = bulge[i]*(.8+.35*np.sin(3*t+ph[0]+4*u)+.2*np.sin(7*t+ph[1]-9*u)); f = 1+.012*np.sin(2*t+ph[2])*np.sin(3*u+ph[3]); G.append(np.stack([np.full(nv+1, u*l/2), (w/2*f*shrink[i]+k)*Cy, (h/2*f*shrink[i]+k)*Cz], 1)+c)
    m.grid(G, 'canvas_jute')
    for s in (-1, 1):                                                   # ends
        E = G[-1] if s > 0 else G[0]; K = [A([c[0]+s*(l/2+.030*(1-k**2.4)), c[1], c[2]])*[1, 0, 0]+[0, c[1], c[2]]+(E-c)*[0, k, k] for k in lin(1, .001, 14)]; m.grid(K, 'canvas_jute', flip=s < 0); y = lin(-w*.44, w*.44, 24); m.tube([(c[0]+s*(l/2+.030*(1-abs(v/(w/2))**2.4)+.002), c[1]+v, c[2]+.16*h+.004*(-1)**j) for j, v in enumerate(y)], .003, 'rope', 5)
        for sy in (-1, 1): m.tube([c+[s*(l/2-.03), sy*w*.40, h*.40], c+[s*(l/2+.004), sy*w*.43, h*.44], c+[s*(l/2+.020), sy*w*.445, h*.465]], [.034, .022, .010], 'canvas_jute', 12)
    for u in hoops: j = int(np.argmin(abs(U-u))); P = (G[j]-c)*[0, 1, 1]; P = P*(1+.006/np.linalg.norm(P, axis=1))[:, None]; m.grid([P+c+[u*l/2+e, 0, 0] for e in (-.014, .014)], 'steel_dark'); k = int(nv*.25); rb(m, tuple(P[k]+c+[u*l/2-.020, -.030, -.002]), tuple(P[k]+c+[u*l/2+.020, .030, .007]), 'steel_dark', .002)
def bales(sd=2):
    m = Mesh(); q = r_(sd)
    for k, z in enumerate((0, .575, 1.15)):
        for i, x in enumerate((-.55, .55)):
            for y in ((-.80, 0, .80) if k < 2 else (-.4, .4)):
                c = A([x+q.uniform(-.015, .015), y+q.uniform(-.015, .015), z+.285]); _bale(m, c, 1.00, .72, .53, q, int(q.integers(1e6))); s = np.sign(x); LB.stick(m, (c[0]+s*(.5+.0335), c[1], c[2]-.035), (s, 0, 0), .46, ('cotton', 'number', 'southampton', 'cotton')[int(i*3+k+y*2.6) % 4])
    m.col = [(-1.07, -1.2, 0, 1.07, 1.2, 1.14), (-1.07, -.8, 1.14, 1.07, .8, 1.71)]; return m
def propeller(R=3.58, n=3, sgn=1, built=True):                          # manganese bronze screw of true pitch: blades with aerofoil sections, slight skew and rake; built: palms bolted to a steel boss
    m = Mesh(); hb = .175*R; X = 'bronze'; g = Mesh(); H = 'steel_dark' if built else X; sl(g, [(hb*.80, -hb*1.15), (hb*.96, -hb*1.05), (hb*1.06, -hb*.45), (hb*1.08, 0), (hb*1.03, hb*.55), (hb*.90, hb*1.05), (hb*.84, hb*1.15)], H, n=72, k=40); sl(g, [(0, -hb*2.75), (hb*.16, -hb*2.72), (hb*.42, -hb*2.35), (hb*.66, -hb*1.75), (hb*.78, -hb*1.15), (hb*.80, -hb*1.10)], X, n=72, k=40); m.add(g, roty(PI/2))
    for t in lin(0, 2*PI, 13)[:-1]: m.cyl((-hb*1.30, hb*.69*np.cos(t), hb*.69*np.sin(t)), (-hb*1.18, hb*.72*np.cos(t), hb*.72*np.sin(t)), hb*.055, 'steel', 6)
    r = np.concatenate([lin(.155, .30, 12), lin(.33, .97, 34), [.985, .995, 1.0]]); pitch = 1.42*R*2; ae = (.62 if n == 3 else .50)*R; w = ae*np.interp(r, [.155, .20, .30, .45, .60, .72, .82, .90, .95, .985, 1.0], [.40, .46, .66, .88, .99, 1.0, .93, .76, .57, .30, .015])/2; th = R*np.interp(r, [.155, .2, .3, .5, .7, .9, 1], [.052, .046, .037, .025, .0145, .006, .0025]); skew = .11*R*np.clip((r-.3)/.7, 0, 1)**2; rake = -.06*R*r
    q = np.concatenate([-np.cos(lin(0, PI, 31))]); sec = np.sqrt(np.clip(1-q**2, 0, 1))*(1-.18*q)
    for i in range(n):
        ph = 2*PI*i/n; side = []
        for f in (1, -1):
            G = []
            for c_, s_ in zip(q, sec):
                c = c_*w+skew; t = th*s_*(1.0 if f < 0 else .12); pit = np.arctan2(pitch, 2*PI*r*R); a = ph+sgn*(c*np.cos(pit)+f*-t*np.sin(pit))/(r*R); G.append(np.stack([rake+c*np.sin(pit)*-1+f*-t*np.cos(pit), r*R*np.cos(a), r*R*np.sin(a)], 1))
            side.append(G)
        for G, fl in ((side[0], sgn < 0), (side[1], sgn > 0)): m.grid(G, X, flip=fl)
        if built:                                                       # circular palm let into the boss, ring of nuts
            e = A([0, np.cos(ph), np.sin(ph)]); M = rotx(ph-PI/2); g = Mesh(); sl(g, [(hb*.84, hb*.70), (hb*.84, hb*1.00), (hb*.80, hb*1.06), (hb*.55, hb*1.13), (0, hb*1.15)], X, n=56, k=30); [g.cyl((hb*.68*np.cos(t), hb*.68*np.sin(t), hb*1.05), (hb*.68*np.cos(t), hb*.68*np.sin(t), hb*1.17), hb*.075, X, 6) for t in lin(.2, 2*PI+.2, 10)[:-1]]; m.add(g, M)
    return m
def plates(k=12):                                                       # pile of dinner plates, a gilt line and the blue band on the rim
    m = Mesh(); q = r_(3); P = [(0, .006), (.060, .006), (.066, 0), (.070, 0), (.074, .0045), (.090, .0085), (.124, .0165), (.1265, .0182), (.1260, .0196), (.118, .0180), (.090, .0118), (.076, .0084), (0, .0082)]
    for i in range(k): c = (q.normal(0, .0012), q.normal(0, .0012), .0078*i); sl(m, P, 'china', c, 56, 44); ringt(m, (c[0], c[1], c[2]+.0192), .1245, .0007, 'gold', 64)
    ringt(m, (c[0], c[1], c[2]+.0163), .110, .0009, 'enamel_blue', 64); return m
F = lambda f, *a, **k: (lambda: f(*a, **k))
LIB = dict(globe=(globe, 11, .024, (.62, .62), 1), bales=(bales, 0, 0, (2.2, 2.4), 1), prop_wing_p=(F(propeller, 3.58, 3, 1), 0, 0, (0, 0), 1), prop_wing_s=(F(propeller, 3.58, 3, -1), 0, 0, (0, 0), 1), prop_center=(F(propeller, 2.515, 4, 1, False), 0, 0, (0, 0), 1), plates=(plates, 3.2, .0016, (.25, .25), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    import time
    for k, v in LIB.items(): t = time.time(); m = v[0](); T = m.arrays()[0]; assert np.isfinite(T).all(), k; print(f'{k:15s}{len(T):7d} tris lo {T.reshape(-1, 3).min(0).round(3)} hi {T.reshape(-1, 3).max(0).round(3)} foot {v[3]} {time.time()-t:.1f} s')
