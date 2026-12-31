"""Services under the ceilings of the bare steel rooms: water and steam pipes with hangers, flanges and valves, cable trays, ventilation trunks, conduits to the lamps. Called by gen_mesh; all in chunks without collision."""
import numpy as np
from meshlib import *
W_, G_, K_, S_ = 'paint_white', 'steel_white', 'copper', 'steel'
# radius, material, gap to the previous one; a room takes one set per free long wall
SETS = dict(corr=[(.030, W_), (.018, K_), (.024, W_)], crew=[(.026, W_), (.014, K_)], cab=[(.020, W_), (.012, K_)], wet=[(.024, K_), (.024, K_), (.030, W_)], store=[(.045, W_), (.030, W_), (.022, 'paint_red')], work=[(.070, 'canvas'), (.045, W_), (.030, 'paint_red'), (.022, K_)])
KIND = dict(corr='corr', scotland_road='corr', cab3='cab', lav='wet', galley='wet', galley3='wet', pantry='wet', pantry2='wet', crew_galley='wet', surgery='cab', swimming_bath='wet', turkish_shampoo='wet', store='store', mail_room='store', baggage='store', cold_cargo='store', steering_gear='work', workshop='work', engine_stores='work', windlass='work', firemens_tunnel='work', shaft_tunnel='work')
NOT = {'smoke3', 'spiral_hall', 'hatch', 'casing', 'roof', 'machinery_void'}
def build(g):
    R, CUT, IDX, ORDER, D, DOORS, T = (g[k] for k in ('R', 'CUT', 'IDX', 'ORDER', 'D', 'DOORS', 'T')); zf, hin, ch, xs = g['zf'], g['hin'], g['ch'], g['xs']; n_ = 0
    for r in R:
        t, d, ht = r['type'], r['deck'], r.get('ht', 0); L, W = r['x1']-r['x0'], min(r['y1'], 14.5)-max(r['y0'], -14.5)
        if r['s']['k'] != 's' or t in NOT or not 1.9 < ht < 4.2 or max(L, W) < 1.3 or d in ('BOAT', 'A'): continue
        q = np.random.default_rng(r['id']+500); m = ch((r['x0']+r['x1'])/2, d, '_pipe'); up = ORDER[min(9, IDX[d]+1)]; steel = r['s']['c']; along = L >= W*.8 or r['hullP'] or r['hullS']; E = DOORS[r['id']]
        H = lambda x: float(zf(d, x))+ht; u0, u1 = (r['x0'], r['x1']) if along else (r['y0'], r['y1'])
        def seat(side, off):                                           # -> function of the run coordinate giving (x, y)
            if along:
                hull = r['hullP'] if side < 0 else r['hullS']
                if hull: return lambda u: (u, side*max(0, float(min(hin(u, H(u)-.05), hin(u, H(u)-.4)))-.46-off))
                w = r['y0'] if side < 0 else r['y1']; return lambda u: (u, w-side*(T+.10+off))
            w = r['x0'] if side < 0 else r['x1']; return lambda u: (w-side*(T+.10+off), u)
        def pieces(f):                                                 # free stretches; ends flagged True where nothing but air is beyond
            a, b = (f(v) for v in (u0, u1)); c, e = np.minimum(a, b), np.maximum(a, b); e_ = .16; box = (c[0], c[1]-e_, e[0], e[1]+e_) if along else (c[0]-e_, c[1], e[0]+e_, e[1]); res = []; H_ = [(x0-.12, y0-.12, x1+.12, y1+.12) for x0, y0, x1, y1 in CUT[up]]; k = 0 if along else 1; iv = [(u0, u1)]
            for h in H_:
                if h[1-k] < box[3-k] and h[3-k] > box[1-k]: iv = [p for s0, s1 in iv for p in ((s0, min(s1, h[k])), (max(s0, h[2+k]), s1)) if p[1]-p[0] > .5]
            for s0, s1 in iv:
                fl = []
                for v, w in ((s0, u0), (s1, u1)): p = f(v); fl.append(abs(v-w) > .01 or any(o['kind'] == 'open' and o['axis'] == ('x' if along else 'y') and abs((o['x'] if along else o['y'])-v) < .05 and abs((o['y'] if along else o['x'])-p[1 if along else 0]) < o['w']/2+.05 for o in E))
                res.append((s0, s1, fl))
            return res
        def path(f, s0, s1, dz, fl, rad, bend=True):
            U = list(xs(s0+(.12 if fl[0] else 0), s1-(.12 if fl[1] else 0)) if along else np.linspace(s0+(.12 if fl[0] else 0), s1-(.12 if fl[1] else 0), 2)); P = [(*f(u), H(f(u)[0])-dz) for u in U]
            if bend and len(P) > 1:
                for i, s in ((0, -1), (-1, 1)):
                    if fl[i]: x, y, z = P[i]; o = A([s, 0, 0]) if along else A([0, s, 0]); C = [tuple(A([x, y, z])+o*b*(1-np.cos(a))/1.+0*o+A([0, 0, b*np.sin(a)])) for b in (.07,) for a in (.5, 1.0, 1.5)]; C = [tuple(A([x, y, z])+o*.07*np.sin(a)+A([0, 0, .07*(1-np.cos(a))])) for a in (.4, .8, 1.2, np.pi/2)]+[(x+o[0]*.07, y+o[1]*.07, z+dz)]; P = C[::-1]+P if i == 0 else P+C
            return P
        ax = A([1., 0, 0]) if along else A([0, 1., 0]); cr = A([0, 1., 0]) if along else A([1., 0, 0]); low = .17 if along else .19
        doors_ = {-1: 0, 1: 0}
        for o in E:
            if o['kind'] != 'open' and o['axis'] == ('y' if along else 'x'): v = o['y'] if along else o['x']; doors_[-1 if abs(v-(r['y0'] if along else r['x0'])) < .05 else 1] += 1
        s_ = -1 if doors_[-1] <= doors_[1] else 1; kind = KIND.get(t, 'crew'); S = SETS[kind]; wide = W if along else L
        # pipes on the wall with fewer doors
        off = 0
        for i, (rad, mat) in enumerate(S if wide > 1.6 or kind != 'work' else S[1:3]):
            if ht < 2.4 and rad > .05: rad = .042
            off += rad+(.03 if i else 0); f = seat(s_, off); off += rad; dz = low+.012+rad
            for s0, s1, fl in pieces(f):
                P = path(f, s0, s1, dz, fl, rad); 
                if len(P) < 2: continue
                m.tube(P, rad, mat, 10, caps=False); n_ += 1
                for v, e, sg in ((s0, fl[0], 1), (s1, fl[1], -1)):
                    if not e: p = A((*f(v), H(f(v)[0])-dz))+ax*sg*T; m.cyl(p, p+ax*sg*.014, rad+.022, steel, 12)      # collar at the bulkhead
                    else: p = A((*f(v+sg*.05), H(f(v)[0])-.016)); m.cyl(p, p+A([0, 0, .014]), rad+.022, steel, 12)
                g0 = r['x0']+.45 if along else r['y0']+.6
                for u in np.arange(g0+(i % 2)*.9, s1-.2, 1.8 if along else 1.5):
                    if u < s0+.2: continue
                    p = A((*f(u), H(f(u)[0])-dz)); m.cyl(p-ax*.014, p+ax*.014, rad+.005, S_ if mat == K_ else steel, 10); not along and m.cyl(p+A([0, 0, rad]), p+A([0, 0, dz]), .006, steel, 6)
                if rad > .025:
                    for u in np.arange(s0+q.uniform(1.0, 2.6), s1-.5, 4.6): p = A((*f(u), H(f(u)[0])-dz)); [m.cyl(p+ax*b, p+ax*(b+.012), rad+.022, mat if mat != 'canvas' else S_, 12) for b in (-.013, .001)]
                if rad >= .024 and s1-s0 > 2.6 and q.random() < (.8 if kind in ('wet', 'work', 'store') else .4):
                    u = q.uniform(s0+.8, s1-.8); p = A((*f(u), H(f(u)[0])-dz)); c = -s_*cr; k = rad*1.25; m.tube([p-ax*.07, p-ax*.05, p-ax*.02, p+ax*.02, p+ax*.05, p+ax*.07], [k, k*.9, k*1.35, k*1.35, k*.9, k], 'bronze', 12); m.cyl(p, p+c*(rad+.10), .008, S_, 8); w = p+c*(rad+.095); rr = .035+rad*.6
                    a = np.linspace(0, 2*np.pi, 19)[:-1]; ring = [w+rr*(np.cos(v)*ax+np.sin(v)*A([0, 0, 1.])) for v in a]; m.tube(ring, .0065, 'paint_red', 6, closed=True); [m.tube([w, ring[j]], .0045, 'paint_red', 5) for j in (0, 6, 12)]
        # cables, and a ventilation trunk where no door swings below it
        o_ = -s_; f = seat(o_, .05)
        if kind != 'cab':
            nc = 5 if kind in ('corr', 'work') else 3
            for s0, s1, fl in pieces(f):
                P = A(path(f, s0, s1, low+.03, (False, False), 0, False)); 
                if len(P) < 2 or s1-s0 < .6: continue
                w = .022*nc
                for p, p2 in zip(P, P[1:]): lo, hi = -w*cr+A([0, 0, -.006]), w*cr; m.quads([[p-w*cr, p2-w*cr, p2+w*cr, p+w*cr][::-1 if along else 1], [p-w*cr, p2-w*cr, p2+w*cr, p+w*cr][::1 if along else -1]], steel)
                for j in range(nc): c = (j-(nc-1)/2)*.034; m.tube(P+cr*c+A([0, 0, .010]), .009+.003*(j % 3 == 1), ('cable', 'steel_white', 'cable')[j % 3], 6, caps=False); m.tube(P+cr*c-A([0, 0, .011]), .008, 'cable' if j % 2 else steel, 6, caps=False)
                for u in np.arange(s0+.45, s1-.1, 1.8): p = A((*f(u), H(f(u)[0])-low-.03)); lo, hi = p-ax*.012-cr*(w+.006)-A([0, 0, .024]), p+ax*.012+cr*(w+.006)-A([0, 0, .019]); m.box(np.minimum(lo, hi), np.maximum(lo, hi), S_)
        if doors_[o_] == 0 and wide > 2.8 and max(L, W) > 3 and kind in ('crew', 'corr', 'store', 'work', 'wet') and not (along and (r['hullP'] if o_ < 0 else r['hullS'])):
            hd = .15 if ht < 2.5 else .24; f = seat(o_, .42)
            for s0, s1, fl in pieces(f):
                if s1-s0 < 1.5: continue
                P = A(path(f, s0+(.02 if fl[0] else 0), s1-(.02 if fl[1] else 0), low+hd/2+.004, (False, False), 0, False)); w = .20; mt = 'galvan' if kind in ('store', 'work') else G_
                for a_, b_, fl_ in ((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)):
                    pass
                C = [A([0, 0, z])*hd/2+cr*y*w for y, z in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; Q = [[p+c for c in C] for p in P]; m.grid(Q, mt); m.grid(Q, mt, flip=True); [m.quads([[P[i]+c for c in C[:4]][::e] for e in (1, -1)], mt) for i in (0, -1)]
                for u in np.arange(s0+1.2, s1-.1, 1.2): p = A((*f(u), H(f(u)[0])-low-hd/2-.004)); lo, hi = p-ax*.016-cr*(w+.012)-A([0, 0, hd/2+.008]), p+ax*.016+cr*(w+.012)+A([0, 0, hd/2]); m.box(np.minimum(lo, hi), np.maximum(lo, hi), mt)
                for u in np.arange(s0+.8, s1-.4, 2.4): p = A((*f(u), H(f(u)[0])-low-hd-.006)); m.lathe([(0, -.050), (.030, -.050), (.040, -.045), (.055, -.022), (.075, -.006), (.078, 0), (0, .004)], W_, tuple(p), 14); m.lathe([(0, -.0515), (.026, -.0515), (.026, -.049)], 'black', tuple(p), 12)
                n_ += 1
        # conduits from the tray to the lamps (same grid as gen_level.lamps)
        nx, ny = max(1, round(L/4.2)), max(1, round((r['y1']-r['y0'])/4.2))
        for i in range(nx):
            x = r['x0']+(i+.5)*L/nx; y1_ = [r['y0']+(j+.5)*(r['y1']-r['y0'])/ny for j in range(ny)]; lim = float(min(hin(x, H(x)-.05), hin(x, H(x)-.5)))-.75
            a, b = max(min(y1_), -lim), min(max(y1_), lim); e = (r['y0']+T if not r['hullP'] else -lim) if (s_ if along else -1) > 0 else (r['y1']-T if not r['hullS'] else lim); a, b = min(a, e), max(b, e)
            for p in rect_minus((x-.02, a, x+.02, b), CUT[up]):
                if p[3]-p[1] > .2: m.cyl((x, p[1], H(x)-.014), (x, p[3], H(x)-.014), .009, steel, 6, caps=False)
    return n_
