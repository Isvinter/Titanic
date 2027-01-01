"""Everything above the decks and below the counter: funnels, masts, boats, davits, cowls, cranes, bridge, dome, propellers. LIB as in props.py."""
import numpy as np
from meshlib import *
from props import rb, cushion, legs, PI
from details import slab
ell = lambda a, b, z, n=64, rake=0.: [(a*np.cos(t)-rake*z, b*np.sin(t), z) for t in np.linspace(0, 2*PI, n+1)]
D6 = lambda: __import__('details6')
def lifeboat(l=9.14, w=2.77, d=1.22, cover=True):
    m = Mesh(); n, k = 41, 15; u = np.linspace(-1, 1, n); v = np.linspace(-1, 1, 2*k+1)
    def sec(o): hw = (w/2-o)*(1-abs(u)**3.2)**.75+.02; sh = d+.38*abs(u)**2.6; return A([[(x*(l/2-o)*(1+.02*(1-abs(q))), y*abs(q)**.62*np.sign(q), o+(s-o)*abs(q)**2.3*(1-.0)+.12*abs(x)**4*(1-abs(q))) for x, y, s in zip(u, hw, sh)] for q in v])
    G = sec(0); m.grid(G, 'hull_white', flip=True); I = sec(.035); m.grid(I, 'teak' if not cover else 'hull_white')
    for s in (0, -1): m.tube(G[s], .035, 'teak', 8); [m.tube(G[j if s else -1-j]+[0, (-.012 if s else .012)*0, 0], .008, 'hull_white', 5) for j in range(2, 12, 2)]
    m.tube([(-l/2, 0, d+.38), (-l/2+.02, 0, .15), (-l/2+.6, 0, -.05), (l/2-.6, 0, -.05), (l/2-.02, 0, .15), (l/2, 0, d+.38)], .04, 'teak', 8)
    if cover:
        P, S = A(G[0]), A(G[-1]); c = (P+S)/2+[0, 0, .42]*np.ones((n, 1)); m.grid([P+[0, -.03, .02], (P+c)/2+[0, 0, .06], c, (S+c)/2+[0, 0, .06], S+[0, .03, .02]], 'canvas')
    else:
        for x in np.linspace(-l/2+1.4, l/2-1.4, 6): y = w/2*(1-abs(x/(l/2))**3.2)**.75-.03; rb(m, (x-.13, -y, .78), (x+.13, y, .82), 'pine', .008)
        for s in (-1, 1): m.tube([(-2.6, s*.5, .92), (2.6, s*.55, .92)], .03, 'pine', 8); rb(m, (2.2, s*.55-.09, .91), (3.1, s*.55+.09, .94), 'pine', .008)
    a = np.linspace(-l/2+.3, l/2-.3, 13); [m.tube([(x0, s*(w/2*(1-abs(x0/(l/2))**3.2)**.75+.03), .85), ((x0+x1)/2, s*(w/2*(1-abs((x0+x1)/l)**3.2)**.75+.06), .62), (x1, s*(w/2*(1-abs(x1/(l/2))**3.2)**.75+.03), .85)], .009, 'rope', 5, caps=False) for x0, x1 in zip(a, a[1:]) for s in (-1, 1)]; return m
def chain(l=9.): m = Mesh(); n = int(l/.42); [m.tube([(x+.28*np.cos(t), (.17*np.sin(t) if i % 2 else 0), .12+(0 if i % 2 else .17*np.sin(t))+.08) for t in np.linspace(0, 2*PI, 17)], .06, 'hull_black', 8, closed=True) for i, x in enumerate(np.linspace(-l/2, l/2, n))]; return m
def dome(w=8.0, l=9.0, h=1.9, low=.24):                                        # wrought-iron and glass dome over the forward stair, seen from inside and outside
    m = Mesh(); a = np.linspace(0, 2*PI, 65); sq = lambda t, p=.55: np.sign(t)*abs(t)**p; el = lambda k, z: [(l/2*k*sq(np.cos(t)), w/2*k*sq(np.sin(t)), z) for t in a]; K = [(np.cos(q), h*np.sin(q)) for q in np.linspace(0, PI/2*.97, 10)]
    m.grid([el(k, z) for k, z in K], 'dome_out', closed=True); m.grid([el(k*.995, z-.02) for k, z in K], 'dome_glass', flip=True, closed=True)
    for i in range(0, 64, 4): m.tube([A(el(k*.996, z-.01)[i]) for k, z in K], .034, 'iron', 6)
    for k, z in K[::2]: m.tube(A(el(k*.996, z-.01)), .024, 'gilt', 6, closed=True)
    m.grid([el(1.04, -.05), el(1.04, 0), el(1.0, .06)], 'hull_white', closed=True); m.grid([el(1.0, -low), el(1.0, 0)], 'panel_white', flip=True, closed=True); m.tube(A(el(1.0, -low))[:-1], .07, 'gilt', 8, closed=True); [m.tube([A(el(k*.99, z-.02)[i])*[1, 1, 1] for k, z, i in ((K[1][0], K[1][1], i0), (K[2][0], K[2][1], i0+1), (K[3][0], K[3][1], i0+2), (K[4][0], K[4][1], i0+1), (K[4][0], K[4][1], i0+3), (K[3][0], K[3][1], i0+2), (K[2][0], K[2][1], i0+3), (K[1][0], K[1][1], i0+4))], .013, 'gilt', 5) for i0 in range(0, 64, 4)]; m.tube(A(el(1.0, .0)), .09, 'gilt', 10, closed=True); m.lathe([(0, 0), (.03, .1), (.03, .9), (.0, .92)], 'gilt', (0, 0, h-1.15), 10); [m.lathe([(0, -.12), (.05, -.08), (.06, 0), (.03, .05)], 'lamp', (.45*r*np.cos(t), .45*r*np.sin(t), h-1.2+.15*r), 10) for r in (1, 1.7) for t in np.linspace(0, 2*PI, int(7*r), endpoint=False)]; [m.tube([(0, 0, h-1.0), (.25*r*np.cos(t), .25*r*np.sin(t), h-1.25), (.45*r*np.cos(t), .45*r*np.sin(t), h-1.15+.15*r)], .012, 'gilt', 6) for r in (1, 1.7) for t in np.linspace(0, 2*PI, int(7*r), endpoint=False)]; return m
def clock():                                                           # 'Honour and Glory crowning Time': carved panel with clock and two figures in high relief (details6). Back at -x
    m = Mesh(); rb(m, (-.12, -1.35, 0), (0, 1.35, 2.35), 'oak', .02); rb(m, (-.02, -1.45, 2.3), (.12, 1.45, 2.5), 'oak', .03); [rb(m, (-.02, s*1.25-.14, 0), (.1, s*1.25+.14, 2.3), 'oak', .02) for s in (-1, 1)]; g = Mesh(); g.lathe([(.30, .05), (.37, .07), (.40, .03), (.40, 0)], 'gilt', n=40); m.add(g, roty(PI/2), (0, 0, 1.45)); __import__('details').clock_dial(m, (.05, 0, 1.45), .305)
    for k in range(26):                                                # laurel round the dial
        a = -PI/2+(k+.5)*2*PI/26; sg = 1 if np.cos(a) > 0 else -1; y, z = .455*np.cos(a), 1.45+.455*np.sin(a); t = a+sg*PI/2*.8; [m.tube([(.03, y, z), (.055, y+.045*np.cos(t+e), z+.045*np.sin(t+e)), (.045, y+.095*np.cos(t+e), z+.095*np.sin(t+e))], [.006, .017, .003], 'oak', 6) for e in (-.45, .45)]
    m.add(__import__('details6').garland(), None, (0, 0, .92))
    [m.box((.0, sg*1.08-.012, .15), (.035, sg*1.08+.012, 2.2), 'oak') for sg in (-1, 1)]; m.lathe([(0, 0), (.10, .0), (.14, .06), (.09, .15), (.05, .20), (.07, .24), (0, .30)], 'oak', (.03, 0, 2.48), 20)
    d6 = __import__('details6'); m.add(d6.honour(), None, (.035, -.80, .18)); m.add(d6.glory(), None, (.055, .80, .18))      # Honour writes, Glory holds the wreath
    [rb(m, (-.01, y-.26, .10), (.20, y+.26, .185), 'oak', .015) for y in (-.80, .80)]
    a = np.linspace(0, PI, 41); [m.tube([(x, R*np.cos(t)*1.02, 1.74+R*.46*np.sin(t)) for t in a], r, 'oak', 10) for R, r, x in ((1.00, .022, .012), (.955, .030, .020), (.905, .016, .010))]; return m
def aerial(L=184.): m = Mesh(); t = np.linspace(0, 1, 40); [m.tube(np.stack([L*(t-.5), 0*t+y, -5.5*4*t*(1-t)], 1), .012, 'iron', 4, caps=False) for y in (-1.6, -.5, .5, 1.6)]; [m.cyl((s*L/2, -1.8, 0), (s*L/2, 1.8, 0), .05, 'teak', 8) for s in (-1, 1)]; return m
LIB = {n: (f, 0, 0, (0, 0), c) for n, f, c in (('boat', lambda: D6().lifeboat(), 1), ('boat_open', lambda: D6().lifeboat(cover=False), 1), ('cutter', lambda: D6().lifeboat(7.67, 2.18, .91), 1), ('cutter_open', lambda: D6().lifeboat(7.67, 2.18, .91, False), 1), ('collapsible', lambda: lifeboat(8.36, 2.44, .55), 1), ('chain', chain, 1), ('dome', dome, 1), ('dome_aft', lambda: dome(6.5, 6.2, 1.5, 1.32), 1), ('clock', clock, 1), ('aerial', aerial, 0))}
if __name__ == '__main__':
    import pathlib, sys
    O = pathlib.Path(__file__).resolve().parent.parent/'build/mesh'; mats = set(); tot = 0
    for n, (f, *_, col) in LIB.items(): m = f(); mats |= set(m.mats); t = m.write(O/f'{n}.tmesh', nocoll=not col); tot += t; '-v' in sys.argv and print(n, t)
    print(len(LIB), 'exterior parts', tot, 'triangles', sorted(mats))
