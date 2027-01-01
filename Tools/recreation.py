"""Swimming bath, squash racquet court, climbing plants of the cafes. Conventions as in props.py."""
import numpy as np
from meshlib import *
from props import rb
from smalls import sl, UP, M1
from fittings import ringt, screw
from stores import board
from household import xl, yl, rod
import labels as LB
PI = np.pi; lin = np.linspace; r_ = np.random.default_rng; B, N, M = 'brass', 'nickel', 'marble'
def coping(m, P, prof, mat):                                            # moulding swept round a rectangle P = (x0, y0, x1, y1), profile (outwards, z)
    C = [(P[0], P[1], -1, -1), (P[2], P[1], 1, -1), (P[2], P[3], 1, 1), (P[0], P[3], -1, 1)]; R = [[(x+sx*o, y+sy*o, z) for x, y, sx, sy in C] for o, z in prof]
    for a, b in zip(R[:-1], R[1:]): m.quads([[a[k], a[(k+1) % 4], b[(k+1) % 4], b[k]] for k in range(4)], mat)
def pool(l=9.1, w=4.3, h=.95):                                          # tiled tank standing in the deck: blue tiles, white frieze, rounded marble coping, marble steps with brass rails outside, two steps within
    m = Mesh(); t = .28; X, Y = l/2, w/2; o = (-X-t, -Y-t, X+t, Y+t); i = (-X, -Y, X, Y); zf = .15
    coping(m, o, [(0, -.2), (0, .10), (.012, .112), (.012, .128), (0, .14)], M); coping(m, o, [(0, .14), (0, h-.215)], 'tile_blue'); coping(m, o, [(0, h-.215), (.006, h-.212), (.006, h-.075), (0, h-.072)], 'tile_white'); coping(m, o, [(0, h-.072), (.028, h-.066), (.040, h-.052), (.046, h-.034), (.042, h-.016), (.030, h-.004), (.015, h), (-.015, h)], M)
    a = .015; b = t-.015; coping(m, o, [(-a, h), (-b, h), (-b-.018, h-.004), (-b-.032, h-.014), (-b-.036, h-.030), (-b-.028, h-.046), (-t, h-.052)], M); coping(m, i, [(0, h-.052), (0, h-.20)], 'tile_white'); coping(m, i, [(0, h-.20), (0, zf)], 'tile_blue'); m.quad((-X, -Y, zf), (X, -Y, zf), (X, Y, zf), (-X, Y, zf), 'tile_white')
    for k in range(-3, 4): m.quad((-X+.9, k*.55-.03, zf+.002), (X-.5, k*.55-.03, zf+.002), (X-.5, k*.55+.03, zf+.002), (-X+.9, k*.55+.03, zf+.002), 'tile_blue')
    s = .30
    for k in range(4): x = -X-t-s*(4-k); z = .2225*(k+1); rb(m, (x+.02, -.68, -.2), (-X-t+.02, .68, z-.034), M, .004); rb(m, (x-.008, -.71, z-.036), (x+s+.02, .71, z), M, .012); [rb(m, (x+.02+.028*j, -.60, z-.001), (x+.034+.028*j, .60, z+.0015), 'steel_dark', .0006) for j in range(3)]
    for k, z in ((0, .68), (1, .42)): x = -X+s*(k+1); rb(m, (-X-.01, -.70, zf-.01), (x, .70, z-.034), 'tile_white', .004); rb(m, (-X-.01, -.72, z-.036), (x+.012, .72, z), M, .012)
    for sy in (-1, 1):                                                  # brass hand rails over the edge
        y = sy*.64; P = [(-X-t-1.13, y, .225), (-X-t-1.13, y, 1.02), (-X-t-1.02, y, 1.16), (-X-t-.10, y, 1.80), (-X-t+.10, y, 1.86), (-X+.02, y, 1.84), (-X+.55, y, 1.52), (-X+.68, y, 1.40), (-X+.70, y, 1.22), (-X+.70, y, zf)]
        from machines import bend; m.tube(A(bend(P, .14, 9)), .0165, B, 16); [sl(m, [(.045, 0), (.047, .006), (.030, .012), (.022, .022), (.020, .040)], B, (x, y, z), 24, 24) for x, z in ((-X-t-1.13, .2225), (-X+.70, zf))]; rod(m, (-X-t+.02, y, h), (-X-t+.02, y, 1.84), .0140, B, 14); sl(m, [(.040, 0), (.042, .006), (.026, .012), (.018, .022)], B, (-X-t+.02, y, h), 24, 20)
    for y in (-Y-t, Y+t):                                               # overflow gratings in the frieze, enamelled depth plates
        f = np.sign(y)
        for x in (-3., -1., 1., 3.): rb(m, (x-.11, min(y, y+f*.012), h-.185), (x+.11, max(y, y+f*.012), h-.105), B, .004); [rb(m, (x-.095+.022*j, min(y+f*.010, y+f*.0135), h-.172), (x-.083+.022*j, max(y+f*.010, y+f*.0135), h-.118), 'black', .0005) for j in range(9)]
    for x in (-2.2, 2.2): g = Mesh(); xl(g, [(.060, 0), (.062, .008), (.046, .016), (.030, .030), (.028, .070)], B, (0, 0, 0), 32, 30); g.tube([(.06, 0, 0), (.12, 0, 0), (.150, 0, -.012), (.165, 0, -.045)], [.028, .028, .029, .034], B, 20); m.add(g, rotz(PI/2*np.sign(x)), (x, -np.sign(x)*Y, h-.13))
    sl(m, [(.11, 0), (.11, .006), (.095, .010), (0, .010)], B, (X-.6, 0, zf), 40, 16); [m.disc((X-.6+.06*np.cos(a), .06*np.sin(a), zf+.0106), .012, 'black', 10) for a in np.arange(7)*2*PI/7]
    m.col = [(-X-t, -Y-t, -.2, -X, Y+t, h), (X, -Y-t, -.2, X+t, Y+t, h), (-X-t, -Y-t, -.2, X+t, -Y, h), (-X-t, Y, -.2, X+t, Y+t, h), (-X, -Y, -.2, X, Y, zf), *[(-X-t-s*(4-k), -.71, -.2, -X-t+.02, .71, .2225*(k+1)) for k in range(4)], (-X-.01, -.72, 0, -X+s, .72, .68), (-X-.01, -.72, 0, -X+2*s, .72, .42)]; return m
def courtlines(w=5.9, h=3.4):                                           # front wall of the squash racquet court: tell-tale of sheet iron, service line, out-of-court line, marks of the balls
    m = Mesh(); q = r_(4); rb(m, (0, -w/2, .004), (.030, w/2, .44), 'steel_grey', .003); [rb(m, (.028, y-.012, .01), (.033, y+.012, .435), 'steel_grey', .001) for y in lin(-w/2+.3, w/2-.3, 7)]; rb(m, (0, -w/2, .44), (.042, w/2, .492), 'paint_red', .006); [screw(m, (.030, y, z), UP, .005, 'steel') for y in lin(-w/2+.15, w/2-.15, 15) for z in (.04, .40)]
    [rb(m, (0, -w/2, z), (.0028, w/2, z+.05), 'paint_red', .0008) for z in (1.80, h)]
    for _ in range(150):
        y, z = q.normal(0, 1.25), .5+abs(q.normal(.55, .55)); r = q.uniform(.008, .020)
        if abs(y) < w/2-.05 and z < h-.1: a = lin(0, 2*PI, 11)[:-1]; e = q.uniform(.55, 1); th = q.uniform(0, PI); c, s = np.cos(th), np.sin(th); R = [(.0012, y+r*(np.cos(t)*c-e*np.sin(t)*s), z+r*(np.cos(t)*s+e*np.sin(t)*c)) for t in a]; m.tris([[(.0012, y, z), R[k], R[(k+1) % 10]] for k in range(10)], 'steel_grey')
    return m
def courtfloor(l=9.4, w=5.6):                                           # lines painted on the boards, short line, half court line and service boxes; a ball left lying
    m = Mesh(); L = lambda a, b: m.quad((a[0], a[1], .0015), (b[0], a[1], .0015), (b[0], b[1], .0015), (a[0], b[1], .0015), 'paint_red'); t = .05; x = -l*.1; L((x, -w/2), (x+t, w/2)); L((-l/2, -t/2), (x, t/2))
    for s in (-1, 1): y0, y1 = sorted((s*(w/2-1.6), s*w/2)); L((x-1.6, y0), (x-1.6+t, y1)); y = s*(w/2-1.6); L((x-1.6, y-t/2), (x, y+t/2))
    sl(m, [(.021*np.sin(u), .021-.021*np.cos(u)) for u in lin(0, PI, 15)], 'black', (1.9, -1.1, 0), 24, 24); return m
def ivyleaf(m, p, d, s, q):                                             # five-lobed leaf of size s from p along d, its face turned to +x
    d = norm(A(d, float)); n = norm(A([1., 0, 0])+A([0, q.normal(0, .35), q.normal(0, .35)])); n = norm(n-d*(n@d)); u = np.cross(n, d); O = A([(0, 0), (.16, -.10), (.34, -.06), (.52, .12), (.38, .24), (.34, .34), (.50, .58), (.30, .58), (.17, .66), (.0, 1.0)]); O = np.concatenate([O, (O*[-1, 1])[1:-1][::-1]])
    V = [A(p)+s*(u*a+d*(b+.12)+n*(-.55*a*a-.18*(b-.4)**2+.02*np.sin(9*b))) for a, b in O]; c = A(p)+s*(d*.45+n*.03); k = len(V); T = [[c, V[i], V[(i+1) % k]] for i in range(k)]; m.tris(T, 'leaf'); m.tris([[a, c_, b] for a, b, c_ in T], 'leaf'); m.tube([A(p), A(p)+s*d*.14], s*.022, 'leaf', 4)
def ivy(sd=1, w=1.1, h=2.15):                                           # creeper of the Cafe Parisien: white wooden flower box, stems trained up the trellis, leaves thinning out towards the top
    m = Mesh(); q = r_(sd); W = 'trim_white'; rb(m, (.01, -w/2, .05), (.235, w/2, .30), W, .006); rb(m, (0, -w/2-.015, .295), (.250, w/2+.015, .322), W, .005); rb(m, (.005, -w/2-.01, .03), (.245, w/2+.01, .065), W, .004); [rb(m, (.232, y, .085), (.240, y+w/4-.045, .275), W, .003) for y in lin(-w/2+.035, w/2-w/4+.010, 4)]; [rb(m, (x, y-.025, 0), (x+.05, y+.025, .04), W, .004) for x in (.015, .18) for y in (-w/2+.06, w/2-.06)]
    m.grid([[(x, y, .302+.006*np.sin(31*x+q.normal(0, .2))*np.cos(23*y)) for x in lin(.012, .233, 7)] for y in lin(-w/2+.01, w/2-.01, 30)], 'hide_dark')
    for k in range(7):
        y = -w/2+.10+(w-.2)*k/6+q.uniform(-.03, .03); p = A([.12, y, .29]); d = q.uniform(-.25, .25); top = h*q.uniform(.62, 1); P = [p]; i = 0
        while P[-1][2] < top and i < 90: i += 1; d = .86*d+q.normal(0, .22); d -= .6*max(0, abs(P[-1][1])-w/2+.05)*np.sign(P[-1][1]); st = .045; x = .12+(-.085)*min(1, i/9)+.012*np.sin(i*.9+k); P.append(A([x, np.clip(P[-1][1]+st*np.sin(d), -w/2-.03, w/2+.03), P[-1][2]+st*np.cos(d)*.96]))
        P = A(P); n = len(P); m.tube(P, [.0062*(1-.8*j/n)+.0008 for j in range(n)], 'hide_dark', 7)
        for j in range(3, n):
            t = P[j]-P[j-1]; f = j/n
            for _ in range(1+(q.random() < .75*(1-f*.5))+(q.random() < .45*(1-f))): a = q.choice([-1, 1])*q.uniform(.5, 1.7); dv = A([q.uniform(.15, .55), np.sin(a), np.cos(a)*.6-.35]); b = P[j]+A([q.uniform(.004, .03), 0, 0]); ivyleaf(m, b+norm(dv)*.02, dv, q.uniform(.045, .085)*(1.05-.45*f), q); m.tube([P[j], b+norm(dv)*.022], .0011, 'leaf', 4)
        if q.random() < .8:                                             # side shoot hanging free
            j = int(n*q.uniform(.45, .85)); e = [P[j]+A([.02+.05*np.sin(PI*u*.8), q.choice([-1, 1])*.10*u, .06*u-.34*u*u]) for u in lin(0, 1, 9)]; m.tube(e, [.0022-.0015*u for u in lin(0, 1, 9)], 'leaf', 5); [ivyleaf(m, c, A([.4, q.uniform(-1, 1), -.6]), q.uniform(.035, .060), q) for c in e[1:] for _ in (0, 1)]
    m.col = [(0, -w/2-.015, 0, .25, w/2+.015, .33)]; return m
F = lambda f, *a, **k: (lambda: f(*a, **k))
LIB = dict(pool=(pool, 0, 0, (11.4, 5.0), 1), courtlines=(courtlines, 0, 0, (.05, 5.7), 0), courtfloor=(courtfloor, 0, 0, (9.4, 5.7), 0), ivy=(F(ivy, 1), 0, 0, (.30, 1.16), 1), ivy2=(F(ivy, 2, .9), 0, 0, (.30, .96), 1), ivy3=(F(ivy, 3, 1.1, 2.0), 0, 0, (.30, 1.16), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    import time
    for k, v in LIB.items(): t = time.time(); m = v[0](); T = m.arrays()[0]; assert np.isfinite(T).all(), k; print(f'{k:15s}{len(T):7d} tris lo {T.reshape(-1, 3).min(0).round(3)} hi {T.reshape(-1, 3).max(0).round(3)} foot {v[3]} {time.time()-t:.1f} s')
