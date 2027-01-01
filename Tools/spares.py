"""Spare gear of the engine department and its stores: bolts, brasses, piston rings, valves, pipes, drums. Conventions as in props.py: origin on floor or wall, back towards -x."""
import numpy as np
from meshlib import *
from props import rb
from smalls import sl, M1
from fittings import ringt
PI = np.pi; lin = np.linspace; r_ = np.random.default_rng; S, I, G, B = 'steel', 'iron', 'steel_grey', 'brass'
def hexa(m, c, r, h, mat=S, ax=2, a0=0.):                                # hexagon nut or bolt head with a turned chamfer, standing on c
    g = Mesh(); g.lathe([(0, 0), (r*.97, 0), (r, h*.06), (r, h*.86), (r*.86, h), (0, h)], mat, n=6); m.add(g, {2: rotz(a0), 0: roty(PI/2), 1: rotx(-PI/2)}[ax], c)
def bolt(l, r, mat=S):                                                  # finished bolt along z: head below, plain shank, thread, nut and a split pin
    g = Mesh(); hexa(g, (0, 0, 0), r*1.75, r*1.25, mat); t = l*.30; g.lathe([(r, r*1.2), (r, l-t), (r*.95, l-t+.004)], mat, n=18); n = max(6, int(t/(r*.28))); z = l-t+.004+np.arange(2*n+1)*(t-.008)/(2*n); g.lathe([(r*(.99 if i % 2 else .88), v) for i, v in enumerate(z)]+[(r*.7, l), (0, l)], mat, n=18)
    hexa(g, (0, 0, l-t*.62), r*1.75, r*1.5, mat, a0=.3); return g
def bolt_rack():                                                       # spare connecting rod and coupling bolts standing in a pine rack on the bulkhead, painted numbers of their bearings
    m = Mesh(); W = 1.5; [rb(m, (.0, -W/2, z), (.26, W/2, z+.045), 'pine', .006) for z in (0, .44)]; [rb(m, (0, s*W/2-.03, -.10), (.28, s*W/2+.03, .72), 'pine', .006) for s in (-1, 1)]; rb(m, (0, -W/2, .60), (.022, W/2, .72), 'pine', .004); q = r_(2)
    for k, y in enumerate(lin(-W/2+.13, W/2-.13, 8)):
        if k == 5: m.cyl((.14, y, .0455), (.14, y, .047), .045, 'black', 20); continue      # one is in use
        L, r = ((.92, .040), (.80, .034), (.66, .030))[k % 3]; m.add(bolt(L, r, S if k % 4 else I), rotz(q.uniform(0, 1)), (.14, y, .046)); m.lathe([(r+.020, .486), (r+.020, .490), (r+.002, .490)], I, (.14, y, 0), 20)
    [m.box((.0222, y-.035, .635), (.0235, y+.035, .685), 'paper') for y in lin(-W/2+.13, W/2-.13, 8)]; return m
def brasses():                                                         # halves of a crank-pin bearing lined with white metal, on timber dunnage, eye bolts for the tackle
    m = Mesh(); [rb(m, (x-.05, -.72, 0), (x+.05, .72, .08), 'pine', .006) for x in (-.26, .26)]; R0, R1, L = .215, .345, .46
    def half(up):
        g = Mesh(); t = lin(0, PI, 29); c, s = np.cos(t), np.sin(t); x = lambda v: 0*t+v
        g.grid([np.column_stack([x(v), R1*c, R1*s]) for v in (-L/2, L/2)], B); g.grid([np.column_stack([x(v), R0*c, R0*s]) for v in (L/2, -L/2)], S)
        for e in (-1, 1): g.grid([np.column_stack([x(e*L/2), r*c, r*s]) for r in ((R1, R0+.022) if e > 0 else (R0+.022, R1))], B); g.grid([np.column_stack([x(e*L/2), r*c, r*s]) for r in ((R0+.022, R0) if e > 0 else (R0, R0+.022))], S); g.grid([np.column_stack([x(e*(L/2-v)), (R1+w)*c, (R1+w)*s]) for v, w in (((.0, 0), (.0, .030), (.045, .030), (.045, 0)) if e > 0 else ((.045, 0), (.045, .030), (0, .030), (0, 0)))], B)
        for e in (-1, 1): y0, y1 = sorted((e*R0, e*(R1+.05))); rb(g, (-L/2, y0, -.028), (L/2, y1, .0), B, .004); [g.cyl((v, e*(R1+.012), -.0005), (v, e*(R1+.012), .0008), .026, 'black', 18) for v in (-L*.30, L*.30)]
        for v in lin(-L*.32, L*.32, 3): g.tube([(v, (R0-.0015)*np.cos(a), (R0-.0015)*np.sin(a)) for a in lin(.35, PI-.35, 17)], .006, I, 6)      # oil ways
        return g
    m.add(half(1), None, (0, -.36, .109)); m.add(half(1), rotx(PI), (0, .36, .08+R1+.032)); [rb(m, (-.20, .36+s*.26-.035, .08), (.20, .36+s*.26+.035, .24), 'pine', .006) for s in (-1, 1)]
    g = Mesh(); g.cyl((0, 0, 0), (0, 0, .05), .018, I, 10); g.tube([(.040*np.cos(a), 0, .085+.040*np.sin(a)) for a in lin(0, 2*PI, 17)[:-1]], .012, I, 8, closed=True); m.add(g, None, (0, -.36, .109+R1)); return m
def rings():                                                           # spare piston rings hung on three long pins, cut once and tied with wire
    m = Mesh(); rb(m, (0, -.95, 1.52), (.05, .95, 1.66), 'pine', .006); q = r_(6)
    for y, R, n in ((-.52, .42, 3), (.10, .30, 4), (.62, .215, 5)):
        m.cyl((.05, y, 1.57), (.36, y, 1.60), .017, I, 12); m.cyl((.05, y, 1.57), (.058, y, 1.57), .045, I, 16)
        for k in range(n):
            x = .10+.065*k; gap = .05; a = lin(PI/2+gap, 2.5*PI-gap, 49)+q.uniform(-.5, .5); c = (y, 1.59-R); w, h = .016, .020; M = (S, G, S, I)[k % 4]
            g = [[(x+u, c[0]+(R+.017+v)*np.cos(t), c[1]+(R+.0+v)*np.sin(t)) for t in a] for u, v in ((-w, -h), (w, -h), (w, h), (-w, h), (-w, -h))]; [m.grid(g[j:j+2], M, flip=True) for j in range(4)]
            for i in (0, -1): p = [A(r_0[i]) for r_0 in g[:4]]; m.quads([p if i else p[::-1]], M); m.quads([p[::-1] if i else p], M)
    return m
def spindles():                                                        # valve spindles, eccentric rods and tubes in two forged brackets
    m = Mesh(); q = r_(9)
    for y in (-1.15, 1.15): rb(m, (0, y-.04, .0), (.014, y+.04, 1.05), I, .003); [(m.tube([(.01, y, z), (.34, y, z+.02), (.37, y, z+.05), (.375, y, z+.10)], [.020, .018, .016, .012], I, 8), m.tube([(.012, y, z-.16), (.22, y, z-.005)], .012, I, 8)) for z in (.20, .55, .90)]; [m.cyl((.014, y, z), (.022, y, z), .014, I, 6) for z in (.07, .40, .75, 1.0)]
    for z, L in ((.215, ((.055, .040, 1.75, S), (.15, .034, 1.95, S), (.235, .030, 1.60, I), (.305, .027, 1.85, G))), (.565, ((.06, .042, 1.5, I), (.16, .028, 2.0, 'copper'), (.23, .028, 1.9, 'copper'), (.30, .028, 1.95, 'copper'))), (.915, ((.05, .022, 1.7, S), (.11, .022, 1.65, S), (.17, .022, 1.75, B), (.26, .050, 1.35, I)))):
        for x, r, l, M in L: l2 = l*.78; o = q.uniform(-.08, .08); zz = z+.022+r+x*.06; m.tube([(x, o-l2, zz), (x, o-l2+.012, zz), (x, o-l2*.72, zz), (x, o-l2*.70, zz), (x, o+l2*.66, zz), (x, o+l2*.68, zz), (x, o+l2-.01, zz), (x, o+l2, zz)], [r*.70, r*.80, r*.80, r, r, r*.72, r*.72, r*.6], M, 14)
    return m
def valves():                                                          # shut-off valves, flanges and a bend waiting for use on a low pine bench
    m = Mesh(); rb(m, (-.28, -.80, .38), (.28, .80, .43), 'pine', .008); [rb(m, (x-.035, y-.035, 0), (x+.035, y+.035, .38), 'pine', .006) for x in (-.21, .21) for y in (-.70, .70)]; rb(m, (-.20, -.68, .12), (.20, .68, .15), 'pine', .006)
    def flange(g, c, ax, r, n=8, M=G): d = {0: roty(PI/2), 1: rotx(-PI/2), 2: np.eye(3)}[ax]; f = Mesh(); f.lathe([(r*.5, -.014), (r, -.014), (r, .014), (r*.5, .014)], M, n=28); f.grid([[(r*.5*np.cos(t), r*.5*np.sin(t), z) for t in lin(0, 2*PI, 25)] for z in (.014, -.014)], M); [f.lathe([(.011, .0135), (.011, .0150), (0, .0152)], 'black', (r*.77*np.cos(t), r*.77*np.sin(t), 0), 8) for t in np.arange(n)*2*PI/n]; g.add(f, d, c)
    for y, k, M in ((-.52, 1.0, G), (-.10, .72, B), (.20, .55, B)):
        g = Mesh(); R = .105; g.lathe([(0, -.085), (.06, -.080), (.088, -.03), (.088, .03), (.064, .075), (.064, .105), (.085, .108), (.085, .125), (.030, .130), (.026, .20), (.018, .205), (0, .205)], M, n=24); g.cyl((-.15, 0, 0), (.15, 0, 0), .060, M, 20); [flange(g, (s*.15, 0, 0), 0, R, M=M) for s in (-1, 1)]; g.cyl((0, 0, .19), (0, 0, .30), .011, S, 10)
        ringt(g, (0, 0, .29), .105, .012, 'enamel_red' if k > .6 else I); [g.tube([(0, 0, .295), (.055*np.cos(a), .055*np.sin(a), .285), (.10*np.cos(a), .10*np.sin(a), .29)], .008, 'enamel_red' if k > .6 else I, 7) for a in np.arange(4)*PI/2]; h = Mesh(); h.add(g, rotz(.3+y)*k, (0, 0, 0)); m.add(h, None, (0, y, .43+R*k))
    for k, (x, y) in enumerate(((.06, .50), (.06, .50), (.05, .51), (-.13, .67))): flange(m, (x, y, .444+.0285*(k if k < 3 else 0)), 2, (.13, .115, .10, .085)[k], M=(G, I, S, B)[k])
    a = lin(0, PI/2, 11); m.tube([(-.02+.20*np.sin(t)-.1, -.40+.20*(1-np.cos(t))+.2, .205) for t in a], .052, 'copper', 16, caps=False); [hexa(m, (x, y, .15), r, r*.8, S if (x+y) % .2 > .1 else I, a0=y*9) for x, y, r in ((.02, .20, .045), (.10, .31, .045), (-.08, .30, .038), (.07, .46, .05), (-.05, .48, .032), (-.12, .42, .032))]; return m
def drums():                                                           # oil drums on their sides in a cradle with taps, drip tray, funnel and measures
    m = Mesh(); [rb(m, (x-.05, -1.02, 0), (x+.05, 1.02, .30), 'pine', .008) for x in (-.30, .28)]; [rb(m, (-.40, y-.045, .22), (.38, y+.045, .30), 'pine', .006) for y in (-1.0, 0., 1.0)]
    for y, M in ((-.66, 'enamel_green'), (0., 'black'), (.66, 'galvan')):
        g = Mesh(); r = .285; P = [(0, .012), (r-.02, .012), (r-.012, 0), (r, .004), (r, .28), (r+.012, .292), (r, .304), (r, .55), (r+.012, .562), (r, .574), (r, .846), (r-.012, .85), (r-.02, .838), (0, .838)]; g.lathe(P, M, n=36); h = Mesh(); h.add(g, roty(PI/2), (-.42, 0, 0)); h.cyl((.415, 0, -.20), (.46, 0, -.20), .022, B, 12); h.tube([(.455, 0, -.20), (.50, 0, -.20), (.515, 0, -.215), (.515, 0, -.25)], .013, B, 9); h.cyl((.485, 0, -.20), (.485, 0, -.155), .010, B, 9); h.cyl((.485, -.032, -.152), (.485, .032, -.152), .007, B, 8); h.cyl((.415, .10, .17), (.428, .10, .17), .026, B, 14); m.add(h, None, (0, y, .30+r+.004))
    t = (.40, -.98, .0, .68, .98, .05); m.box((t[0], t[1], .0), (t[3], t[4], .006), 'galvan'); [rb(m, a, b, 'galvan', .002) for a, b in (((.40, -.98, 0), (.406, .98, .05)), ((.674, -.98, 0), (.68, .98, .05)), ((.40, -.98, 0), (.68, -.974, .05)), ((.40, .974, 0), (.68, .98, .05)))]; m.disc((.53, .05, .0068), .09, 'black', 20)
    sl(m, [(0, .003), (.06, .003), (.065, 0), (.065, .15), (.067, .152), (.063, .152), (.062, .01), (0, .01)], 'galvan', (.52, .66, .006), 24, 20); m.tube([(.585, .66, .13), (.62, .66, .12), (.62, .66, .05), (.585, .66, .04)], .005, 'galvan', 7)
    sl(m, [(.011, 0), (.013, .07), (.075, .15), (.077, .165), (.073, .165), (.011, .075)], 'copper', (.53, -.62, .008), 24, 20); return m
def tackle():                                                          # differential chain blocks, shackles and wire strops on a wall board
    m = Mesh(); rb(m, (0, -.75, 1.45), (.045, .75, 1.60), 'pine', .006); q = r_(4)
    def links(P, r=.006):
        P = A(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = int(d[-1]/(r*5.0)); T = lin(0, d[-1], n); C = np.column_stack([np.interp(T, d, P[:, k]) for k in range(3)]); D = norm(np.gradient(C, axis=0)); t = lin(0, 2*PI, 13)[:-1]
        for i, (c, u) in enumerate(zip(C, D)): v = norm(np.cross(u, [1., .0, .1])); w = np.cross(u, v); e = v if i % 2 else w; m.tube([c+u*r*3.3*np.cos(a)+e*r*1.9*np.sin(a) for a in t], r, I, 6, closed=True)
    for y in (-.55, -.18, .18, .55): m.tube([(.045, y, 1.53), (.15, y, 1.525), (.165, y, 1.55)], [.012, .011, .008], I, 8)
    for y, k in ((-.55, 1.), (.55, .8)):                               # chain block: hook, sheave in its shell, hauling loop and load hook
        c = A([.12, y, 1.30]); m.tube([c+[0, 0, .20], c+[0, .03, .235], c+[0, 0, .262], c+[0, -.025, .24]], .011, I, 8); [m.cyl(c+[s*.045-.006, 0, .03], c+[s*.045+.006, 0, .03], .105*k, 'enamel_red' if y < 0 else G, 24) for s in (-1, 1)]; m.cyl(c+[-.038, 0, .03], c+[.038, 0, .03], .085*k, I, 24); m.cyl(c+[-.06, 0, .03], c+[.06, 0, .03], .018, S, 12); m.tube([c+[0, 0, .10], c+[0, 0, .21]], .014, I, 8)
        a = lin(PI, 2*PI, 9); b = [(c[0]+.02, y+.085*k, c[2]+.02)]+[(c[0]+.02, y-.10*np.cos(t)*-1*k*.9, c[2]-.62-.10*abs(np.sin(t))) for t in a[::-1]]+[(c[0]+.02, y-.085*k, c[2]+.02)]; links(b, .0055); links([(c[0]-.02, y+.01, c[2]-.05), (c[0]-.02, y+.01, c[2]-.45)], .0065); m.tube([(c[0]-.02, y+.01, c[2]-.45), (c[0]-.02, y+.01, c[2]-.50), (c[0]-.02, y+.045, c[2]-.545), (c[0]-.02, y+.01, c[2]-.585), (c[0]-.02, y-.03, c[2]-.56)], [.012, .014, .017, .013, .006], I, 8)
    from deckgear import rope
    for y, R in ((-.18, .17), (.18, .20)):
        for j in range(3): t = lin(0, 2*PI, 41)[:-1]; z = 1.535-R; rope(m, np.column_stack([.085+.024*j+.004*np.sin(3*t+j), y+(R*.62+.008*j)*np.cos(t)*(1+.05*np.sin(2*t+j)), z+(R+.004*j)*np.sin(t)]), .0095, closed=True, mat='steel_dark' if y < 0 else 'rope')
    for y in (-.02, .36): m.tube([(.06+.0, y-.03, 1.36), (.06, y-.034, 1.42), (.06, y, 1.465), (.06, y+.034, 1.42), (.06, y+.03, 1.36)], .010, I, 8); m.cyl((.06, y-.055, 1.355), (.06, y+.055, 1.355), .010, S, 10); m.tube([(.045, y, 1.475), (.065, y, 1.473), (.07, y, 1.49)], .006, I, 7)
    return m
def waste():                                                           # bale of cotton waste in sacking, cut open, with a handful pulled out
    m = Mesh(); q = r_(3); a = lin(0, 2*PI, 61); sg = lambda v, p: np.sign(v)*abs(v)**p; G = []
    for k, (z, o) in enumerate(((0, -.03), (.02, -.006), (.06, .006), (.13, .016), (.20, .014), (.27, .004), (.315, -.016), (.338, -.05), (.35, -.10), (.352, -.17))):
        w = .004*np.sin(7*a+k)+.003*np.sin(13*a+2.3*k)-.010*np.exp(-((np.cos(a)*.26-.0)**2)/.0004); G.append(np.column_stack([(.235+o)*sg(np.cos(a), .42), (.325+o)*sg(np.sin(a), .36)*(1+w), z+.004*np.sin(5*a+k)*(z > .1)]))
    m.grid(G, 'sackcloth', closed=True); m.grid([np.column_stack([v*G[-1][:, 0], v*G[-1][:, 1], 0*a+.352-.02*(1-v)]) for v in (1, .6, .05)], 'linen', closed=True)
    from deckgear import rope
    for x in (-.15, .15): rope(m, np.column_stack([0*a[:-1]+x, .337*sg(np.cos(a[:-1]), .30), .178+.178*sg(np.sin(a[:-1]), .30)]), .0055, closed=True)
    def wad(c, R, k):                                                  # tangle of soft thread ends: every thread wanders with a slowly turning direction
        for i in range(k):
            n = 20; b = q.uniform(0, 2*PI)+np.cumsum(q.normal(0, .55, n)); e = np.cumsum(q.normal(0, .35, n)); P = np.cumsum(np.column_stack([np.cos(b)*np.cos(e), np.sin(b)*np.cos(e), np.sin(e)]), 0)*.020; P += norm(q.normal(size=3))*R*q.uniform(.1, .75)-P.mean(0)
            r = np.linalg.norm(P, axis=1); P *= np.minimum(1, R/np.maximum(r, 1e-6))[:, None]; P = A(c)+P*[1, 1.15, .55]; P[:, 2] = np.maximum(P[:, 2], .003); m.tube(P, q.uniform(.0013, .0024), 'wool_navy' if i % 11 == 0 else 'wool_grey' if i % 7 == 0 else 'linen', 4, caps=False)
    wad((.0, .03, .365), .15, 230); wad((.37, -.12, .035), .11, 120); return m
def gangway(L=4.0, W=.62, h=.34):                                      # raised walk beside the shafts: grating on angle bars, pipe rail on the side away from the shaft
    m = Mesh(); M = 'steel_dark'; m.boxes([(-L/2, y-.003, h-.028, L/2, y+.003, h) for y in lin(-W/2+.04, W/2-.04, 15)], M); m.boxes([(x-.004, -W/2+.03, h-.020, x+.004, W/2-.03, h-.004) for x in np.arange(-L/2+.05, L/2, .10)], M)
    for y in (-W/2, W/2): s = -np.sign(y); m.box((-L/2, min(y, y+s*.008), h-.075), (L/2, max(y, y+s*.008), h+.012), G); m.box((-L/2, min(y, y+s*.045), h-.036), (L/2, max(y, y+s*.045), h-.029), G)
    for x in (-L/2+.03, 0, L/2-.03):
        m.box((x-.025, -W/2+.008, h-.083), (x+.025, W/2-.008, h-.036), G)
        for y in (-W/2+.035, W/2-.035): m.cyl((x, y, .012), (x, y, h-.08), .021, G, 12); m.box((x-.06, y-.06, 0), (x+.06, y+.06, .012), G); [hexa(m, (x+a*.042, y+b*.042, .012), .011, .010, I) for a in (-1, 1) for b in (-1, 1)]
    for x in (-L/2+.03, 0, L/2-.03): y = W/2+.006; m.cyl((x, y, h-.06), (x, y, h+.96), .017, S, 12); [m.lathe([(.017, -.028), (.029, -.020), (.032, 0), (.029, .020), (.017, .028)], S, (x, y, h+z), 14) for z in (.50, .95)]
    [m.cyl((-L/2, W/2+.006, h+z), (L/2, W/2+.006, h+z), .0155, S, 12) for z in (.50, .95)]; m.col = [(-L/2, -W/2, 0, L/2, W/2, h), (-L/2, W/2-.02, h, L/2, W/2+.03, h+1.0)]; return m
LIB = dict(gangway=(gangway, 0, 0, (4.0, .66), 1), bolt_rack=(bolt_rack, 0, 0, (.28, 1.56), 0), brasses=(brasses, 0, 0, (.64, 1.5), 1), rings=(rings, 0, 0, (.40, 1.9), 0), spindles=(spindles, 0, 0, (.40, 3.2), 0), valves=(valves, 0, 0, (.56, 1.6), 1), drums=(lambda: M1(lambda g: g.add(drums(), None, (-.13, 0, 0))), 0, 0, (1.1, 2.06), 1), tackle=(tackle, 0, 0, (.24, 1.5), 0), waste=(waste, 14, .10, (.5, .68), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    for k, v in LIB.items(): T = v[0]().arrays()[0]; assert np.isfinite(T).all(), k; print(f'{k:15s}{len(T):7d} tris lo {T.reshape(-1, 3).min(0).round(3)} hi {T.reshape(-1, 3).max(0).round(3)} foot {v[3]}')
