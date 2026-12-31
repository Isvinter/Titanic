"""Everything above the decks and below the counter: funnels, masts, boats, davits, cowls, cranes, bridge, dome, propellers. LIB as in props.py."""
import numpy as np
from meshlib import *
from props import rb, cushion, legs, PI
from details import slab
ell = lambda a, b, z, n=64, rake=0.: [(a*np.cos(t)-rake*z, b*np.sin(t), z) for t in np.linspace(0, 2*PI, n+1)]
def funnel(h=19.2, k=.155):                                            # 24'6" x 19', raked aft, black top, steam pipes, rungs
    m = Mesh(); a, b = 3.73, 2.9; top = .78*h
    m.grid([ell(a, b, z, rake=k) for z in np.linspace(0, top, 9)], 'funnel', flip=False, closed=True); m.grid([ell(a, b, z, rake=k) for z in np.linspace(top, h, 4)], 'hull_black', closed=True); m.grid([ell(a-.05, b-.05, z, rake=k) for z in (h, h*.6)], 'hull_black', closed=True); m.tube(A(ell(a+.03, b+.03, h, rake=k)), .07, 'hull_black', 8, closed=True)
    m.grid([ell(a-.05, b-.05, h*.8, rake=k), ell(.01, .01, h*.8, rake=k)], 'black', closed=True)
    for z in np.arange(1.9, h, 1.9): m.tube(A(ell(a+.01, b+.01, z, rake=k)), .035, 'funnel' if z < top else 'hull_black', 6, closed=True)
    for s in (-1, 1):
        for x in ((a+.28,) if s > 0 else (-a-.28,)): m.tube([(x, 0, 0), (x-k*h, 0, h+.3)], .16, 'funnel', 12); m.lathe([(.16, 0), (.27, .1), (.27, .8), (.2, .9)], 'brass', (x-k*h*.62, 0, h*.62), 14)
        m.tube([(0, s*(b+.12), 0), (-k*h, s*(b+.12), h)], .09, 'funnel', 10); [m.cyl((-k*z-.18, s*(b+.09), z), (-k*z+.18, s*(b+.09), z), .013, 'hull_black', 5, caps=False) for z in np.arange(.6, h, .4)]
        for x, y in ((9, 8.5), (-9, 8.5), (2, 9.5)): m.tube([(x*.3-k*h*.86, s*b*.95, h*.86), (x, s*y, .1)], .014, 'iron', 5, caps=False)
    m.grid([ell(a+1.0, b+.9, 0), ell(a+.9, b+.8, 1.1), ell(a+.05, b+.05, 1.25, rake=k)], 'hull_white', closed=True); return m
def funnel_base():                                                     # what stays on the casing when a funnel has gone: torn collar round the black uptake
    m = Mesh(); a, b = 3.60, 2.77; r = np.random.default_rng(4).uniform(.25, .85, 65); r[-1] = r[0]; t = np.linspace(0, 2*PI, 65); lo, hi = [[((a+o)*np.cos(q), (b+o)*np.sin(q), z) for q in t] for o, z in ((0, 0), )][0], [(a*np.cos(q)+.06*np.sin(9*q), b*np.sin(q)+.06*np.cos(7*q), z) for q, z in zip(t, r)]
    [m.grid([lo, hi], 'funnel', flip=f, closed=True) for f in (0, 1)]; m.grid([ell(a, b, .06), ell(.01, .01, .06)], 'black', closed=True); m.grid([ell(.01, .01, .06), ell(a, b, .06)], 'black', closed=True); return m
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
def davit():                                                           # frame of the Welin quadrant davit with its rack; the arm is people.arm and moves
    m = Mesh(); rb(m, (-.42, -.85, 0), (.42, .95, .10), 'paint_white', .02); [slab(m, [(s*.24-.03, -.55, .62), (s*.24+.03, -.55, .62), (s*.24+.03, .45, .62), (s*.24-.03, .45, .62)], [(s*.24-.05, -.80, .1), (s*.24+.05, -.80, .1), (s*.24+.05, .90, .1), (s*.24-.05, .90, .1)], 'paint_white') for s in (-1, 1)]
    m.cyl((0, -.75, .55), (0, .75, .55), .035, 'steel', 12); [rb(m, (-.27, y-.05, .1), (.27, y+.05, .66), 'paint_white', .02) for y in (-.62, .70)]; [rb(m, (-.06, y-.012, .1), (.06, y+.012, .15), 'steel_dark', .003) for y in np.arange(-.5, .62, .075)]; g = [(.21*np.cos(t), -.86, .55+.21*np.sin(t)) for t in np.linspace(0, 2*PI, 25)[:-1]]; m.tube(g, .016, 'steel', 8, closed=True); [m.tube([(0, -.86, .55), g[k]], .010, 'steel', 6) for k in range(0, 24, 6)]; m.cyl((0, -.88, .55), (0, -.70, .55), .03, 'steel', 10); return m
def cowl(r=.45, h=2.2):                                                 # ventilator: stem, turning ring with handles, bell mouth painted red inside
    m = Mesh(); z = h*.7; m.tube([(0, 0, 0), (0, 0, z)], r*.62, 'paint_white', 28, caps=False); t = np.linspace(0, PI/2, 15); P = [(0, 0, z-.12), (0, 0, z-.04)]+[(r*1.1*(1-np.cos(a)), 0, z+r*1.1*np.sin(a)) for a in t]; W = lambda k: np.r_[r*.62*k, r*.62*k, r*k*(.62+.63*(t/(PI/2))**1.5)]
    m.tube(P, W(1.0), 'paint_white', 28, caps=False); p, n, u, k = Mesh().tube(P, W(.97), 'paint_red', 28, caps=False).arrays(); m.tris(p[:, ::-1], 'paint_red', -n[:, ::-1], u[:, ::-1]); m.tube([(P[-1][0], r*1.25*np.cos(a), P[-1][2]+r*1.25*np.sin(a)) for a in np.linspace(0, 2*PI, 33)], .03, 'paint_white', 8, closed=True)
    m.lathe([(r*.62, z-.2), (r*.70, z-.19), (r*.70, z-.10), (r*.62, z-.09)], 'paint_white', n=28); m.lathe([(r*.62, .0), (r*.86, .0), (r*.86, .05), (r*.62, .06)], 'paint_white', n=28); [m.tube([(0, s*r*.68, z-.15), (0, s*(r*.68+.16), z-.15), (0, s*(r*.68+.16), z-.32)], .013, 'brass', 8) for s in (-1, 1)]; return m
def mast(h=42., r=.42, rake=.155, nest=True):
    m = Mesh(); f = lambda z: (-rake*z, 0, z); m.tube([f(z) for z in (0, h*.55, h*.8, h)], [r, r*.8, r*.45, r*.2], 'funnel', 18)
    if nest:
        z = 15.2; c = A(f(z))+[r+.75, 0, 0]; a = np.linspace(0, 2*PI, 25); [m.grid([[(c[0]+q*np.cos(t), c[1]+q*np.sin(t), zz) for t in a] for q, zz in ((.72, z), (.8, z+1.15))], 'funnel', flip=fl, closed=True) for fl in (0, 1)]; m.disc((c[0], 0, z+.02), .72, 'teak'); m.lathe([(.16, 0), (.15, .02), (.09, .16), (.05, .2), (0, .22)], 'brass', (c[0]-.5, 0, z+1.7), 16)
        m.lathe([(0, 0), (.14, 0), (.14, .28), (0, .34)], 'lamp', tuple(A(f(24))+[r+.15, 0, 0]), 14)
    for s in (-1, 1):
        for dx in (-3.5, -1.5, .5, 2.5): m.tube([A(f(h*.55)), (dx-2.0, s*10.5, .4)], .013, 'iron', 5, caps=False)
        for z in np.arange(1, h*.55, .8): t = z/(h*.55); m.tube([(-3.5+(-2+0)*(1-t)+3.5*t-rake*h*.55*t+(-0)*0, s*10.5*(1-t), z), (.5-2*(1-t)-.5*t-rake*h*.55*t, s*10.5*(1-t), z)], .006, 'rope', 4, caps=False)
    return m
def bollard(): m = Mesh(); rb(m, (-.75, -.25, 0), (.75, .25, .08), 'hull_black', .02); [m.lathe([(.18, .08), (.17, .5), (.23, .56), (.23, .62), (0, .66)], 'hull_black', (x, 0, 0), 20) for x in (-.45, .45)]; return m
def capstan(): m = Mesh(); m.lathe([(.62, 0), (.62, .12), (.4, .2), (.3, .5), (.33, .85), (.5, 1.0), (.5, 1.12), (0, 1.2)], 'hull_black', n=28); [m.box((.32*np.cos(a)-.03, .32*np.sin(a)-.03, .2), (.36*np.cos(a)+.03, .36*np.sin(a)+.03, .95), 'hull_black') for a in np.linspace(0, 2*PI, 8, endpoint=False)]; return m
def anchor_center(): m = Mesh(); m.tube([(-3.2, 0, .55), (1.8, 0, .55)], .22, 'hull_black', 14); m.tube([(1.6, -1.3, 1.3), (1.9, -1.0, .6), (2.0, 0, .5), (1.9, 1.0, .6), (1.6, 1.3, 1.3)], [.1, .26, .34, .26, .1], 'hull_black', 14); m.tube([(-3.1+.35*np.cos(t), .35*np.sin(t), .55) for t in np.linspace(0, 2*PI, 25)], .08, 'hull_black', 10, closed=True); return m
def chain(l=9.): m = Mesh(); n = int(l/.42); [m.tube([(x+.28*np.cos(t), (.17*np.sin(t) if i % 2 else 0), .12+(0 if i % 2 else .17*np.sin(t))+.08) for t in np.linspace(0, 2*PI, 17)], .06, 'hull_black', 8, closed=True) for i, x in enumerate(np.linspace(-l/2, l/2, n))]; return m
def propeller(R=3.58, n=3, sgn=1):
    m = Mesh(); g = Mesh(); g.lathe([(0, -1.0), (.35, -.9), (.62, -.5), (.66, .5), (.4, .9)], 'bronze', n=28); m.add(g, roty(PI/2))
    for i in range(n):
        th = 2*PI*i/n; r = np.linspace(.12, 1, 18); w = .34*np.sin(np.clip(r*1.02, 0, 1)**.9*PI*.93+.15)*R*(1 if n == 3 else .8); pit = np.arctan2(R*1.55, 2*PI*r*R)*1.0
        for s, f in ((1, False), (-1, True)):
            G = []
            for q in np.linspace(-1, 1, 11): c = w*q; t = .055*(1-q*q)*(1.15-r)*s*R*.6; a = th+sgn*c*np.cos(pit)/(r*R); G.append(np.stack([-c*np.sin(pit)+t, r*R*np.cos(a), r*R*np.sin(a)], 1))
            m.grid(G, 'bronze', flip=f != (sgn < 0)); m.grid(G, 'bronze', flip=f == (sgn < 0))
    return m
def rudder(): m = Mesh(); P = [(0, 0), (0, 11.5), (-1.6, 11.6), (-2.5, 10.6), (-3.6, 8.5), (-4.4, 5.5), (-4.2, 2.6), (-3.0, .7), (-1.2, 0)]; [m.tris([[(P[0][0]-.0, s*.22, P[0][1]), (P[i][0], s*.22*(1+P[i][0]/6), P[i][1]), (P[i+1][0], s*.22*(1+P[i+1][0]/6), P[i+1][1])][::1 if s < 0 else -1] for i in range(1, len(P)-1)], 'hull_side') for s in (-1, 1)]; Q = P+[P[0]]; m.quads([[(a[0], -.22*(1+a[0]/6), a[1]), (a[0], .22*(1+a[0]/6), a[1]), (b[0], .22*(1+b[0]/6), b[1]), (b[0], -.22*(1+b[0]/6), b[1])] for a, b in zip(Q, Q[1:])], 'hull_side'); m.quads([[(a[0], -.22*(1+a[0]/6), a[1]), (b[0], -.22*(1+b[0]/6), b[1]), (b[0], .22*(1+b[0]/6), b[1]), (a[0], .22*(1+a[0]/6), a[1])] for a, b in zip(Q, Q[1:])], 'hull_side'); return m
def bossing(): m = Mesh(); m.tube([(14, 0, .0), (8, .0, 0), (2.5, 0, 0), (0, 0, 0)], [2.2, 1.7, .95, .7], 'hull_side', 24); return m
def bridge():                                                          # navigating bridge: glazed screen and roof amidships, open wings with cabs. Origin on deck at the front edge
    m = Mesh(); W = 7.6; H = 2.45; d = 4.62
    for y in np.linspace(-W, W, 12): rb(m, (-.09, y-.05, 1.05), (.03, y+.05, H-.2), 'teak', .01)
    rb(m, (-.1, -W-.05, H-.3), (.04, W+.05, H-.05), 'steel_white', .01); rb(m, (-.12, -W-.05, 1.0), (.05, W+.05, 1.08), 'teak', .01); rb(m, (-d, -W-.25, H-.05), (.35, W+.25, H+.08), 'steel_white', .02); m.box((-d+.02, -W-.2, H-.06), (.3, W+.2, H-.05), 'ceil_white'); m.box((-d, -W-.25, H+.08), (.35, W+.25, H+.09), 'roof')
    for s in (-1, 1):
        [rb(m, (x-.05, s*W-.05, 0), (x+.05, s*W+.05, H-.05), 'steel_white', .01) for x in (-.1, -2.2, -4.2)]; y0, y1 = sorted((s*12.0, s*14.35)); rb(m, (-2.6, y0, H-.1), (.25, y1, H+.02), 'steel_white', .03); m.box((-2.6, y0, H+.02), (.25, y1, H+.03), 'roof'); [rb(m, (x-.05, y-.05, 0), (x+.05, y+.05, H-.1), 'steel_white', .01) for x in (-2.5, .1) for y in (y0+.1, y1-.1)]
        q0, q1 = sorted((s*14.2, s*14.26)); rb(m, (-2.5, q0, .0), (.1, q1, 1.05), 'steel_white', .01); [rb(m, (.02, min(s*12.1, s*14.2)+(2.1*k/3), 1.05), (.1, min(s*12.1, s*14.2)+(2.1*k/3)+.06, H-.1), 'teak', .01) for k in range(4)]; y = s*14.62; m.lathe([(0, 0), (.13, 0), (.13, .3), (.06, .4), (0, .4)], 'lamp_red' if s < 0 else 'lamp_green', (-.6, y-.1*s, 1.1), 14); rb(m, (-1.4, min(y-.2*s, y-.26*s), .9), (0, max(y-.2*s, y-.26*s), 1.7), 'hull_black', .01)
    return m
def dome(w=8.0, l=9.0, h=1.9, low=.24):                                        # wrought-iron and glass dome over the forward stair, seen from inside and outside
    m = Mesh(); a = np.linspace(0, 2*PI, 65); sq = lambda t, p=.55: np.sign(t)*abs(t)**p; el = lambda k, z: [(l/2*k*sq(np.cos(t)), w/2*k*sq(np.sin(t)), z) for t in a]; K = [(np.cos(q), h*np.sin(q)) for q in np.linspace(0, PI/2*.97, 10)]
    m.grid([el(k, z) for k, z in K], 'dome_out', closed=True); m.grid([el(k*.995, z-.02) for k, z in K], 'dome_glass', flip=True, closed=True)
    for i in range(0, 64, 4): m.tube([A(el(k*.996, z-.01)[i]) for k, z in K], .034, 'iron', 6)
    for k, z in K[::2]: m.tube(A(el(k*.996, z-.01)), .024, 'gilt', 6, closed=True)
    m.grid([el(1.04, -.05), el(1.04, 0), el(1.0, .06)], 'hull_white', closed=True); m.grid([el(1.0, -low), el(1.0, 0)], 'panel_white', flip=True, closed=True); m.tube(A(el(1.0, -low))[:-1], .07, 'gilt', 8, closed=True); [m.tube([A(el(k*.99, z-.02)[i])*[1, 1, 1] for k, z, i in ((K[1][0], K[1][1], i0), (K[2][0], K[2][1], i0+1), (K[3][0], K[3][1], i0+2), (K[4][0], K[4][1], i0+1), (K[4][0], K[4][1], i0+3), (K[3][0], K[3][1], i0+2), (K[2][0], K[2][1], i0+3), (K[1][0], K[1][1], i0+4))], .013, 'gilt', 5) for i0 in range(0, 64, 4)]; m.tube(A(el(1.0, .0)), .09, 'gilt', 10, closed=True); m.lathe([(0, 0), (.03, .1), (.03, .9), (.0, .92)], 'gilt', (0, 0, h-1.15), 10); [m.lathe([(0, -.12), (.05, -.08), (.06, 0), (.03, .05)], 'lamp', (.45*r*np.cos(t), .45*r*np.sin(t), h-1.2+.15*r), 10) for r in (1, 1.7) for t in np.linspace(0, 2*PI, int(7*r), endpoint=False)]; [m.tube([(0, 0, h-1.0), (.25*r*np.cos(t), .25*r*np.sin(t), h-1.25), (.45*r*np.cos(t), .45*r*np.sin(t), h-1.15+.15*r)], .012, 'gilt', 6) for r in (1, 1.7) for t in np.linspace(0, 2*PI, int(7*r), endpoint=False)]; return m
def clock():                                                           # 'Honour and Glory crowning Time': carved panel with clock and two figures in high relief (details6). Back at -x
    m = Mesh(); rb(m, (-.12, -1.35, 0), (0, 1.35, 2.35), 'oak', .02); rb(m, (-.02, -1.45, 2.3), (.12, 1.45, 2.5), 'oak', .03); [rb(m, (-.02, s*1.25-.14, 0), (.1, s*1.25+.14, 2.3), 'oak', .02) for s in (-1, 1)]; m.lathe([(.36, 0), (.40, .02), (.38, .06), (.30, .07)], 'gilt', n=40) if 0 else None; g = Mesh(); g.lathe([(.30, .05), (.37, .07), (.40, .03), (.40, 0)], 'gilt', n=40); m.add(g, roty(PI/2), (0, 0, 1.45)); __import__('details').clock_dial(m, (.05, 0, 1.45), .305)
    for k in range(26):                                                # laurel round the dial
        a = -PI/2+(k+.5)*2*PI/26; sg = 1 if np.cos(a) > 0 else -1; y, z = .455*np.cos(a), 1.45+.455*np.sin(a); t = a+sg*PI/2*.8; [m.tube([(.03, y, z), (.055, y+.045*np.cos(t+e), z+.045*np.sin(t+e)), (.045, y+.095*np.cos(t+e), z+.095*np.sin(t+e))], [.006, .017, .003], 'oak', 6) for e in (-.45, .45)]
    m.add(__import__('details6').garland(), None, (0, 0, .92))
    [m.box((.0, sg*1.08-.012, .15), (.035, sg*1.08+.012, 2.2), 'oak') for sg in (-1, 1)]; m.lathe([(0, 0), (.10, .0), (.14, .06), (.09, .15), (.05, .20), (.07, .24), (0, .30)], 'oak', (.03, 0, 2.48), 20)
    d6 = __import__('details6'); m.add(d6.honour(), None, (.035, -.80, .18)); m.add(d6.glory(), None, (.055, .80, .18))      # Honour writes, Glory holds the wreath
    [rb(m, (-.01, y-.26, .10), (.20, y+.26, .185), 'oak', .015) for y in (-.80, .80)]
    a = np.linspace(0, PI, 41); [m.tube([(x, R*np.cos(t)*1.02, 1.74+R*.46*np.sin(t)) for t in a], r, 'oak', 10) for R, r, x in ((1.00, .022, .012), (.955, .030, .020), (.905, .016, .010))]; return m
def cherub(): m = Mesh(); m.lathe([(.16, 0), (.18, .1), (.12, .16), (.1, .3), (.13, .34)], 'oak', n=18); m.lathe([(.06, .34), (.09, .5), (.11, .66), (.09, .82), (.04, .88)], 'bronze', n=14); m.lathe([(0, .86), (.06, .9), (.075, .97), (.05, 1.04), (0, 1.06)], 'bronze', n=14); m.tube([(0, .07, .8), (.05, .16, .95), (.03, .1, 1.18)], .025, 'bronze', 8); m.tube([(.03, .1, 1.0), (.03, .1, 1.3)], .018, 'bronze', 8); m.lathe([(0, 0), (.07, .03), (.09, .12), (.05, .2), (0, .24)], 'lamp', (.03, .1, 1.28), 16); return m
def skylight(l=5., w=3.): m = Mesh(); rb(m, (-l/2, -w/2, 0), (l/2, w/2, .8), 'hull_white', .02); [(m.quad(*[(-l/2, s*w/2, .8), (l/2, s*w/2, .8), (l/2, 0, 1.5), (-l/2, 0, 1.5)][::s], 'port_out')) for s in (1, -1)]; [m.tube([(x, -w/2, .82), (x, 0, 1.53), (x, w/2, .82)], .03, 'teak', 6) for x in np.linspace(-l/2, l/2, 8)]; [m.tris([[(s*l/2, -w/2, .8), (s*l/2, w/2, .8), (s*l/2, 0, 1.5)][::s]], 'hull_white') for s in (-1, 1)]; return m
def deckhouse_vent(): m = Mesh(); rb(m, (-.7, -.7, 0), (.7, .7, 1.7), 'hull_white', .03); rb(m, (-.8, -.8, 1.7), (.8, .8, 1.8), 'hull_white', .03); [m.box((s*.7-(.01 if s < 0 else 0), -.5, z), (s*.7+(.01 if s > 0 else 0), .5, z+.05), 'black') for s in (-1, 1) for z in np.arange(.5, 1.5, .12)]; return m
def docking_bridge(): m = Mesh(); rb(m, (-1.1, -11, 2.4), (1.1, 11, 2.5), 'teak', .02); [m.cyl((x, y, 0), (x, y, 2.4), .06, 'paint_white', 10) for x in (-.9, .9) for y in np.linspace(-10.5, 10.5, 7)]; [m.cyl((x, y, 2.5), (x, y, 3.5), .018, 'paint_white', 6) for x in (-1.05, 1.05) for y in np.linspace(-11, 11, 15)]; [m.cyl((x, -11, 2.5+h), (x, 11, 2.5+h), .016, 'paint_white', 6) for x in (-1.05, 1.05) for h in (.35, .7, 1.0)]; return m
def aerial(L=184.): m = Mesh(); t = np.linspace(0, 1, 40); [m.tube(np.stack([L*(t-.5), 0*t+y, -5.5*4*t*(1-t)], 1), .012, 'iron', 4, caps=False) for y in (-1.6, -.5, .5, 1.6)]; [m.cyl((s*L/2, -1.8, 0), (s*L/2, 1.8, 0), .05, 'teak', 8) for s in (-1, 1)]; return m
def flagstaff(h=8.): m = Mesh(); m.tube([(0, 0, 0), (-.6, 0, h)], [.09, .04], 'teak', 10); m.lathe([(0, 0), (.08, .05), (0, .12)], 'gilt', (-.6, 0, h), 10); return m
def breakwater(w=17.):                                                 # plated V on the forecastle, its arms follow the sheer; angle bar on top, brackets abaft
    m = Mesh(); drop = lambda x: .054*x                                  # x negative: the deck falls away aft
    for s in (-1, 1):
        A_, B_ = np.array([0, 0.]), np.array([-4.5, s*w/2]); d = (B_-A_)/np.linalg.norm(B_-A_); n = np.array([-abs(d[1]), s*d[0]*1.]); n = n if n[0] < 0 else -n; P = lambda t, z, o=0.: (A_[0]+(B_-A_)[0]*t+n[0]*o-.12*z, (A_[1]+(B_-A_)[1]*t+n[1]*o), drop((B_-A_)[0]*t)+z); H = lambda t: 1.30-.25*t
        for o, f in ((0, s > 0), (.02, s < 0)): Q = [P(0, -.06, o), P(1, -.06, o), P(1, H(1), o), P(0, H(0), o)]; m.quads([Q[::-1] if f else Q], 'hull_white')
        m.tube([P(0, H(0), .01), P(1, H(1), .01)], .035, 'hull_white', 8); m.tube([P(1, -.05, .01), P(1, H(1), .01)], .03, 'hull_white', 8); m.tube([P(0, .02, .03), P(1, .02, .03)], .03, 'hull_white', 6)
        for t in np.linspace(.08, .95, 8): a, b, c = P(t, 0, .02), P(t, 0, .62), P(t, H(t)-.12, .02); m.quads([[a, b, c, c], [c, c, b, a]], 'hull_white'); m.tube([b, c], .018, 'hull_white', 6)
    return m
LIB = {n: (f, 0, 0, (0, 0), c) for n, f, c in (('funnel', funnel, 1), ('funnel_base', funnel_base, 0), ('boat', lambda: D6().lifeboat(), 1), ('boat_open', lambda: D6().lifeboat(cover=False), 1), ('cutter', lambda: D6().lifeboat(7.67, 2.18, .91), 1), ('cutter_open', lambda: D6().lifeboat(7.67, 2.18, .91, False), 1), ('collapsible', lambda: lifeboat(8.36, 2.44, .55), 1), ('davit', davit, 1), ('cowl', cowl, 1), ('cowl_big', lambda: cowl(.75, 3.4), 1), ('foremast', mast, 1), ('mainmast', lambda: mast(39, .38, .155, False), 1), ('bollard', bollard, 1), ('capstan', capstan, 1), ('anchor', anchor_center, 1), ('chain', chain, 1), ('prop_wing_p', lambda: propeller(3.58, 3, 1), 1), ('prop_wing_s', lambda: propeller(3.58, 3, -1), 1), ('prop_center', lambda: propeller(2.6, 4, 1), 1), ('rudder', rudder, 1), ('bossing', bossing, 1), ('bridge', bridge, 1), ('dome', dome, 1), ('dome_aft', lambda: dome(6.5, 6.2, 1.5, 1.32), 1), ('clock', clock, 1), ('skylight', skylight, 1), ('ventbox', deckhouse_vent, 1), ('docking_bridge', docking_bridge, 1), ('aerial', aerial, 0), ('flagstaff', flagstaff, 1), ('breakwater', breakwater, 1))}
if __name__ == '__main__':
    import pathlib, sys
    O = pathlib.Path(__file__).resolve().parent.parent/'build/mesh'; mats = set(); tot = 0
    for n, (f, *_, col) in LIB.items(): m = f(); mats |= set(m.mats); t = m.write(O/f'{n}.tmesh', nocoll=not col); tot += t; '-v' in sys.argv and print(n, t)
    print(len(LIB), 'exterior parts', tot, 'triangles', sorted(mats))
