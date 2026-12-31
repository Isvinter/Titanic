"""Fittings and furniture. Every function returns a Mesh: origin on the floor, back towards -x, front +x, width along y. Metres."""
import numpy as np
from meshlib import *
PI = np.pi
def rb(m, lo, hi, mat, r=.012):                                        # chamfered box: catches highlights on its edges
    lo, hi = A(lo, float), A(hi, float); r = min(r, *(hi-lo)*.45); c, h = (lo+hi)/2, (hi-lo)/2; T, Q = [], []
    for ax in range(3):
        u, v = (ax+1) % 3, (ax+2) % 3
        for s in (-1, 1):
            f = [];
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))[::s]: p = c.copy(); p[ax] += s*h[ax]; p[u] += a*(h[u]-r); p[v] += b*(h[v]-r); f.append(p)
            Q.append(f)
        for s in (-1, 1):
            for t in (-1, 1):
                q = []
                for k, (e, w) in enumerate(((0, -1), (0, 1), (1, 1), (1, -1))): p = c.copy(); p[ax] += w*(h[ax]-r); p[u] += s*(h[u]-(r if e else 0)); p[v] += t*(h[v]-(0 if e else r)); q.append(p)
                n = np.cross(q[1]-q[0], q[2]-q[0]); d = np.zeros(3); d[u], d[v] = s, t; Q.append(q if n@d > 0 else q[::-1])
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                S = A([sx, sy, sz]); t = [c+S*(h-r*(1-np.eye(3)[k])) for k in range(3)]; n = np.cross(t[1]-t[0], t[2]-t[0]); T.append(t if n@S > 0 else t[::-1])
    m.quads(Q, mat); m.tris(T, mat); return m
def cushion(m, lo, hi, mat, puff=.03, n=8):                            # pillow-like block
    lo, hi = A(lo, float), A(hi, float); c, h = (lo+hi)/2, (hi-lo)/2; a = np.linspace(-PI/2, PI/2, n); b = np.linspace(0, 2*PI, 4*n+1); p = lambda v, e: np.sign(v)*abs(v)**e
    G = [[(c[0]+h[0]*p(np.cos(t), .35)*p(np.cos(u), .35), c[1]+h[1]*p(np.cos(t), .35)*p(np.sin(u), .35), c[2]+h[2]*p(np.sin(t), .6)) for u in b] for t in a]; return m.grid(G, mat, closed=True)
def legs(m, w, d, h, r, mat, inset=.04, turned=True):
    for x in (-d/2+inset, d/2-inset):
        for y in (-w/2+inset, w/2-inset):
            if turned: __import__('cabinet').turned(m, x, y, h, r, mat, 14)
            else: m.box((x-r, y-r, 0), (x+r, y+r, h), mat)
def wicker_chair():
    m = Mesh(); a = np.linspace(PI*.5-.2, PI*1.5+.2, 21); r = .33; G = [[(r*f*np.cos(t)*.95, r*f*np.sin(t), z) for t in a] for f, z in ((.85, .02), (1, .4), (1.02, .62))]; G.append([(r*1.06*np.cos(t)*.95, r*1.06*np.sin(t), .64+.32*max(0, -np.cos(t))**1.5) for t in a])
    m.grid(G, 'wicker', flip=True); m.grid(np.array(G)*[.95, .95, 1], 'wicker'); m.disc((0, 0, .4), .32, 'wicker'); m.disc((0, 0, .36), .32, 'wicker', up=-1); cushion(m, (-.24, -.25, .39), (.25, .25, .47), 'linen'); m.tube(A(G[3]), .02, 'wicker', 6); m.tube([(.0+.3*np.cos(t), .3*np.sin(t), .02) for t in np.linspace(0, 2*PI, 25)], .018, 'wicker', 6, closed=True); 
    for t in (-.5, .5): m.tube([(.29*np.cos(t), .31*np.sin(t), .0), (.29*np.cos(t), .31*np.sin(t), .4)], .018, 'wicker', 6)
    return m
def table(l=1.6, w=.8, h=.74, top='oak', cloth=False, turned=True):
    m = Mesh(); legs(m, w, l, h-.05, .035, top, .07, turned); rb(m, (-l/2+.05, -w/2+.05, h-.12), (l/2-.05, w/2-.05, h-.03), top); rb(m, (-l/2, -w/2, h-.032), (l/2, w/2, h), top)
    if cloth:
        rb(m, (-l/2-.004, -w/2-.004, h), (l/2+.004, w/2+.004, h+.004), 'linen', .002)
        for s in (-1, 1): m.box((-l/2-.006, min(s*(w/2+.004), s*(w/2+.01)), h-.28), (l/2+.006, max(s*(w/2+.004), s*(w/2+.01)), h), 'linen'); m.box((min(s*(l/2+.004), s*(l/2+.01)), -w/2, h-.28), (max(s*(l/2+.004), s*(l/2+.01)), w/2, h), 'linen')
    return m
def place_setting(m, x, y, z, f):                                      # f: direction towards the diner (+1/-1 in y)
    for d, w in ((-.16, .012), (.16, .009), (.185, .010)): m.box((x+d-w/2, y-.09, z), (x+d+w/2, y+.10, z+.004), 'steel')
def dining_table(l=1.9, w=.95):
    m = table(l, w, .74, 'oak', True)
    for x in np.linspace(-l/2+.35, l/2-.35, 3 if l > 1.8 else 2):
        for s in (-1, 1): place_setting(m, x, s*(w/2-.17), .745, s)
    return m
def bed_brass(w=1.0, l=2.0, made=True, bl='blanket', quilt=None, sd=1):
    from bedding import bedding
    m = Mesh(); H = 1.25
    for x, h in ((-l/2, H), (l/2, .9)):
        for y in (-w/2, w/2): m.cyl((x, y, 0), (x, y, h), .024, 'brass', 12); m.lathe([(0, 0), (.035, .02), (.04, .045), (.02, .08), (0, .085)], 'brass', (x, y, h), 12)
        m.cyl((x, -w/2, h-.05), (x, w/2, h-.05), .018, 'brass', 10); m.cyl((x, -w/2, .42), (x, w/2, .42), .016, 'brass', 10)
        for y in np.linspace(-w/2, w/2, 8)[1:-1]: m.cyl((x, y, .42), (x, y, h-.05), .009, 'brass', 8, caps=False)
    for y in (-w/2, w/2): m.box((-l/2, y-.012, .3), (l/2, y+.012, .38), 'iron')
    m.box((-l/2+.02, -w/2+.015, .33), (l/2-.02, w/2-.015, .36), 'iron'); bedding(m, -l/2+.03, l/2-.035, -w/2+.035, w/2-.035, .36, .20, bl, made, (.24, .24), .0, quilt, sd); m.col = [(-l/2-.03, -w/2-.03, 0, l/2+.03, w/2+.03, .58), (-l/2-.03, -w/2-.03, .58, -l/2+.03, w/2+.03, H), (l/2-.03, -w/2-.03, .58, l/2+.03, w/2+.03, .9)]; return m
def berth(mat='mahogany', up=True, w=.76, l=1.92, made=(True, True), sd=1):                     # box berth, one or two high
    from bedding import bedding
    m = Mesh()
    for i_, z in enumerate((.32, 1.35) if up else (.40,)):
        rb(m, (-l/2, -w/2, z-.06), (l/2, w/2, z), mat); rb(m, (-l/2, w/2-.025, z), (l/2, w/2, z+.17), mat); bedding(m, -l/2+.02, l/2-.02, -w/2+.012, w/2-.03, z, .15, 'blanket' if i_ == 0 else 'blanket_red' if sd % 3 == 0 else 'blanket', made[i_], sd=sd*3+i_)
    if not up: rb(m, (-l/2, -w/2, .05), (l/2, w/2-.01, .36), mat)
    for x in (-l/2, l/2):
        for y in (-w/2+.02, w/2-.02): m.box((x-.025, y-.02, 0), (x+.025, y+.02, 1.75 if up else .75), mat)
        rb(m, (x-.015, -w/2, .25), (x+.015, w/2, .75 if not up else .62), mat); up and rb(m, (x-.015, -w/2, 1.25), (x+.015, w/2, 1.68), mat)
    return m
def bunk_iron(w=.7, l=1.88, made=(True, True), sd=1):                                           # third-class / crew two-tier iron berth
    from bedding import bedding
    m = Mesh()
    for x in (-l/2, l/2):
        for y in (-w/2, w/2): m.cyl((x, y, 0), (x, y, 1.72), .018, 'paint_white', 8)
        for z in (.35, .75, 1.25, 1.66): m.cyl((x, -w/2, z), (x, w/2, z), .012, 'paint_white', 8, caps=False)
    for z in (.36, 1.26):
        for y in (-w/2, w/2): m.box((-l/2, y-.004, z-.03), (l/2, y+.004, z+.03), 'paint_white')
        m.box((-l/2, -w/2+.004, z-.012), (l/2, w/2-.004, z), 'iron'); k = int(z > 1); bedding(m, -l/2+.02, l/2-.02, -w/2+.02, w/2-.02, z, .10, 'blanket_red' if (k+sd) % 2 else 'wool_grey', made[k], (0, .13), sd=sd*5+k, under='canvas', clear=.024)
    return m
def bookcase(w=1.4, h=2.1, wood='mahogany', sd=5):                    # cupboard below, glazed bookshelves above with a brass lattice of glazing bars, pediment
    from library import row
    m = Mesh(); q = np.random.default_rng(sd); rb(m, (-.21, -w/2-.012, 0), (.205, w/2+.012, .09), wood, .008); rb(m, (-.2, -w/2, .09), (.18, w/2, .76), wood); rb(m, (-.21, -w/2-.02, .76), (.215, w/2+.02, .80), wood, .012); rb(m, (-.2, -w/2, .8), (-.18, w/2, h), wood)
    for s in (-1, 1):
        y0, y1 = sorted((s*.012, s*(w/2-.03))); rb(m, (.18, y0, .12), (.196, y1, .73), wood, .004); rb(m, (.196, y0+.07, .19), (.203, y1-.07, .66), wood, .006); m.cyl((.196, s*.045, .43), (.222, s*.045, .43), .010, 'brass', 10)
    for y in (-w/2+.015, 0, w/2-.015): m.box((-.18, y-.015, .8), (.16, y+.015, h-.05), wood)
    rb(m, (-.21, -w/2-.03, h-.07), (.20, w/2+.03, h-.03), wood, .01); rb(m, (-.22, -w/2-.05, h-.03), (.225, w/2+.05, h+.02), wood, .014); m.tube([(.20, y, h+.02+.10*(1-abs(y)/(w/2+.03))**1.5) for y in np.linspace(-w/2-.03, w/2+.03, 21)], .016, wood, 8); m.quads([[(.195, y0, h+.01), (.195, y1, h+.01), (.195, y1, h+.02+.10*(1-abs(y1)/(w/2+.03))**1.5), (.195, y0, h+.02+.10*(1-abs(y0)/(w/2+.03))**1.5)] for y0, y1 in zip(np.linspace(-w/2-.03, w/2+.03, 21)[:-1], np.linspace(-w/2-.03, w/2+.03, 21)[1:])], wood)
    for z in np.arange(.8, h-.2, .3):
        m.box((-.18, -w/2, z), (.14, w/2, z+.02), wood); m.box((.14, -w/2+.03, z+.002), (.143, w/2-.03, z+.018), 'gilt')
        for y0, y1 in ((-w/2+.034, -.019), (.019, w/2-.034)): row(m, y0, y1, z+.02, .085, q)
    return m
def column(h=2.6, mat='panel_white', r=.13):
    m = Mesh(); m.lathe([(0, 0), (r*1.5, 0), (r*1.5, .12), (r*1.25, .15), (r*1.1, .2), (r, .24), (r*.92, h-.3), (r*1.05, h-.28), (r*.95, h-.24), (r*1.3, h-.1), (r*1.6, h-.08), (r*1.6, h)], mat, n=24); m.lathe([(r*1.0, 0), (r*1.12, .02), (r*1.0, .04)], 'gilt', (0, 0, h-.27), 24); return m
def pillar(h=2.3): m = Mesh(); m.cyl((0, 0, 0), (0, 0, h), .07, 'steel_white', 14); m.lathe([(.13, 0), (.13, .02), (.07, .06)], 'steel_white', n=14); m.lathe([(.07, -.06), (.13, -.02), (.13, 0)], 'steel_white', (0, 0, h), 14); return m
def suitcase():
    m = Mesh(); rb(m, (-.10, -.32, 0), (.10, .32, .42), 'leather_red', .02)
    for y in (-.18, .18): m.box((-.103, y-.02, -.002), (.103, y+.02, .422), 'walnut')
    m.tube([(0, -.08, .42), (0, -.07, .46), (0, .07, .46), (0, .08, .42)], .011, 'walnut', 8); return m
def trunk():
    m = Mesh(); rb(m, (-.27, -.48, 0), (.27, .48, .56), 'canvas', .015)
    for y in (-.47, -.16, .16, .47): m.box((-.278, y-.025, -.004), (.278, y+.025, .566), 'oak')
    for x in (-.27, .27):
        for z in (0, .56): m.box((x-.018, -.49, z-.014), (x+.018, .49, z+.014), 'brass')
    m.box((.272, -.05, .33), (.29, .05, .44), 'brass'); return m
def crate(s=.8):
    m = Mesh(); h = s*.8; m.box((-s/2+.02, -s/2+.02, .02), (s/2-.02, s/2-.02, h-.02), 'pine')
    for z in np.linspace(.06, h-.06, 5):
        for sg in (-1, 1): m.box((-s/2, min(sg*s/2, sg*(s/2-.02)), z-.055), (s/2, max(sg*s/2, sg*(s/2-.02)), z+.055), 'pine'); m.box((min(sg*s/2, sg*(s/2-.02)), -s/2, z-.055), (max(sg*s/2, sg*(s/2-.02)), s/2, z+.055), 'pine')
    for x in (-s/2+.05, s/2-.05):
        for y in (-s/2-.012, s/2+.012): m.box((x-.05, y-.012, 0), (x+.05, y+.012, h), 'pine')
    for x in np.linspace(-s/2+.07, s/2-.07, 5): m.box((x-.055, -s/2-.02, h-.02), (x+.055, s/2+.02, h), 'pine')
    return m
def barrel():
    m = Mesh(); m.lathe([(0, .03), (.24, .03), (.245, 0), (.26, 0), (.32, .25), (.335, .43), (.32, .61), (.26, .86), (.245, .86), (.24, .83), (0, .83)], 'oak', n=24)
    for z, r in ((.06, .276), (.24, .322), (.62, .322), (.8, .276)): m.lathe([(r-.004, -.022), (r+.004, -.02), (r+.004, .02), (r-.004, .022)], 'iron', (0, 0, z), 24)
    return m
def sack(mat='canvas', sd=1, lying=False):                             # full mail or flour sack, tied at the neck, sagging a little
    m = Mesh(); r = np.random.default_rng(sd); a = np.linspace(0, 2*PI, 41); f1, f2, f3 = r.uniform(0, 6.3, 3); prof = ((0, .012), (.15, .0), (.235, .02), (.275, .10), (.285, .22), (.275, .36), (.262, .48), (.225, .59), (.15, .67), (.075, .715), (.040, .735), (.048, .76), (.085, .80), (.105, .84), (.07, .835), (0, .80)); G = []
    for q, z in prof:
        u = z/.84; neck = np.clip((u-.62)/.2, 0, 1); w = 1+.045*(1-neck)*(np.sin(2*a+f1+3*u)+.6*np.sin(3*a+f2-4*u))+.10*neck*np.sin(11*a+f3)*(q > .03)+.018*np.sin(7*a+9*u+f2); sag = .045*np.sin(PI*min(u, 1))*(1-neck*.5)
        G.append([(q*w_*np.cos(t)+sag+.05*neck, q*.86*w_*np.sin(t), z*(1-.02*np.cos(t-f1))) for t, w_ in zip(a, w)])
    m.grid(G, mat, closed=True); m.tube([(.05+sag_+.046*np.cos(t), .042*np.sin(t), .733) for sag_ in (.02,) for t in np.linspace(0, 2*PI, 13)[:-1]], .008, 'rope', 6, closed=True)
    if lying: o = Mesh(); o.add(m, roty(PI/2*.94), (-.4, 0, .245)); return o
    return m
def vest():
    m = Mesh()
    for s in (-1, 1):
        for y in (-.15, 0, .15): cushion(m, (min(s*.12, s*.2), y-.07, 0), (max(s*.12, s*.2), y+.07, .28), 'canvas', n=6); cushion(m, (min(s*.12, s*.2), y-.07, .27), (max(s*.12, s*.2), y+.07, .5), 'canvas', n=6)
    for y in (-.17, .17): m.box((-.18, y-.03, .49), (.18, y+.03, .51), 'canvas')
    m.box((-.215, -.22, .2), (.215, .22, .23), 'linen', '+x-x') ; return m
def range_(w=2.6):                                                     # coal range of the galley
    m = Mesh(); rb(m, (-.6, -w/2, .08), (.6, w/2, .84), 'iron'); rb(m, (-.64, -w/2-.03, .84), (.64, w/2+.03, .88), 'steel'); n = round(w/.65)
    for i in range(n):
        for s in (-1, 1): a = -w/2+w*(i+.5)/n; rb(m, (min(s*.6, s*.625), a-.25, .2), (max(s*.6, s*.625), a+.25, .72), 'iron', .01); m.cyl((s*.66, a-.17, .66), (s*.66, a+.17, .66), .012, 'steel', 8); m.lathe([(0, .0), (.15, 0), (.15, .008), (0, .01)], 'iron', (s*.3, a, .88), 20)
        if i % 2 == 0: m.lathe([(0, 0), (.15, 0), (.155, .24), (.165, .245), (.15, .25), (.14, .02), (0, .02)], 'copper', (.28, -w/2+w*(i+.5)/n, .89), 20)
    m.tube([(-.62, -w/2, 1.0), (-.62, w/2, 1.0)], .016, 'brass', 8); m.tube([(.68, -w/2, .95), (.68, w/2, .95)], .016, 'brass', 8); return m
def tin(m, x, y, z, r, h, mat, band): m.lathe([(0, 0), (r, 0), (r*1.03, .004), (r, .008), (r, h*.16)], mat, (x, y, z), 14); m.lathe([(r*1.004, h*.16), (r*1.004, h*.84)], band, (x, y, z), 14); m.lathe([(r, h*.84), (r, h-.006), (r*1.03, h-.003), (r*.97, h), (r*.94, h-.006), (0, h-.006)], mat, (x, y, z), 14)
def shelf(w=1.6, goods=True, sd=0):
    from library import flask, KINDS; import labels as LB
    m = Mesh(); q = np.random.default_rng(int(w*100)+sd); [m.box((-.2, y-.02, 0), (.2, y+.02, 2.0), 'pine') for y in (-w/2, w/2)]; C = ('blanket_red', 'wool_green', 'paper', 'wool_navy', 'gold', 'canvas')
    for z in (.1, .55, 1.0, 1.45, 1.9):
        m.box((-.2, -w/2, z), (.2, w/2, z+.025), 'pine'); y = -w/2+.06; z += .025
        while goods and y < w/2-.16 and z < 1.8:                       # groups of the same ware side by side
            k = q.integers(6); room = w/2-.05-y; b = C[q.integers(6)]
            if k == 0:                                                 # tins, stacked
                r, h = q.uniform(.035, .055), q.uniform(.09, .14); n = max(1, min(int(room/(2*r+.006)), q.integers(2, 6)))
                for i in range(n):
                    for x in (-.08, .06): [tin(m, x+q.uniform(-.008, .008), y+r+i*(2*r+.006), z+e*h, r, h, 'steel', b) for e in range(q.integers(1, 3))]
                y += n*(2*r+.006)+.03
            elif k == 1:                                               # bottles
                n = max(1, min(int(room/.09), q.integers(3, 8))); bt = flask(KINDS[q.integers(8)], 12)
                for i in range(n):
                    for x in (-.10, 0, .10): q.random() < .85 and m.add(bt, rotz(q.uniform(-.5, .5)), (x, y+.045+i*.09, z))
                y += n*.09+.03
            elif k == 2:                                               # flour and sugar bags
                n = max(1, min(int(room/.17), q.integers(1, 4))); c = ('canvas', 'linen', 'paper')[q.integers(3)]
                for i in range(n): p = y+.085+i*.165; cushion(m, (-.12, p-.078, z), (.11, p+.078, z+q.uniform(.2, .28)), c, n=8)
                y += n*.165+.03
            elif k == 3:                                               # small wooden boxes with battens and a stencilled mark
                t = min(room, q.uniform(.22, .36)); hh = q.uniform(.16, .3); m.box((-.15, y, z), (.14, y+t, z+hh), 'pine'); [m.box((.14, y+e, z), (.15, y+e+.035, z+hh), 'pine') for e in (.01, t-.045)]; LB.stick(m, (.140, y+t/2, z+hh*.5), (1, 0, 0), min(t-.09, hh*1.5), ('tea', 'coffee', 'sugar', 'rice', 'wine', 'fragile', 'number', 'titanic')[q.integers(8)]); y += t+.03
            elif k == 4:                                               # stoneware jars with cloth covers
                r = q.uniform(.055, .085); n = max(1, min(int(room/(2*r+.012)), q.integers(1, 4))); c = ('china', 'walnut')[q.integers(2)]
                for i in range(n): p = (q.uniform(-.05, .03), y+r+i*(2*r+.012), z); h = r*2.5; m.lathe([(0, 0), (r*.9, 0), (r, h*.1), (r, h*.72), (r*.72, h*.88), (r*.72, h*.95)], c, p, 18); m.lathe([(r*.86, h*.86), (r*.78, h*.93), (r*.74, h), (0, h*1.03)], 'linen', p, 18)
                y += n*(2*r+.012)+.03
            else:                                                      # paper parcels tied with string
                t = min(room, q.uniform(.18, .30)); hh = q.uniform(.10, .2); rb(m, (-.14, y, z), (.13, y+t, z+hh), 'kraft', .012); m.box((-.142, y+t/2-.004, z), (.132, y+t/2+.004, z+hh+.002), 'rope'); m.box((-.008, y-.002, z), (0, y+t+.002, z+hh+.002), 'rope'); q.random() < .5 and rb(m, (-.12, y+.02, z+hh), (.11, y+t-.03, z+hh+.09), 'kraft', .012); y += t+.03
    return m
def bucket(): m = Mesh(); m.lathe([(0, .01), (.1, 0), (.14, .27), (.146, .275), (.134, .27), (.095, .02), (0, .02)], 'iron', n=20); m.tube([(.14*np.cos(t), 0, .27+.16*np.sin(t)) for t in np.linspace(0, PI, 12)], .004, 'iron', 6); return m
def shovel(): m = Mesh(); m.tube([(0, -.65, .03), (0, .35, .03)], .017, 'oak', 8); m.tube([(-.07, -.65, .03), (.07, -.65, .03)], .015, 'oak', 8); rb(m, (-.14, .35, .01), (.14, .72, .02), 'steel', .004); return m
def barrow():
    m = Mesh(); P = [(-.3, -.28, .35), (.45, -.22, .35), (.45, .22, .35), (-.3, .28, .35)]; T = [(-.5, -.38, .75), (.7, -.34, .75), (.7, .34, .75), (-.5, .38, .75)]
    for a, b, c, d in ((P[0], P[1], P[2], P[3]), *[(T[i], T[(i+1) % 4], P[(i+1) % 4], P[i]) for i in range(4)]): m.quad(a, b, c, d, 'iron'); m.quad(d, c, b, a, 'iron')
    for y in (-.25, .25): m.tube([(-1.15, y, .62), (-.4, y, .36), (.62, y*.4, .2)], .02, 'iron', 8); m.tube([(-.35, y, .36), (-.4, y, 0)], .02, 'iron', 8)
    m.cyl((.62, -.03, .2), (.62, .03, .2), .2, 'iron', 24); return m
def lump(sd=1, s=.1):
    q = np.random.default_rng(sd); P = q.normal(size=(14, 3)); P = P/np.linalg.norm(P, axis=1, keepdims=True)*q.uniform(.7, 1, (14, 1))*[1, .8, .7]*s; from scipy.spatial import ConvexHull; h = ConvexHull(P); m = Mesh(); z0 = P[:, 2].min(); T = P[h.simplices]; n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); f = (n*T.mean(1)).sum(1) < 0; T[f] = T[f][:, ::-1]; m.tris(T-[0, 0, z0], 'coal'); return m
def pile(w=2., d=1.2, h=.8, sd=2):
    q = np.random.default_rng(sd); n = 60; x, y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); r = np.clip(1-np.hypot(x, y), 0, 1); from scipy.ndimage import gaussian_filter as gf; z = h*(r**.8)+gf(q.random((n, n)), 1.1)*.35*np.clip(r*5, 0, 1)-.08; m = Mesh(); P = np.stack([x*d, y*w/2, z], -1); Q = np.stack([P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]], 2).reshape(-1, 4, 3); m.quads(Q, 'coal'); return m
def gymbike():
    m = Mesh(); rb(m, (-.6, -.25, 0), (.6, .25, .08), 'iron'); a = np.linspace(0, 2*PI, 33); m.tube([(.35+.3*np.cos(t), 0, .42+.3*np.sin(t)) for t in a], .018, 'steel', 8, closed=True); m.tube([(-.25, 0, .08), (-.2, 0, .85)], .025, 'iron', 8); m.tube([(.35, 0, .42), (-.05, 0, .35), (.25, 0, 1.0)], .022, 'iron', 8); cushion(m, (-.34, -.11, .84), (-.04, .11, .93), 'leather_red'); m.tube([(.15, -.25, 1.05), (.25, 0, 1.0), (.15, .25, 1.05)], .016, 'steel', 8); m.tube([(-.05, -.15, .2), (-.05, 0, .35), (-.05, .15, .5)], .014, 'steel', 8); return m
def gymhorse(): m = Mesh(); rb(m, (-.5, -.3, 0), (.5, .3, .1), 'iron'); m.cyl((0, 0, .1), (0, 0, .75), .07, 'steel', 12); cushion(m, (-.45, -.2, .72), (.45, .2, 1.08), 'hide_dark'); m.tube([(.3, -.2, 1.02), (.36, 0, 1.3), (.3, .2, 1.02)], .016, 'steel', 8); return m
def rower(): m = Mesh(); [rb(m, (-1.1, y-.03, .08), (1.1, y+.03, .14), 'oak') for y in (-.18, .18)]; rb(m, (-.2, -.2, .2), (.15, .2, .28), 'hide_dark'); [m.tube([(.4, s*.35, .3), (-.3, s*.6, .55), (-.5, s*.2, .6)], .018, 'oak', 8) for s in (-1, 1)]; rb(m, (.8, -.25, 0), (1.1, .25, .5), 'iron'); return m
def telegraph():                                                       # engine telegraph: enamel dial with the order sectors on both sides, lever, chain tube
    m = Mesh(); m.lathe([(.20, 0), (.20, .02), (.185, .035), (.10, .07), (.075, .12), (.062, .30), (.062, .82), (.075, .86), (.095, .90), (.10, .98), (.07, 1.02)], 'brass', n=28); m.cyl((0, -.075, 1.2), (0, .075, 1.2), .215, 'brass', 40); [m.lathe([(.062, 0), (.07, .012), (.062, .024)], 'brass', (0, 0, z), 24) for z in (.36, .72)]
    for s in (-1, 1):
        rim = Mesh(); rim.lathe([(.235, -.012), (.24, .0), (.235, .014), (.215, .018), (.205, .006)], 'brass', n=44); f = Mesh(); f.disc((0, 0, .004), .207, 'china', 44)
        for k in range(10):                                            # sectors: ahead red-black, astern black, stop
            t = PI/2+(k-4.5)*PI*2/11.5; c, q = np.cos(t), np.sin(t); f.quads([[(.075*c+.0012*q, .075*q-.0012*c, .0052), (.200*c+.0012*q, .200*q-.0012*c, .0052), (.200*c-.0012*q, .200*q+.0012*c, .0052), (.075*c-.0012*q, .075*q+.0012*c, .0052)]], 'black')
        for k in range(9):                                             # lettering in the sectors, two lines each
            t = PI/2+(k-4)*PI*2/11.5; c, q = np.cos(t), np.sin(t)
            for ra, wd in ((.176, .036), (.158, .026)):
                for e in np.arange(-wd, wd, .0125): f.quads([[(ra*c-(e+.009)*q-.005*c, ra*q+(e+.009)*c-.005*q, .0053), (ra*c-(e+.009)*q+.005*c, ra*q+(e+.009)*c+.005*q, .0053), (ra*c-e*q+.005*c, ra*q+e*c+.005*q, .0053), (ra*c-e*q-.005*c, ra*q+e*c-.005*q, .0053)]], 'enamel_red' if k == 4 else 'black')
        f.disc((0, 0, .006), .070, 'enamel_red' if s > 0 else 'enamel_blue', 28); f.lathe([(.030, .004), (.028, .02), (0, .026)], 'brass', n=18); f.tube([(0, 0, .018), (-.10, .135, .012)], [.008, .004], 'black', 6); rim.add(f); m.add(rim, rotx(-s*PI/2) @ (rotz(PI) if s > 0 else np.eye(3)), (0, s*.078, 1.2))
    m.tube([(.02, -.115, 1.2), (.05, -.115, 1.44), (.06, -.09, 1.49), (.06, .09, 1.49), (.05, .115, 1.44), (.02, .115, 1.2)], .011, 'brass', 8); m.cyl((.06, -.075, 1.49), (.06, .075, 1.49), .017, 'mahogany', 12); return m
def wheel():
    m = Mesh(); m.lathe([(.22, 0), (.22, .05), (.13, .12), (.12, .95), (.16, 1.0), (.15, 1.12), (0, 1.15)], 'brass', (-.25, 0, 0), 24); a = np.linspace(0, 2*PI, 49); c = A([.08, 0, 1.0]); m.cyl((-.2, 0, 1), (.12, 0, 1), .05, 'brass', 16); m.tube([c+[0, .45*np.cos(t), .45*np.sin(t)] for t in a], .028, 'teak', 10, closed=True)
    for t in np.linspace(0, 2*PI, 8, endpoint=False): d = A([0, np.cos(t), np.sin(t)]); m.tube([c, c+d*.25, c+d*.45, c+d*.52, c+d*.62], [.016, .02, .016, .013, .02], 'teak', 8)
    return m
def binnacle(): m = Mesh(); m.lathe([(.25, 0), (.25, .05), (.18, .12), (.17, .85), (.22, .95), (.22, 1.05), (.2, 1.2), (.12, 1.32), (0, 1.36)], 'mahogany', n=24); m.lathe([(.225, 0), (.235, .04), (.225, .08)], 'brass', (0, 0, .97), 24); [m.lathe([(0, -.1), (.07, -.07), (.1, 0), (.07, .07), (0, .1)], 'hull_side' if s > 0 else 'iron', (0, s*.32, 1.0), 16) for s in (-1, 1)]; return m
def marconi():
    m = Mesh(); rb(m, (-.4, -.9, .72), (.4, .9, .76), 'mahogany'); legs(m, 1.8, .8, .72, .03, 'mahogany', turned=False); rb(m, (-.35, -.8, .76), (-.05, -.3, 1.15), 'mahogany'); [m.lathe([(0, 0), (.06, 0), (.06, .2), (.03, .24), (0, .24)], 'copper', (-.2, y, 1.15), 16) for y in (-.7, -.55, -.4)]; rb(m, (-.35, -.2, .76), (-.08, .3, .98), 'oak'); m.cyl((-.2, -.15, 1.04), (-.2, .25, 1.04), .06, 'copper', 20); rb(m, (.05, .1, .76), (.2, .22, .78), 'mahogany'); m.tube([(.05, .16, .80), (.2, .16, .80)], .008, 'brass', 6); m.lathe([(0, 0), (.02, .004), (0, .02)], 'black', (.21, .16, .8), 10); rb(m, (.1, -.3, .762), (.32, -.05, .768), 'paper'); [m.tube([(.1+.04*np.cos(t), .55+.08*np.sin(t)*s, .8+.03*np.cos(t)) for t in np.linspace(0, 2*PI, 17)], .012, 'black', 8, closed=True) for s in (1,)]; rb(m, (-.42, .4, 1.2), (-.38, .85, 1.7), 'marble_dark'); [m.disc((-.375, y, 1.5), .07, 'china', 20, 1, 0) for y in (.52, .72)]; return m
def post_rack(w=2.0): m = Mesh(); m.box((-.2, -w/2, .7), (-.18, w/2, 2.0), 'pine'); [m.box((-.2, y-.008, .7), (.15, y+.008, 2.0), 'pine') for y in np.linspace(-w/2, w/2, 11)]; [m.box((-.2, -w/2, z-.008), (.15, w/2, z+.008), 'pine') for z in np.linspace(.7, 2.0, 7)]; rb(m, (-.2, -w/2, .66), (.4, w/2, .7), 'pine'); [m.box((x, y-.03, 0), (x+.05, y+.03, .66), 'pine') for x in (-.18, .3) for y in (-w/2+.05, w/2-.05)]; return m
def potted_palm():
    m = Mesh(); m.lathe([(.0, .0), (.16, 0), (.21, .3), (.23, .32), (.2, .33), (0, .28)], 'gilt', n=20); m.tube([(0, 0, .28), (.02, 0, .8), (0, .02, 1.1)], [.04, .03, .02], 'rope', 8); q = np.random.default_rng(3)
    for i in range(16):
        a = i*2.4; l = q.uniform(.6, .95); up = q.uniform(.15, .6); t = np.linspace(0, 1, 8); P = np.stack([l*t*np.cos(a), l*t*np.sin(a), 1.08+up*np.sin(t*2.2)-.35*t**3], 1); w = .09*np.sin(np.clip(t*.95+.05, 0, 1)*PI)[:, None]*A([-np.sin(a), np.cos(a), 0]); Q = np.stack([P[:-1]-w[:-1], P[1:]-w[1:], P[1:]+w[1:], P[:-1]+w[:-1]], 1); m.quads(Q, 'leaf'); m.quads(Q[:, ::-1]-[0, 0, .002], 'leaf')
    return m
def painting(w=1.1, h=.8): m = Mesh(); [rb(m, a, b, 'gilt', .02) for a, b in (((-.02, -w/2, 0), (.05, w/2, .09)), ((-.02, -w/2, h-.09), (.05, w/2, h)), ((-.02, -w/2, 0), (.05, -w/2+.09, h)), ((-.02, w/2-.09, 0), (.05, w/2, h)))]; m.quad((.01, -w/2+.08, .08), (.01, w/2-.08, .08), (.01, w/2-.08, h-.08), (.01, -w/2+.08, h-.08), 'painting', U=[(0, 1), (1, 1), (1, 0), (0, 0)]); return m
def hooks(w=1.): m = Mesh(); rb(m, (-.0, -w/2, 0), (.02, w/2, .1), 'pine'); [m.tube([(.02, y, .05), (.07, y, .03), (.08, y, .08)], .007, 'brass', 6) for y in np.linspace(-w/2+.1, w/2-.1, max(2, int(w/.2)))]; return m
# ---- machinery ------------------------------------------------------------------------------------------------------------
def boiler(L=6.1, R=2.4, double=True):                                 # Scotch boiler, axis along x, three furnaces per end
    m = Mesh(); z = R+.75; m.lathe([(R, 0), (R, L)], 'steel_dark', n=48); m = Mesh().add(m, roty(PI/2), (-L/2, 0, z))
    for x in np.linspace(-L/2+.12, L/2-.12, 5):
        a = np.linspace(0, 2*PI, 49); m.tube([(x, R*1.004*np.cos(t), z+R*1.004*np.sin(t)) for t in a], .05, 'steel_dark', 6, closed=True)
        for t in np.linspace(0, 2*PI, 56, endpoint=False): m.lathe([(.032, 0), (.024, .02), (0, .028)], 'steel_dark', (0, 0, 0), 6) if 0 else None
    for s in ((-1, 1) if double else (1,)):
        X = s*L/2; m.disc((X, 0, z), R, 'steel_dark', 48, s, 0)
        if s < 0 or double or True:
            for y, zz in ((-1.25, -1.0), (0, -1.45), (1.25, -1.0)):
                c = (X, y, z+zz); a = np.linspace(0, 2*PI, 33); m.tube([(X+s*.03, y+.55*np.cos(t), z+zz+.55*np.sin(t)) for t in a], .055, 'iron', 8, closed=True); m.disc((X+s*.02, y, z+zz), .54, 'iron', 32, s, 0)
                lo, hi = sorted((X+s*.02, X+s*.10)); rb(m, (lo, y-.30, z+zz-.02), (hi, y+.30, z+zz+.34), 'iron', .03); m.box((min(X+s*.1, X+s*.105), y-.2, z+zz-.12), (max(X+s*.1, X+s*.105), y+.2, z+zz-.06), 'fire'); m.box((min(X+s*.02, X+s*.05), y-.4, z+zz-.45), (max(X+s*.02, X+s*.05), y+.4, z+zz-.15), 'fire_dim'); m.cyl((X+s*.13, y-.2, z+zz+.16), (X+s*.13, y+.2, z+zz+.16), .016, 'steel', 8)
            lo, hi = sorted((X, X+s*.55)); rb(m, (lo, -1.7, z+.1), (hi, 1.7, z+1.7), 'steel_dark', .1); [rb(m, (min(X+s*.55, X+s*.6), y-.5, z+.25), (max(X+s*.55, X+s*.6), y+.5, z+1.5), 'steel_dark', .03) for y in (-1.1, 0, 1.1)]
            m.disc((X+s*.57, 0, z+1.95), .14, 'china', 24, s, 0); m.lathe([(.16, 0), (.16, .05)], 'brass', n=20) if 0 else None
        if not double: m.disc((-L/2, 0, z), R, 'steel_dark', 48, -1, 0)
    for x in (-L/3, L/3): rb(m, (x-.25, -1.9, 0), (x+.25, 1.9, 1.35), 'steel_dark', .03)
    m.tube([(0, 0, z+R), (0, 0, z+R+.7), (0, 1.0, z+R+1.0)], .16, 'canvas', 14); m.lathe([(.22, 0), (.22, .3), (.1, .4), (.1, .7)], 'iron', (.8, 0, z+R-.02), 16)
    lo, hi = ((-L/2-.55, L/2+.55) if double else (0, L/2+.55)); return m
def uptake(h=3.4): m = Mesh(); q = lambda x, y, z: [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]; a, b = q(.55, 1.7, 0), q(.9, 1.1, h); [m.quad(a[i], a[(i+1) % 4], b[(i+1) % 4], b[i], 'steel_dark') for i in range(4)]; return m
def pool(l=9.1, w=4.3, h=.95):
    m = Mesh(); t = .28
    for a, b in (((-l/2-t, -w/2-t), (l/2+t, -w/2)), ((-l/2-t, w/2), (l/2+t, w/2+t)), ((-l/2-t, -w/2), (-l/2, w/2)), ((l/2, -w/2), (l/2+t, w/2))): m.box((*a, -.2), (*b, h-.06), 'tile_blue'); rb(m, (a[0]-.03, a[1]-.03, h-.06), (b[0]+.03, b[1]+.03, h), 'marble', .015)
    m.quad((-l/2, -w/2, .15), (l/2, -w/2, .15), (l/2, w/2, .15), (-l/2, w/2, .15), 'tile_blue')
    for i in range(4): rb(m, (-l/2-t-.3*(4-i), -.7, -.2), (-l/2-t-.3*(3-i), .7, .22*(i+1)), 'marble', .01)
    return m
def coldpipes(w=2.0): m = Mesh(); [m.cyl((0, -w/2, z), (0, w/2, z), .02, 'paint_white', 8, caps=False) for z in np.arange(.3, 2.1, .11)]; [m.box((-.03, y-.02, .2), (.03, y+.02, 2.1), 'paint_white') for y in (-w/2+.05, w/2-.05)]; return m
def renault():                                                         # Carter's crated Renault town car, simplified coachwork
    m = Mesh(); 
    for x in (-1.45, 1.45):
        for s in (-1, 1):
            c = A([x, s*.68, .42]); a = np.linspace(0, 2*PI, 33); m.tube([c+[.40*np.cos(t), 0, .40*np.sin(t)] for t in a], .05, 'black', 10, closed=True); m.tube([c+[.33*np.cos(t), 0, .33*np.sin(t)] for t in a], .022, 'oak', 8, closed=True); [m.tube([c, c+[.33*np.cos(t), 0, .33*np.sin(t)]], .014, 'oak', 6) for t in np.linspace(0, 2*PI, 12, endpoint=False)]; m.cyl(c-[0, .06, 0], c+[0, .06, 0], .07, 'brass', 14)
            b = np.linspace(.1, PI-.1, 14); G = [[(x+.5*np.cos(t), s*(.68+d), .42+.5*np.sin(t)) for t in b] for d in (-.12, .12)]; m.grid(G, 'black'); m.grid(G, 'black', flip=True)
    rb(m, (-1.9, -.45, .45), (1.9, .45, .58), 'black', .03); rb(m, (.75, -.42, .55), (1.75, .42, 1.12), 'blanket_red', .14); rb(m, (.62, -.5, .55), (.80, .5, 1.25), 'brass', .04); rb(m, (-1.6, -.62, .55), (-.35, .62, 1.05), 'blanket_red', .05); rb(m, (-1.62, -.62, 1.05), (-.35, .62, 1.95), 'port_in', .05); rb(m, (-1.68, -.66, 1.93), (.45, .66, 2.0), 'black', .03); cushion(m, (-.25, -.5, .7), (.25, .5, .95), 'leather_green'); [m.lathe([(0, -.05), (.1, -.03), (.12, .04), (0, .05)], 'brass', (1.85, s*.4, .85), 16) for s in (-1, 1)]; a = np.linspace(0, 2*PI, 25); m.tube([(.45+.1*np.sin(t), .2+.19*np.cos(t), 1.18+.17*np.sin(t)) for t in a], .014, 'oak', 8, closed=True); return m
# name -> (factory, mass kg or 0 = fixed, displaced volume m3, footprint depth x width, collides)
LIB = dict(wicker=(wicker_chair, 5, .02, (.72, .72), 1),
    bed_brass=(lambda: bed_brass(quilt='curtain_red'), 0, 0, (2.05, 1.05), 1), bed_brass2=(lambda: bed_brass(made=False, sd=2), 0, 0, (2.05, 1.05), 1), bed_brass3=(lambda: bed_brass(made=False, quilt='curtain_green', sd=5), 0, 0, (2.05, 1.05), 1), bed_single=(lambda: bed_brass(.8, 1.95, True, 'blanket_red'), 0, 0, (2.0, .85), 1), bed_single2=(lambda: bed_brass(.8, 1.95, False, 'blanket_red', None, 3), 0, 0, (2.0, .85), 1),
    berth2=(berth, 0, 0, (1.97, .78), 1), berth3=(lambda: berth(made=(False, True), sd=2), 0, 0, (1.97, .78), 1), berth4=(lambda: berth(made=(False, False), sd=3), 0, 0, (1.97, .78), 1), berth_box=(lambda: berth(up=False), 0, 0, (1.97, .78), 1), berth_box2=(lambda: berth(up=False, made=(False,), sd=4), 0, 0, (1.97, .78), 1), bunk=(bunk_iron, 0, 0, (1.92, .74), 1), bunk2=(lambda: bunk_iron(made=(False, True), sd=2), 0, 0, (1.92, .74), 1), bunk3=(lambda: bunk_iron(made=(False, False), sd=3), 0, 0, (1.92, .74), 1), bunk4=(lambda: bunk_iron(made=(True, False), sd=4), 0, 0, (1.92, .74), 1), bookcase=(bookcase, 0, 0, (.45, 1.5), 1), bookcase2=(lambda: bookcase(sd=8), 0, 0, (.45, 1.5), 1), bookcase3=(lambda: bookcase(sd=13), 0, 0, (.45, 1.5), 1), column=(column, 0, 0, (.42, .42), 1), column_oak=(lambda: column(mat='oak'), 0, 0, (.42, .42), 1), pillar=(pillar, 0, 0, (.26, .26), 1), trunk=(trunk, 45, .28, (.58, 1.0), 1), crate=(crate, 60, .40, (.85, .85), 1), crate_big=(lambda: crate(1.3), 220, 1.7, (1.4, 1.4), 1), barrel=(barrel, 60, .22, (.7, .7), 1), sack=(sack, 22, .06, (.60, .52), 1), sack2=(lambda: sack(sd=5), 19, .06, (.60, .52), 1), sack3=(lambda: sack(sd=9, lying=True), 21, .06, (.86, .56), 1), bucket=(bucket, 2.2, .0014, (.3, .3), 1), shovel=(shovel, 3, .002, (.3, 1.4), 1), barrow=(barrow, 38, .006, (1.9, .8), 1), coal1=(lambda: lump(1, .11), 2.6, .002, (.2, .2), 1), coal2=(lambda: lump(2, .08), 1.2, .0009, (.16, .16), 1), coal3=(lambda: lump(5, .15), 5, .0038, (.3, .3), 1), coalpile=(pile, 0, 0, (2.4, 2.0), 1), coalpile_s=(lambda: pile(1.4, .8, .5, 4), 0, 0, (1.6, 1.4), 1),
    range=(range_, 0, 0, (1.4, 2.7), 1), shelf=(shelf, 0, 0, (.42, 1.65), 1), shelf2=(lambda: shelf(sd=1), 0, 0, (.42, 1.65), 1), shelf3=(lambda: shelf(sd=2), 0, 0, (.42, 1.65), 1), gymbike=(gymbike, 0, 0, (1.3, .6), 1), gymhorse=(gymhorse, 0, 0, (1.1, .7), 1), rower=(rower, 0, 0, (2.3, 1.3), 1), telegraph=(telegraph, 0, 0, (.5, .5), 1), wheel=(wheel, 0, 0, (.8, 1.2), 1), binnacle=(binnacle, 0, 0, (.6, .9), 1), marconi=(marconi, 0, 0, (.85, 1.85), 1), post_rack=(post_rack, 0, 0, (.65, 2.05), 1), palm=(potted_palm, 14, .03, (1.1, 1.1), 1), painting=(painting, 0, 0, (.1, 1.1), 0), hooks=(hooks, 0, 0, (.1, 1.), 0), boiler=(boiler, 0, 0, (7.3, 4.85), 1), boiler1=(lambda: boiler(3.6, 2.4, False), 0, 0, (4.3, 4.85), 1), uptake=(uptake, 0, 0, (1.8, 3.4), 0), pool=(pool, 0, 0, (11.4, 5.0), 1), coldpipes=(coldpipes, 0, 0, (.1, 2.), 0), )
def write(lib):
    import pathlib, sys
    O = pathlib.Path(__file__).resolve().parent.parent/'build/mesh'; O.mkdir(parents=True, exist_ok=True); mats = set(); tot = 0
    for n, (f, mass, vol, fp, col) in lib.items(): m = f(); mats |= set(m.mats); m.col = getattr(m, 'col', None) or (step_boxes(m, force='chair' in n or n == 'wicker') if mass >= 3 and col and fp[0]*fp[1] > .1 else None); t = m.write(O/f'{n}.tmesh', nanite=n != 'pool' and 'crystal' not in m.mats and (mass <= 0 or m.ntri() > 400), convex=mass > 0, nocoll=not col); tot += t; '-v' in sys.argv and print(n, t)
    print(len(lib), 'props', tot, 'triangles', sorted(mats))
if __name__ == '__main__': write(LIB)
