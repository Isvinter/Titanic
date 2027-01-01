"""Furniture of the stair halls: console table, pier glass, newspaper stand, wall bracket with a vase, umbrella-and-stick stand of the public rooms, sand bin. Origin on the floor (or on the wall), back towards -x."""
import numpy as np
from meshlib import *
from props import rb
from details import Mesh
from cabinet import Joiner, slab_top, knob, grained, CORN, at, turned
from papers import sheet, aspect
PI = np.pi; lin = np.linspace; r_ = np.random.default_rng
def scroll(m, pts, r, mat, n=8): m.tube(pts, r, mat, n)
def console(w=1.12, wood='mahogany'):                                  # marble top on a frieze with one drawer, scrolled legs in front, panelled back, pot board
    J = Joiner(wood, 3); m = J.m; x0, x1 = -.19, .165; h = .84
    J.b((x0, -w/2+.03, .10), (x0+.016, w/2-.03, h-.03), 2)
    for s in (-1, 1): J.b((x0, s*(w/2-.045)-.025, 0), (x0+.045, s*(w/2-.045)+.025, h-.03), 2)
    J.b((x0, -w/2+.02, h-.155), (x1-.018, w/2-.02, h-.030), 1); J.drawer(-w*.24, w*.24, h-.145, h-.042, x1-.018, .014, 'knob')
    for s in (-1, 1): a, b = sorted((s*w*.26, s*(w/2-.035))); J.b((x1-.019, a, h-.140), (x1-.010, b, h-.047), 1, .003)
    J.mould([(0, h-.160), (.008, h-.157), (.008, h-.150), (.002, h-.146)], x0, x1-.018, -w/2+.02, w/2-.02)
    for s in (-1, 1):                                                  # legs: an S drawn out at the knee, curled at the foot
        t = lin(0, 1, 33); z = .075+(h-.235)*t; y = s*(w/2-.075); x = x1-.075+.050*np.sin(PI*(t-.5)*1.15)+.030*np.exp(-((t-.95)/.10)**2)
        for off in (-.016, .016): m.tube([(a, y+off, b) for a, b in zip(x, z)], .0215*(.62+.55*t+.20*np.exp(-((t-.03)/.05)**2)), wood, 12)
        v = lin(0, 2.1*PI, 25); m.tube([(x1-.095+.030*np.exp(-.17*a)*np.sin(a), y, h-.205+.030*np.exp(-.17*a)*np.cos(a)) for a in v], .010, wood, 8); rb(m, (x1-.135, y-.042, 0), (x1-.045, y+.042, .030), wood, .005)
    slab_top(m, x0+.02, x1-.03, -w/2+.03, w/2-.03, .030, .075, wood); slab_top(m, x0-.006, x1+.012, -w/2-.006, w/2+.006, h-.030, h, 'marble')
    m.col = [(x0, -w/2, 0, x1, w/2, h)]; return m
def pier_glass(w=.98, h=.92, wood='mahogany'):                         # bevelled glass in a moulded frame with a carved crest; hangs above a console
    m = Mesh(); f = .075; Y, Z = w/2, h
    prof = [(0, .004), (0, .030), (.010, .040), (.026, .040), (.040, .030), (.050, .032), (.060, .024), (f, .014), (f, .008)]   # (inwards, out of the wall)
    for a, b, c, d in (((-Y, 0), (Y, 0), (0, 1), 1), ((Y, 0), (Y, Z), (-1, 0), 1), ((Y, Z), (-Y, Z), (0, -1), 1), ((-Y, Z), (-Y, 0), (1, 0), 1)):
        t = norm(A([b[0]-a[0], b[1]-a[1]], float)); G = []
        for i, o in prof: p, q = A(a, float)+A(c)*i+t*i, A(b, float)+A(c)*i-t*i; G.append([(o, *p), (o, *q)])
        g = Mesh(); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(A(prof), axis=0).T))]); W = np.hypot(b[0]-a[0], b[1]-a[1]); g.grid(G, wood, U=[[(0, l), (W, l)] for l in L]); m.add(g)
        o = Mesh(); p, q = A(a, float), A(b, float); o.quads([[(.0, *p), (.0, *q), (.030, *q), (.030, *p)]], wood); m.add(o)
    i, j = f, f+.022; O, I = [[(.008 if k == i else .012, s*(Y-k), z) for s, z in ((-1, k), (1, k), (1, Z-k), (-1, Z-k))] for k in (i, j)]; m.quads([[O[k], O[(k+1) % 4], I[(k+1) % 4], I[k]] for k in range(4)], 'mirror'); m.quads([I], 'mirror')
    m.tube([(.0315, s*(Y-.052), z) for s, z in ((-1, .052), (1, .052), (1, Z-.052), (-1, Z-.052))], .0030, 'gilt', 6, closed=True)
    u = lin(-1, 1, 41); top = .110*np.exp(-(u/.28)**2)+.045*(1-u**2)**.5; lo = np.zeros(41)                                     # crest
    for x, fl in ((.026, False), (.002, True)): m.grid([[(x, v*.36, Z-.004) for v in u], [(x, v*.36, Z+b) for v, b in zip(u, top)]], wood, flip=fl)
    m.tube([(.014, v*.36, Z+b) for v, b in zip(u, top)], .0135, wood, 8)
    for s in (-1, 1): v = lin(0, 2.6*PI, 40); m.tube([(.030, s*(.145+.050*np.exp(-.16*a)*np.cos(a)), Z+.036+.026*np.exp(-.16*a)*np.sin(a)) for a in v], .0065*np.exp(-.05*v), wood, 7)
    for k in range(7): a = PI*(k+.5)/7; c, s = np.cos(a), np.sin(a); q = lin(0, 1, 9); m.tube([(.030+.008*np.sin(PI*b), .052*c*b, Z+.030+.085*s*b) for b in q], .0085*np.sin(PI*np.clip(q*.9+.1, 0, 1))+.0015, wood, 7)      # shell
    return m
def paper_stand(wood='mahogany'):                                      # canterbury: three spindled partitions, drawer, castors, the ship's papers standing in it
    J = Joiner(wood, 8); m = J.m; q = r_(4); w, d, h = .50, .34, .50
    for sx in (-1, 1):
        for sy in (-1, 1): x, y = sx*(d/2-.02), sy*(w/2-.02); m.lathe([(.012, .050), (.017, .060), (.015, .085), (.019, .095), (.019, .120)], wood, (x, y, 0), 16); m.lathe([(0, 0), (.010, .002), (.019, .012), (.019, .026), (.010, .036), (.009, .050), (0, .050)], 'brass', (x, y, 0), 14); J.b((x-.016, y-.016, .115), (x+.016, y+.016, .225)); m.lathe([(.016, .225), (.010, .235), (.0125, .30), (.0105, .40), (.013, .46), (.016, .468), (.016, .490), (.010, .497), (.013, .508), (.010, .522), (0, .526)], wood, (x, y, 0), 16)
    J.b((-d/2+.014, -w/2+.014, .125), (d/2-.022, w/2-.014, .215), 1); J.drawer(-w/2+.040, w/2-.040, .132, .208, d/2-.022, .012, 'knob'); J.b((-d/2+.008, -w/2+.008, .215), (d/2-.008, w/2-.008, .226), 1)
    for x in (-d/2+.02, -.05, .05, d/2-.02):
        J.b((x-.008, -w/2+.03, .462), (x+.008, w/2-.03, .480), 1, .004)
        for y in lin(-w/2+.075, w/2-.075, 6): m.lathe([(.0055, .226), (.0075, .30), (.0055, .36), (.0075, .42), (.0055, .462)], wood, (x, y, 0), 10)
    for x0 in (-.100, .0, .100):                                       # folded papers leaning in the slots
        for k in range(int(q.integers(2, 5))):
            hh = .40+.05*q.random(); ww = .27+.03*q.random(); y = q.uniform(-.06, .06); lean = q.uniform(-.06, .06); x = x0+(k-1.5)*.014; g = Mesh(); z = lin(0, 1, 7); v = lin(0, 1, 7)
            P = A([[(x+lean*c+.004*np.sin(5*b+k), y+ww*(b-.5), .228+hh*c) for b in v] for c in z]); g.grid(P, 'papers', U=A([[((1100*(.97-.94*b))/4096, (1500*(.5-.47*c+.0))/4096) for b in v] for c in z])); g.grid(P-[.004, 0, 0], 'paper', flip=True); g.tube(P[-1]-[.002, 0, 0], .0026, 'paper', 6); m.add(g)
    m.col = [(-d/2, -w/2, 0, d/2, w/2, .5)]; return m
def wall_bracket(wood='mahogany', sd=1):                               # little shelf on a carved bracket, a vase with a few stems on it
    J = Joiner(wood, sd); m = J.m; J.b((0, -.17, .0), (.20, .17, .020), 1, .006); J.mould([(0, -.022), (.010, -.016), (.014, -.006), (.006, 0)], .0, .185, -.155, .155); q = r_(sd); t = lin(0, 1, 21)
    for y in (-.055, 0, .055): m.tube([(.155*(1-a)**1.3+.008, y*(1-.55*a), -.024-.200*a**.85) for a in t], .016*(1-.55*t)+.002, wood, 10)
    J.b((0, -.085, -.24), (.012, .085, .0), 2, .004); m.lathe([(0, -.262), (.010, -.256), (.018, -.244), (.012, -.232), (0, -.228)], wood, (.016, 0, 0), 14)
    c = (.095, 0, .020); V = ('china', 'enamel_blue', 'porcelain')[sd % 3]; m.lathe([(0, 0), (.030, 0), (.033, .005), (.027, .014), (.046, .055), (.052, .090), (.040, .130), (.020, .158), (.018, .178), (.030, .196), (.027, .197), (.015, .178), (0, .170)], V, c, 28); m.tube([(c[0]+.0525*np.cos(a), .0525*np.sin(a), .020+.090) for a in lin(0, 2*PI, 33)], .0013, 'gilt', 5)
    for k in range(5):                                                 # dried grasses
        a = k*2.4+q.uniform(-.3, .3); R = q.uniform(.05, .11); H = q.uniform(.24, .36); P = [(c[0]+R*np.cos(a)*u**1.6*(.55 if np.cos(a) < 0 else 1), R*np.sin(a)*u**1.6, .195+H*u) for u in lin(0, 1, 11)]; m.tube(P, .0014, 'wicker', 5)
        for j in range(16): u = .62+.38*j/15; i = u*10; b = A(P[int(min(9, i))])+(A(P[min(10, int(i)+1)])-A(P[int(min(9, i))]))*(i-int(i)); e = j*2.4; L = .020*(1.15-u*.7); m.tube([b, b+A([L*np.cos(e), L*np.sin(e), .020])], [.0024, .0004], 'wicker', 4)
    return m
def sand_bin():                                                        # fire sand in a red box with sloping lid, scoop on its hook
    m = Mesh(); W = 'paint_red'; w, d = .62, .40; rb(m, (-d/2, -w/2, .05), (d/2, w/2, .52), W, .006); [rb(m, (-d/2+.02, s*(w/2-.10)-.035, 0), (d/2-.02, s*(w/2-.10)+.035, .05), W, .004) for s in (-1, 1)]
    P = A([(-d/2-.012, .575), (d/2+.016, .520), (d/2+.016, .538), (-d/2-.012, .593)]); y = w/2+.014; m.quads([[(P[3][0], -y, P[3][1]), (P[2][0], -y, P[2][1]), (P[2][0], y, P[2][1]), (P[3][0], y, P[3][1])], [(P[2][0], -y, P[2][1]), (P[1][0], -y, P[1][1]), (P[1][0], y, P[1][1]), (P[2][0], y, P[2][1])], [(P[1][0], -y, P[1][1]), (P[0][0], -y, P[0][1]), (P[0][0], y, P[0][1]), (P[1][0], y, P[1][1])]], W)
    for s in (-1, 1): e = [(a, s*y, b) for a, b in P]; m.quads([e[::s]], W); b = [(-d/2, s*w/2, .515), (d/2, s*w/2, .515), (d/2, s*w/2, .522), (-d/2, s*w/2, .577)]; m.quads([b[::s]], W); m.box((-d/2-.014, s*.19-.018, .585), (-d/2+.03, s*.19+.018, .5905), 'iron'); m.cyl((-d/2-.014, s*.19-.03, .584), (-d/2-.014, s*.19+.03, .584), .006, 'iron', 8)
    m.tube([(d/2, -.045, .44), (d/2+.030, -.040, .455), (d/2+.030, .040, .455), (d/2, .045, .44)], .006, 'iron', 8); m.cyl((d/2, .20, .40), (d/2+.030, .20, .405), .004, 'iron', 8); m.tube([(d/2+.016, .20, .400), (d/2+.014, .20, .24)], .009, 'oak', 8)
    u = lin(-1, 1, 11); m.grid([[(d/2+.006+.030*(1-v*v)*(.4+.6*k), .20+.055*v*(.75+.25*k), .24-.125*k) for v in u] for k in lin(0, 1, 5)], 'iron'); m.grid([[(d/2+.0075+.030*(1-v*v)*(.4+.6*k), .20+.055*v*(.75+.25*k), .24-.125*k) for v in u] for k in lin(0, 1, 5)], 'iron', flip=True)
    m.col = [(-d/2, -w/2, 0, d/2, w/2, .58)]; return m
LIB = dict(console=(console, 0, 0, (.38, 1.14), 1), pier_glass=(pier_glass, 0, 0, (.10, .98), 0), paper_stand=(paper_stand, 9, .03, (.34, .50), 1), wall_bracket=(wall_bracket, 0, 0, (.22, .34), 0), wall_bracket2=(lambda: wall_bracket('oak', 2), 0, 0, (.22, .34), 0), sand_bin=(sand_bin, 0, 0, (.44, .66), 1))
if __name__ == '__main__': __import__('props').write(LIB)
