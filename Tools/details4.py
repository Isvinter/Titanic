"""Fourth set of fittings: leaded windows and brackets of the public rooms, table silver, hats and other belongings of the passengers. Conventions and LIB as in props.py."""
import numpy as np
from meshlib import *
from props import rb, cushion, PI
from details import Mesh, slab, gear
from details3 import ring, X_
q_ = np.random.default_rng
def light(m, y0, y1, z0, z1, col, frame='trim_white', arch=False, x=.075, t=.035):  # one leaded light of the atlas column col, optionally with a round head
    c, r, n = (y0+y1)/2, (y1-y0)/2, 13; Y = np.linspace(y0, y1, n); top = lambda y, e=0.: z1 if not arch else z1-r+np.sqrt(max(0, (r+e)**2-(y-c)**2)); S = np.linspace(0, 1, 9)
    G = [[(x, y, z0+(top(y)-z0)*s) for y in Y] for s in S]; U = [[((col+.004+(y-y0)/(y1-y0)*.992)/4, 1-(p[2]-z0)/(z1-z0)) for y, p in zip(Y, g)] for g in G]; m.grid(G, 'glasswin', U=U)
    out = [(x+.004, y0, z0), (x+.004, y0, z1-r if arch else z1)]+([(x+.004, c-r*np.cos(a), z1-r+r*np.sin(a)) for a in np.linspace(0, PI, 17)[1:-1]] if arch else [])+[(x+.004, y1, z1-r if arch else z1), (x+.004, y1, z0)]; m.tube(out, t*.55, frame, 8, closed=True)
    if arch:                                                           # spandrels between the round head and the square case
        A_ = np.linspace(0, PI, 17); Q = [[(x+.012, c-r*np.cos(a), z1-r+r*np.sin(a)), (x+.012, c-r*np.cos(b), z1-r+r*np.sin(b)), (x+.012, c-r*np.cos(b), z1+.03), (x+.012, c-r*np.cos(a), z1+.03)] for a, b in zip(A_, A_[1:])]; m.quads([k[::e] for k in Q for e in (1, -1)], frame)
def window(w=1.8, h=1.62, n=2, cols=(0,), frame='trim_white', arch=True, head=True, deep=0.):  # deep: case reaching back to the lining of the ship's side
    m = Mesh(); e = .07; deep and m.box((-deep, -w/2-.02, -.02), (.02, w/2+.02, h+.05), frame); m.box((0, -w/2, 0), (.05, w/2, h), frame); k = (w-e)/n
    for s in (-1, 1): rb(m, (0, s*w/2-.05, 0), (.13, s*w/2+.05, h), frame, .012)
    for i in range(1, n): y = -w/2+e/2+i*k; rb(m, (0, y-.035, .04), (.115, y+.035, h), frame, .012)
    for i in range(n): y = -w/2+e/2+i*k; light(m, y+.045, y+k-.045, .09, h-.04, cols[i % len(cols)], frame, arch)
    rb(m, (0, -w/2-.09, -.03), (.17, w/2+.09, .035), frame, .012); rb(m, (0, -w/2-.06, h-.005), (.145, w/2+.06, h+.055), frame, .012); head and rb(m, (0, -w/2-.10, h+.05), (.19, w/2+.10, h+.10), frame, .015); return m
def scaled(g, *k): o = Mesh(); o.add(g, np.diag(k)); return o
def candelabrum():
    m = Mesh(); m.lathe([(0, 0), (.075, 0), (.078, .008), (.05, .022), (.016, .04), (.012, .09), (.022, .12), (.010, .15), (.012, .24), (.022, .26), (0, .27)], 'silver', n=22)
    for a in np.arange(4)*PI/2: c, s = np.cos(a), np.sin(a); m.tube([(0, 0, .22), (.05*c, .05*s, .20), (.10*c, .10*s, .215), (.115*c, .115*s, .26)], .005, 'silver', 7); m.lathe([(0, .255), (.022, .26), (.026, .272), (.010, .275), (.010, .36), (0, .363)], 'silver', (.115*c, .115*s, 0), 14); m.cyl((.115*c, .115*s, .275), (.115*c, .115*s, .37), .009, 'linen', 10)
    m.cyl((0, 0, .265), (0, 0, .40), .009, 'linen', 10); return m
def apple(m, c, r, mat): t = np.linspace(0, PI, 9); m.lathe([(r*np.sin(a)*(1+.12*np.cos(a)), -r*np.cos(a)*.92) for a in t], mat, c, 12); m.tube([(c[0], c[1], c[2]+r*.75), (c[0]+.004, c[1], c[2]+r*1.25)], .0015, 'wool_brown', 4)
def fruit_stand():
    m = Mesh(); m.lathe([(0, 0), (.07, 0), (.072, .008), (.02, .03), (.012, .08), (.02, .12), (.10, .135), (.155, .165), (.152, .172), (.09, .145), (0, .14)], 'silver', n=28); r = q_(7); P = [(.085*np.cos(a), .085*np.sin(a), .185) for a in np.arange(6)*PI/3]+[(.04*np.cos(a), .04*np.sin(a), .235) for a in (0.3, 2.4, 4.5)]
    for k, p in enumerate(P): apple(m, p, .036+.004*r.random(), ('paint_red', 'enamel_green', 'gold')[k % 3])
    for k in range(34): a = r.uniform(-.5, .5); t = r.uniform(0, 1); m.lathe([(.0115*np.sin(u), -.0115*np.cos(u)) for u in np.linspace(0, PI, 6)], 'velvet_green' if 0 else 'wool_navy', (.13+.03*t+.008*r.random(), .05*a, .19-.10*t+.01*r.random()), 8)
    return m
def cake_stand():
    m = Mesh(); [m.lathe([(0, z), (r, z), (r+.012, z+.012), (r+.008, z+.014), (r-.004, z+.006), (0, z+.006)], 'china', n=26) for z, r in ((.03, .125), (.17, .095))]; m.lathe([(0, 0), (.05, 0), (.03, .015), (.02, .03)], 'silver', n=18); m.cyl((0, 0, .03), (0, 0, .29), .005, 'silver', 8); ring(m, (0, 0, .305), .02, .0035, 'silver', 17, 'x'); r = q_(3)
    for z, R, n in ((.036, .085, 7), (.176, .055, 5)):
        for k, a in enumerate(np.arange(n)*2*PI/n): c = (R*np.cos(a), R*np.sin(a), z); mt = ('kraft', 'linen', 'velvet_red')[(k+n) % 3]; m.lathe([(0, 0), (.018, 0), (.024, .018), (.020, .030), (0, .034)], mt, c, 10); m.lathe([(.006*np.sin(u), .037-.006*np.cos(u)) for u in np.linspace(0, PI, 5)], 'paint_red', c, 6)
    return m
def cloche(): m = Mesh(); m.lathe([(0, 0), (.17, 0), (.20, .012), (.198, .017), (.165, .008), (0, .008)], 'silver', n=30); m.lathe([(.150, .010), (.156, .016), (.150, .05), (.118, .105), (.06, .135), (.012, .142), (.010, .155), (.017, .168), (0, .178)], 'silver', n=30); return scaled(m, .8, 1.15, 1)
def kodak():                                                           # folding camera, opened
    m = Mesh(); rb(m, (-.045, -.085, 0), (-.005, .085, .125), 'black', .008); m.box((-.005, -.055, .0), (.095, .055, .006), 'black')
    for i in range(6): x = -.005+.013*i; k = 1-.075*i; m.box((x, -.052*k, .062-.048*k), (x+.007, .052*k, .062+.048*k), 'leather_red'); m.box((x+.007, -.044*k, .062-.040*k), (x+.013, .044*k, .062+.040*k), 'black')
    rb(m, (.073, -.034, .020), (.082, .034, .104), 'brass', .003); g = Mesh(); g.lathe([(0, 0), (.020, 0), (.022, .012), (.015, .014), (.013, .008), (0, .006)], 'brass', n=18); m.add(g, X_, (.082, 0, .062)); m.disc((.0885, 0, .062), .012, 'glassy', 14, 1, 0); m.tube([(-.03, -.05, .125), (-.028, -.03, .142), (-.028, .03, .142), (-.03, .05, .125)], .005, 'leather_brown', 6); m.box((-.042, .035, .125), (-.018, .060, .137), 'steel'); return m
def gown(mat='velvet_green', trim='gilt'):                             # evening gown on a hanger, hook at the origin
    m = Mesh(); m.tube([(.0, 0, .0), (.035, 0, .02), (.05, 0, -.01), (.045, 0, -.05)], .003, 'steel', 6); m.tube([(.045, -.19, -.10), (.045, -.08, -.055), (.045, 0, -.045), (.045, .08, -.055), (.045, .19, -.10)], .008, 'oak', 8); Z = [(-.075, .17, .035), (-.13, .175, .05), (-.24, .145, .055), (-.38, .115, .05), (-.46, .12, .05), (-.62, .17, .055), (-.95, .20, .06), (-1.30, .24, .065), (-1.42, .26, .07)]; n = 48; G = []
    for z, w, d in Z: f = max(0, min(1, (-z-.4)/.8)); G.append([(.065+d*np.sin(a)*(1+.22*f*np.cos(9*a)), w*np.cos(a)*(1+.05*f*np.cos(9*a)), z) for a in np.linspace(0, 2*PI, n+1)])
    m.grid(G[::-1], mat, closed=True); m.lathe([(1, 0), (1, .035)], trim, n=36); L = m; o = Mesh(); o.grid([[(.065+.054*np.sin(a), .121*np.cos(a), z) for a in np.linspace(0, 2*PI, 33)] for z in (-.445, -.40)], trim, closed=True); m.P.pop(); m.N.pop(); m.U.pop(); m.M.pop(); m.add(o)
    [m.tube([(.05, s*.165, -.09), (.055, s*.225, -.17), (.06, s*.235, -.30)], [.035, .045, .04], mat, 10) for s in (-1, 1)]; [m.tube([(.115+.0*k, -.10+.02*k, -.12-.03*k), (.118, -.06+.02*k, -.14-.03*k)], .006, trim, 5) for k in range(6)]; return m
def parasol(): m = Mesh(); m.cyl((0, -.46, .03), (0, .46, .03), .007, 'oak', 8); g = Mesh(); a = np.linspace(0, 2*PI, 33); g.grid([[(r*(1+.25*np.cos(8*t))*np.cos(t), r*(1+.25*np.cos(8*t))*np.sin(t), z) for t in a] for z, r in ((-.02, .010), (.10, .030), (.42, .022), (.60, .008))], 'linen', closed=True); m.add(g, rotx(-PI/2), (0, -.30, .03)); m.tube([(0, .46, .03), (0, .52, .035), (.03, .545, .04), (.055, .52, .035)], .008, 'oak', 8); return m
def sewing():
    m = Mesh(); m.lathe([(0, 0), (.095, 0), (.115, .075), (.118, .080), (.110, .080), (.090, .010), (0, .010)], 'wicker', n=26); r = q_(9)
    for k, (x, y) in enumerate(((.035, .03), (-.04, .03), (0, -.045))): m.lathe([(.036*np.sin(u), .055-.036*np.cos(u)) for u in np.linspace(0, PI, 9)], ('blanket_red', 'wool_navy', 'wool_grey')[k], (x, y, 0), 14); [m.tube([(x+.037*np.cos(b)*np.cos(t), y+.037*np.cos(b)*np.sin(t+k), .055+.037*np.sin(t)*np.cos(b*.5)) for t in np.linspace(0, 2*PI, 11)], .0012, ('blanket_red', 'wool_navy', 'wool_grey')[k], 4) for b in (.2, .7, -.5)]
    [m.tube([(-.05, s*.02, .07), (.15, s*.05, .135)], .0025, 'steel', 6) for s in (-1, 1)]; cushion(m, (-.02, .0, .07), (.10, .13, .095), 'wool_grey', .012); return m
def chamber_pot(): m = Mesh(); m.lathe([(0, 0), (.07, 0), (.10, .03), (.115, .08), (.105, .12), (.125, .135), (.123, .140), (.098, .125), (.108, .08), (.09, .03), (0, .015)], 'china', n=28); m.lathe([(.1165, .076), (.1185, .080), (.1165, .084)], 'enamel_blue', n=28); m.tube([(-.10, 0, .115), (-.15, 0, .115), (-.155, 0, .07), (-.11, 0, .055)], .009, 'china', 8); return m
def cigar_box(): m = Mesh(); rb(m, (-.07, -.11, 0), (.07, .11, .045), 'mahogany', .003); g = Mesh(); g.box((0, -.11, 0), (.14, .11, .008), 'mahogany'); g.box((.01, -.10, -.001), (.13, .10, 0), 'paper'); m.add(g, roty(-1.9), (-.07, 0, .045)); m.box((-.064, -.104, .0445), (.064, .104, .0455), 'paper'); [m.cyl((-.055, y, .050), (.055, y, .050), .0075, 'wool_brown', 8) for y in np.arange(-.09, .10, .0165)]; return m
def cradle():
    m = Mesh()
    for y in (-.36, .36): t = np.linspace(-.9, .9, 11); m.tube([(.38*np.sin(a), y, .40-.38*np.cos(a)) for a in t], .017, 'oak', 8); slab(m, [(-.22, y-.012, .52), (.22, y-.012, .52), (.22, y+.012, .52), (-.22, y+.012, .52)], [(-.14, y-.012, .06), (.14, y-.012, .06), (.14, y+.012, .06), (-.14, y+.012, .06)], 'oak')
    [slab(m, [(s*.215-.01, -.36, .44), (s*.215+.01, -.36, .44), (s*.215+.01, .36, .44), (s*.215-.01, .36, .44)], [(s*.14-.01, -.36, .10), (s*.14+.01, -.36, .10), (s*.14+.01, .36, .10), (s*.14-.01, .36, .10)], 'oak') for s in (-1, 1)]; m.box((-.14, -.36, .09), (.14, .36, .11), 'oak'); cushion(m, (-.115, -.33, .11), (.115, .33, .24), 'linen', .02); cushion(m, (-.15, -.34, .22), (.15, .12, .32), 'blanket_red', .025); cushion(m, (-.11, .15, .23), (.11, .32, .30), 'linen', .03); return m
F = lambda f, *a, **k: (lambda: f(*a, **k))
LIB = dict(win_dining=(F(window, deep=.30), 0, 0, (.20, 2.05), 0), win_smoke=(F(window, 1.5, 1.42, 2, (1, 2), 'mahogany', False), 0, 0, (.20, 1.75), 0), win_smoke2=(F(window, 1.5, 1.42, 2, (2, 1), 'mahogany', False), 0, 0, (.20, 1.75), 0),
    win_lounge=(F(window, 2.1, 1.46, 3, (3,), 'oak', True), 0, 0, (.20, 2.35), 0), win_light=(F(window, 1.5, 1.42, 2, (3,), 'oak', True), 0, 0, (.20, 1.75), 0), win_lounge2=(F(window, 2.1, 1.46, 3, (3,), 'walnut', True, deep=.30), 0, 0, (.20, 2.35), 0), candelabrum=(candelabrum, 1.6, .0012, (.26, .26), 1), fruit_stand=(fruit_stand, 2.2, .003, (.34, .32), 1), cake_stand=(cake_stand, 1.4, .002, (.28, .28), 1), cloche=(cloche, 1.8, .003, (.33, .47), 1), kodak=(kodak, .9, .001, (.15, .18), 1), gown=(gown, 0, 0, (.15, .56), 0), gown2=(F(gown, 'curtain_red', 'linen'), 0, 0, (.15, .56), 0), gown3=(F(gown, 'wool_navy', 'silver'), 0, 0, (.15, .56), 0), parasol=(parasol, .4, .001, (.12, 1.05), 1), sewing=(sewing, .5, .002, (.30, .26), 1), chamber_pot=(chamber_pot, 1.3, .001, (.30, .26), 1),
    cigar_box=(cigar_box, .5, .0008, (.24, .24), 1), cradle=(cradle, 7, .02, (.62, .80), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    for n, (f, *r) in LIB.items(): P = f().arrays()[0]; V = P.reshape(-1, 3); print(f'{n:14s} {len(P):6d} tris lo {V.min(0).round(2)} hi {V.max(0).round(2)} foot {r[2]}', '' if np.isfinite(V).all() else 'NAN')
