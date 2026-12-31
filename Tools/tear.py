"""The torn ends of the two halves: bent deck and shell plates, stubs of beams, hanging pipes and cables, closed edges of decks and walls. Meshes st_bow_tear and st_stern_tear stay hidden until the ship breaks. Called by gen_mesh."""
import numpy as np
from meshlib import *
def build(g, jag):
    R, ORDER, CEIL, XB, T = (g[k] for k in ('R', 'ORDER', 'CEIL', 'XB', 'T')); zf, half = g['zf'], g['half']; out = {}
    edge = lambda y, z: XB-(jag(A([[XB, y, z]]))[0])                    # x of the break at a given height and breadth
    here = [r for r in R if r['x0'] <= XB < r['x1']]
    for part, s in (('bow', -1), ('stern', 1)):                         # s: direction away from the part, across the gap
        m = Mesh(); q = np.random.default_rng(1420+s)
        def plate(p, u, v, n, l, w, bend, twist, mat, back, k=7):       # strip leaving the edge along u, breadth along v, curling about v
            a = 0.; c = A(p, float); rows = []; w0 = w; j = q.uniform(-.12, .12, (k+1, 2)); d = A(u, float)
            for i in range(k+1):
                t = i/k; a = bend*t**1.3; di = np.cos(a)*A(u)+np.sin(a)*A(n); nn = np.cos(a)*A(n)-np.sin(a)*A(u); vv = np.cos(twist*t)*A(v)+np.sin(twist*t)*nn; ww = w0*(1-.45*t**2)
                e0, e1 = (-.5+j[i, 0]*t)*ww, (.5+j[i, 1]*t)*ww; tip = q.uniform(-.10, .10, 4)*l if i == k else np.zeros(4); rows.append([c+vv*(e0+(e1-e0)*f)+di*tip[h] for h, f in enumerate((0, .33, .67, 1))]); c = c+di*l/k; last = nn
            G = A(rows); th = .014; m.grid(G, mat); m.grid(G-last*0-A(n)*th, back, flip=True); m.grid(G, mat, flip=True); m.grid(G-A(n)*th, back)
        ex = A([s, 0., 0]); ey = A([0, 1., 0]); ez = A([0, 0, 1.])
        for r in here:
            d, t = r['deck'], r['type']; z = float(zf(d, XB)); w = float(half(XB, z+.3))-.05 if d not in ('A', 'BOAT') else 14.0; a, b = max(r['y0'], -w), min(r['y1'], w); f = r['s']['f']; z += 1.0 if t == 'roof' else 0; ht = min(r.get('ht', 2.3), 2.6)
            if d != 'TT':                                              # closed end of the deck, thickness as built
                Y = np.linspace(a, b, max(2, int((b-a)/.2)+1)); X = A([edge(y, z) for y in Y]); th = CEIL if t != 'roof' else .2; top = np.stack([X, Y, 0*Y+z], 1); low = top-A([0, 0, th]); Q = np.stack([top[:-1], top[1:], low[1:], low[:-1]], 1); m.quads(Q, 'rust'); m.quads(Q[:, ::-1], 'rust')
                y = a+q.uniform(.1, .5)
                while y < b-.15:                                       # plates of the deck, most of them bent down by their own weight
                    ww = min(q.uniform(.25, 1.3), b-y); l = q.uniform(.15, 1.0) if q.random() < .7 else q.uniform(.8, 1.9); up = q.random() < .22; plate((edge(y+ww/2, z)-s*.05, y+ww/2, z-.02), ex, ey, ez*(1 if up else -1), l, ww, q.uniform(.2, 1.9), q.uniform(-.5, .5), 'steel_dark' if q.random() < .6 else 'rust', 'rust'); y += ww+q.uniform(0, .5)
                for y in np.arange(a+.3, b, 1.15):                     # stubs of the girders and floor planks
                    y += q.uniform(-.2, .2); l = q.uniform(.1, .7); x = edge(y, z)
                    if y > b-.1: continue
                    lo, hi = sorted((x-s*.05, x+s*l)); m.box((lo, y-.05, z-.05), (hi, y+.05, z-.036), 'rust'); m.box((lo, y-.006, z-.24), (hi, y+.006, z-.05), 'rust'); m.box((lo, y-.05, z-.254), (hi, y+.05, z-.24), 'rust')
                    if f in ('deck', 'floor_pine', 'carpet_red', 'pine') or f.startswith(('axm', 'carpet')):
                        for _ in range(3): y2 = y+q.uniform(-.5, .5); x = edge(y2, z); l = q.uniform(.1, .8); tl = q.uniform(-.25, .1); h = .035; P = [(x-s*.05, y2-.05, z), (x-s*.05, y2+.05, z), (x+s*l, y2+q.uniform(-.02, .05), z+tl*l), (x+s*l*q.uniform(.6, .95), y2-.05, z+tl*l)]; g['prism'](m, P if s < 0 else P[::-1], [(p[0], p[1], p[2]-h) for p in (P if s < 0 else P[::-1])])  if a < y2-.06 and y2+.06 < b else None
            zc = z+ht
            if t not in ('deck', 'roof') and d != 'TT':
                for y in (r['y0'], r['y1']):                           # cut edges of the longitudinal walls
                    if abs(y) > w-.3: continue
                    Z = np.linspace(z, zc, 9); X = A([edge(y, v) for v in Z]); P = np.stack([X, 0*Z+y, Z], 1); Q = np.stack([P[:-1]-ey*T, P[:-1]+ey*T, P[1:]+ey*T, P[1:]-ey*T], 1); m.quads(Q, 'pine'); m.quads(Q[:, ::-1], 'pine')
                    for _ in range(3): h = q.uniform(.3, 1.0); v = q.uniform(z+.3, zc-.4); plate((edge(y, v)-s*.03, y, v), ex, ez, ey*q.choice([-1, 1]), q.uniform(.15, .6), h, q.uniform(.1, .9), q.uniform(-.3, .3), r['s']['w'], 'pine')
            if d == 'BOAT' and t == 'deck': continue                     # nothing overhead there
            n = int((b-a)/(1.3 if d in 'EF' else 2.4))+1 if t not in ('roof', 'deck') else 1
            for _ in range(n):                                         # cables, and pipes torn from their hangers
                y = q.uniform(a+.1, b-.1); zz = min(zc, z+ht)-.08 if t not in ('roof',) else z-.25; x = edge(y, zz); L = q.uniform(.6, 3.4); sw = q.uniform(-.25, .25, 2); u = np.linspace(0, 1, 9); m.tube([(x-s*.6+s*(.6+q.uniform(.02, .02)+.35*np.sin(min(1, 2*v)*np.pi/2))*min(1, 3*v)+sw[0]*v*v, y+sw[1]*v*v, zz-L*max(0, v-.18)**1.25) for v in u], q.choice([.007, .010, .014]), 'cable', 6)
                if q.random() < .5: y = q.uniform(a+.15, b-.15); r_ = q.choice([.02, .03, .045, .06]); L = q.uniform(.3, 1.6); be = q.uniform(.1, 1.2); x = edge(y, zz); m.tube([(x-s*.5, y, zz-.1), (x, y, zz-.1)]+[(x+s*L*np.sin(be*v)/max(be, .1), y+.1*be*v*v, zz-.1-L*(1-np.cos(be*v))/max(be, .1)) for v in np.linspace(.2, 1, 6)], r_, q.choice(['paint_white', 'copper', 'steel', 'rust']), 10)
        for sg in (-1, 1):                                             # shell plating, curled outwards
            z = 1.5
            while z < 24.6:
                h = q.uniform(.5, 1.9); zm = z+h/2; y = float(half(XB, zm)); e = .1; fl = (float(half(XB, zm+e))-float(half(XB, zm-e)))/(2*e); v = norm([0, sg*fl, 1.]); nn = norm(np.cross(ex, v)); nn = nn*np.sign(nn[1])*sg; mat = 'hull_white' if zm > 20.2 else 'hull_black'
                if q.random() < .85: plate((edge(sg*y, zm)-s*.06, sg*y, zm), ex, v, nn*(1 if q.random() < .75 else -1), q.uniform(.2, 1.7), h, q.uniform(.15, 1.5), q.uniform(-.35, .35), mat, 'rust')
                z += h*q.uniform(.75, 1.1)
            for x_, zz in ((1, v) for v in np.arange(2, 24, .9)): y = sg*(float(half(XB, zz))-.12); L = q.uniform(.05, .5); x = edge(y, zz); lo, hi = sorted((x-s*.1, x+s*L)); m.box((lo, y-.09, zz-.012), (hi, y+.09, zz), 'rust')
        out[f'st_{part}_tear'] = m
    return out
