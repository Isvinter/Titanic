"""People in the lifeboats, seated and wrapped up against the cold, plus the gear that moves with the boats: davit arms, falls, oars. LIB as in props.py; placed by ATitanicShip::TickBoats."""
import numpy as np
from meshlib import *
from props import rb, PI
from details import Mesh, slab
COATS = ('wool_black', 'wool_brown', 'wool_grey', 'wool_navy', 'wool_green', 'wool_black')
def loft(m, S, mat, n=16, p=1.0):                                      # rings (centre, side, depth) from bottom to top
    t = np.linspace(0, 2*PI, n+1); sq = lambda v: np.sign(v)*abs(v)**p; m.grid([[(c[0]+d*sq(np.cos(a)), c[1]+w*sq(np.sin(a)), c[2]) for a in t] for c, w, d in S], mat, closed=True)
def head(m, mat='skin', n=30, k=24):                                   # origin at the chin joint, face to +x, about .24 m high
    a = np.linspace(-PI, PI, n+1); G = []
    for q in np.linspace(-PI/2+.02, PI/2-.02, k):
        z = np.sin(q); r = np.cos(q); row = []
        for t in a:
            g = lambda t0, z0, st, sz: np.exp(-((t-t0)/st)**2-((z-z0)/sz)**2); b = 1+.02*z; w = .076*b*(1-.16*max(0, -z)**1.5); d = .096
            f = .024*g(0, -.10, .16, .20)+.008*g(0, .12, .13, .28)-.010*g(.36, .10, .17, .13)-.010*g(-.36, .10, .17, .13)+.006*g(0, .30, .6, .10)+.010*g(0, -.78, .35, .16)+.005*g(0, -.45, .22, .06)-.004*g(0, -.53, .25, .03)+.005*g(.62, -.12, .25, .2)+.005*g(-.62, -.12, .25, .2)
            row.append((np.cos(t)*(d*r+f), np.sin(t)*(w*r+f*.7), .115+.118*z))
        G.append(row)
    m.grid(G, mat, closed=True); [m.lathe([(0, 0), (.018, .002), (.022, .009), (0, .011)], mat, (.0, s*.076, .115), 8) for s in (-1, 1)]
def cap(m, mat, k=1.09, lo=-.15, back=0):                              # hair or knitted cap: upper part of the skull, lower at the nape
    a = np.linspace(-PI, PI, 25); G = []
    for q in np.linspace(0, 1, 9): G.append([(np.cos(t)*.096*k*np.cos(p), np.sin(t)*.076*k*np.cos(p), .115+.118*k*np.sin(p)) for t in a for p in (((lo+.62*(1+np.cos(t))/2-back*.5*(1-np.cos(t))/2)*(1-q)+PI/2*.99*q),)])
    m.grid(G, mat, closed=True)
def hat(m, kind, q):
    if kind == 'flat': cap(m, 'hair'); loft(m, [((.0, 0, .175), .092, .112), ((.0, 0, .20), .112, .130), ((.005, 0, .225), .112, .130), ((0, 0, .246), .06, .07), ((0, 0, .249), .002, .002)], 'wool_grey', 22); slab(m, [(.10, -.07, .186), (.165, -.045, .176), (.165, .045, .176), (.10, .07, .186)], [(.10, -.07, .178), (.165, -.045, .168), (.165, .045, .168), (.10, .07, .178)], 'wool_grey')
    elif kind == 'bowler': cap(m, 'hair'); loft(m, [((0, 0, .180), .092, .110), ((0, 0, .182), .125, .150), ((0, 0, .190), .128, .153), ((0, 0, .188), .090, .108), ((0, 0, .245), .086, .102), ((0, 0, .285), .060, .072), ((0, 0, .298), .002, .002)], 'wool_black', 24)
    elif kind == 'sailor': cap(m, 'hair'); loft(m, [((0, 0, .172), .086, .104), ((0, 0, .205), .088, .106), ((0, 0, .215), .125, .142), ((0, 0, .235), .125, .142), ((0, 0, .245), .002, .002)], 'wool_navy', 24)
    elif kind == 'wide': cap(m, 'hair', 1.14, -.3); loft(m, [((0, 0, .195), .10, .115), ((.01, 0, .198), .20, .215), ((.01, 0, .206), .205, .22), ((0, 0, .210), .10, .115), ((-.01, 0, .275), .092, .105), ((-.01, 0, .285), .002, .002)], 'velvet_red' if q.random() < .3 else 'wool_black', 24); m.tube([(.102*np.cos(t), .100*np.sin(t), .216) for t in np.linspace(0, 2*PI, 21)[:-1]], .012, 'linen', 6, closed=True)
    elif kind == 'shawl':                                              # wrapped over head and shoulders, open at the face
        a = np.linspace(.62, 2*PI-.62, 19); mat = ('blanket', 'wool_grey', 'wool_brown', 'wool_green')[q.integers(4)]; G = [[(np.cos(t)*d-.012, np.sin(t)*w, z) for t in a] for z, w, d in ((-.20, .205, .16), (-.12, .19, .15), (-.03, .115, .125), (.06, .098, .115), (.14, .100, .122), (.20, .090, .112), (.245, .055, .07), (.262, .004, .005))]; m.grid(G, mat); m.grid(G, mat, flip=True); m.tube([(np.cos(t)*d-.012, np.sin(t)*w, z) for z, w, d in ((-.12, .19, .15), (-.03, .115, .125), (.06, .098, .115), (.14, .100, .122), (.20, .090, .112), (.245, .055, .07)) for t in (.62,)], .011, mat, 6); m.tube([(np.cos(t)*d-.012, -np.sin(t)*w, z) for z, w, d in ((-.12, .19, .15), (-.03, .115, .125), (.06, .098, .115), (.14, .100, .122), (.20, .090, .112), (.245, .055, .07)) for t in (.62,)], .011, mat, 6)
        cap(m, 'hair', 1.04)
    else: cap(m, 'hair', 1.10, -.35); m.lathe([(0, -.05), (.045, -.02), (.05, .01), (0, .05)], 'hair', (-.10, 0, .16), 12)
def person(q, crew=False, oar=0):
    """Seated figure, seat at z = 0, facing +x."""
    m = Mesh(); c = 'wool_navy' if crew else COATS[q.integers(len(COATS))]; woman = not crew and q.random() < .68; h = q.uniform(.92, 1.03)*(1 if not woman else .95); lean = q.uniform(.02, .16) if not oar else .22; L = lambda z: lean*(z/.5)**1.3
    T = [((-.03, 0, -.03), .185, .150), ((-.02+L(.08), 0, .08), .185, .145), ((L(.22), 0, .22), .170, .130), ((L(.36), 0, .36), .190, .135), ((L(.46), 0, .46), .200, .120), ((L(.52), 0, .52), .165, .095), ((L(.56), 0, .56), .085, .070), ((L(.60)+.01, 0, .61), .056, .056)]; loft(m, T, c, 18, .85)
    if woman: loft(m, [((.30, 0, -.47), .24, .22), ((.32, 0, -.30), .22, .19), ((.28, 0, -.10), .20, .20), ((.16, 0, .06), .19, .20), ((.03, 0, .13), .17, .14)], c, 18, .85)
    else:
        for s in (-1, 1): m.tube([(-.02, s*.095, .02), (.22, s*.12, .045), (.40, s*.13, .02), (.44, s*.13, -.06), (.42, s*.13, -.40)], [.088, .082, .070, .066, .052], c if q.random() < .5 else 'wool_black', 10); rb(m, (.35, s*.13-.045, -.47), (.62, s*.13+.045, -.38), 'black', .02)
    if q.random() < .8:                                                # cork life-belt
        for z0, z1 in ((.15, .285), (.295, .44)):
            for u in np.linspace(-.14, .14, 4): x = L((z0+z1)/2); rb(m, (x+.125-abs(u)*.18, u-.042, z0), (x+.185-abs(u)*.18, u+.042, z1), 'linen', .012); rb(m, (x-.185+abs(u)*.18, u-.042, z0), (x-.125+abs(u)*.18, u+.042, z1), 'linen', .012)
        [m.tube([(L(.4)-.12, s*.10, .44), (L(.5), s*.105, .535), (L(.4)+.12, s*.10, .44)], .017, 'linen', 6) for s in (-1, 1)]; m.tube([(L(.2)+.165*np.cos(t), .195*np.sin(t), .20) for t in np.linspace(0, 2*PI, 21)[:-1]], .010, 'linen', 5, closed=True)
    fold = q.random()
    for s in (-1, 1):
        sh = A([L(.46), s*.185, .465]); hand = A([.52, s*.10, .24]) if oar else A([.21+L(.2), -s*.05, .22+s*.02]) if fold < .5 else A([.33, s*.07, .10]); el = (sh+hand)/2+A([-.03, s*.09, -.10]); m.tube([sh, sh*.45+el*.55+A([0, s*.02, .02]), el, el*.4+hand*.6, hand], [.062, .056, .050, .042, .036], c, 10); m.lathe([(0, -.045), (.030, -.03), (.036, .01), (.022, .045), (0, .052)], 'skin' if q.random() < .5 else 'wool_black', tuple(hand+A([.02, 0, 0])), 10)
    g = Mesh(); head(g); hat(g, 'sailor' if crew else ('shawl', 'wide', 'shawl', 'bun')[q.integers(4)] if woman else ('flat', 'bowler', 'flat', 'bare')[q.integers(4)], q); m.add(g, rotz(q.uniform(-.5, .5))@roty(q.uniform(.0, .30)), (L(.62)+.015, 0, .60)); return m, h
def crowd(l, w, part, parts, seed):                                    # every parts-th seat of the open boat
    m = Mesh(); q = np.random.default_rng(seed); seats = []; X = np.linspace(-l/2+1.4, l/2-1.4, 6)
    for i, x in enumerate(X): y = w/2*(1-abs(x/(l/2))**3.2)**.75-.03; n = 4 if y > 1.1 else 3; seats += [(x+q.uniform(-.03, .03), v, 0 if i < 5 else 180, i) for v in np.linspace(-y+.33, y-.33, n)]
    order = np.random.default_rng(5).permutation(len(seats))
    for k in order[part::parts]: x, y, yaw, i = seats[k]; p, h = person(q, crew=q.random() < .10); m.add(p, rotz(np.radians(yaw+q.uniform(-14, 14)))*h, (x, y, .82))
    if part == 0: p, h = person(np.random.default_rng(seed+77), crew=True); m.add(p, rotz(0)*h, (-l/2+.75, 0, .95)); rb(m, (-l/2+.5, -.45, .88), (-l/2+.95, .45, .93), 'pine', .01)       # coxswain at the tiller
    return m
def oar(): m = Mesh(); m.tube([(0, -.95, .10), (0, -.7, .075), (0, 2.6, -.28)], [.019, .030, .026], 'pine', 8); slab(m, [(-.075, 3.6, -.383), (.075, 3.6, -.383), (.05, 2.6, -.262), (-.05, 2.6, -.262)][::-1], [(-.075, 3.6, -.398), (.075, 3.6, -.398), (.05, 2.6, -.30), (-.05, 2.6, -.30)][::-1], 'pine'); return m   # origin in the rowlock, blade towards +y
def arm():                                                             # Welin davit arm with toothed quadrant, origin at the centre of the quadrant, head at y .60 z 3.85
    m = Mesh(); C = 'paint_white'; S = [((0, -.02, .05), .17, .11), ((0, -.30, .9), .15, .10), ((0, -.42, 1.9), .13, .09), ((0, -.25, 2.9), .11, .08), ((0, .12, 3.6), .09, .065), ((0, .42, 3.86), .075, .055), ((0, .66, 3.90), .06, .05)]
    from scipy.interpolate import CubicSpline; F_ = CubicSpline(range(7), [(*c, w, t) for c, w, t in S]); S = [((v[0], v[1], v[2]), v[3], v[4]) for v in F_(np.linspace(0, 6, 25))]; P = [A(c) for c, _, _ in S]; e = len(S)-1
    for s in (-1, 1): G = [[p+A([s*t, 0, 0])+n*w*k for k, t in ((-1, .02), (1, .02), (1, .05), (-1, .05), (-1, .02))] for (p, (_, w, t_)), n in zip(zip(P, S), [norm(np.cross([1., 0, 0], P[min(i+1, e)]-P[max(i-1, 0)])) for i in range(e+1)])]; m.grid(G, C, flip=s > 0); m.grid(G, C, flip=s < 0)
    G = [[p+n*w*.55*k+A([u, 0, 0]) for k, u in ((-1, -.03), (1, -.03), (1, .03), (-1, .03), (-1, -.03))] for (p, (_, w, t_)), n in zip(zip(P, S), [norm(np.cross([1., 0, 0], P[min(i+1, e)]-P[max(i-1, 0)])) for i in range(e+1)])]; m.grid(G, C); m.grid(G, C, flip=True)
    from details import gear; g = Mesh(); gear(g, (0, 0, -.05), .60, .10, 26, C, a0=PI*.82, a1=PI*1.72, r0=.44); [g.tube([(0, 0, 0), (.48*np.cos(a), .48*np.sin(a), 0)], .035, C, 6) for a in (PI*.86, PI*1.27, PI*1.68)]; m.add(g, rotz(PI/2)@rotx(PI/2)); m.cyl((-.09, 0, 0), (.09, 0, 0), .09, 'steel', 18); m.cyl((-.07, .60, 3.85), (.07, .60, 3.85), .05, 'steel', 14); return m
def block(): m = Mesh(); [rb(m, (x-.012, -.06, -.26), (x+.012, .06, -.02), 'teak', .008) for x in (-.05, 0, .05)]; m.cyl((-.065, 0, -.13), (.065, 0, -.13), .05, 'steel', 14); m.tube([(0, 0, -.02), (0, 0, .03)], .02, 'iron', 6); m.tube([(0, 0, -.26), (0, .03, -.31), (0, 0, -.36), (0, -.03, -.32)], .012, 'iron', 6); return m
def fall(): m = Mesh(); [m.cyl((x, y, -1), (x, y, 0), .011, 'rope', 6, caps=False) for x, y in ((-.03, .03), (.03, .03), (-.03, -.03), (.03, -.03))]; return m      # one metre of the four-part tackle, stretched by the game
B = (9.14, 2.77); K = (7.67, 2.18)
LIB = dict(**{f'crowd_boat{i}': (lambda i=i: crowd(*B, i, 4, 40+i), 0, 0, (9, 2.7), 0) for i in range(4)}, **{f'crowd_cutter{i}': (lambda i=i: crowd(*K, i, 4, 60+i), 0, 0, (7.6, 2.1), 0) for i in range(2)}, oar=(oar, 0, 0, (.2, 4.6), 0), davit_arm=(arm, 0, 0, (.4, 1.2), 0), fall_block=(block, 0, 0, (.2, .2), 0), fall=(fall, 0, 0, (.1, .1), 0), person_f=(lambda: M1(3), 0, 0, (.7, .5), 0), person_m=(lambda: M1(8), 0, 0, (.7, .5), 0), person_c=(lambda: M1(4, True), 0, 0, (.7, .5), 0))
def M1(s, crew=False): p, h = person(np.random.default_rng(s), crew); m = Mesh(); m.add(p, None, (0, 0, .47)); return m
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write({k: v for k, v in LIB.items()})
elif __name__ == '__main__':
    for n, (f, *_) in LIB.items(): P = f().arrays()[0]; V = P.reshape(-1, 3); print(f'{n:14s} {len(P):6d} tris lo {V.min(0).round(2)} hi {V.max(0).round(2)}', '' if np.isfinite(V).all() else 'NAN')
