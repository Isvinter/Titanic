"""Rule-based furnishing of all rooms and placement of deck equipment. build(rooms, struct, lamps) -> props dict, extra lamps."""
import collections, functools, json, pathlib
import numpy as np
from scipy.ndimage import label
import gen_ship as G, catalog, covers as slept, props, signs
from gen_mesh import half, bw, ports, WHWIN
ROOT = G.ROOT; LIB = catalog.LIB; FT = .3048; ft = lambda f: (425-f)*FT; r3 = lambda v: round(float(v), 3)
D = json.loads((ROOT/'Data/rooms.json').read_text()); Z = D['decks']; AT = collections.defaultdict(list)
FLOOR, UPON = [], []                                                    # what stands on the deck; (thing, what it stands on)
def put(n, x, y, z, yaw=0, pitch=0, roll=0, s=1):
    t = [r3(x), r3(y), r3(z), r3(yaw % 360), r3(pitch), r3(roll), r3(s)]
    while len(t) > 4 and t[-1] == (1 if len(t) == 7 else 0): t.pop()
    AT[n].append(t); return t
VAR = dict(rug=('rug', 'rug2', 'rug3'), chair_mah=('chair_mah', 'chair_mah2', 'chair_mah3'), coat_rail=('coat_rail', 'coat_rail2'), wine=('wine', 'wine', 'wine2', 'wine3'), glasses=('glasses', 'glasses2', 'glasses3'), wicker=('wicker', 'wicker2'), notice=('notice', 'notice2'), cap=('cap', 'cap2'), teddy=('teddy', 'teddy2'), shelf_linen=('shelf_linen', 'shelf_linen2'), files=('files', 'files2'), frame=('frame', 'frame2', 'frame3', 'frame4', 'frame5'), newspaper=('newspaper', 'newspaper2'), letters=('letters', 'letters2'), hat_lady=('hat_lady', 'hat_lady2', 'hat_lady3'), bundle=('bundle', 'bundle2', 'bundle3'), linen_stack=('linen_stack', 'linen_stack2'), telegram=('telegram', 'telegram2'), hatbox=('hatbox', 'hatbox2', 'hatbox3'), carpetbag=('carpetbag', 'carpetbag2'), flowers=('flowers', 'flowers2', 'flowers3'), sea_chest=('sea_chest', 'sea_chest2'), sofa=('sofa', 'sofa3', 'sofa2'), armchair=('armchair', 'armchair2'), armchair_red=('armchair_red', 'armchair_red', 'armchair_red2'), stool=('stool', 'stool', 'stool2'), chaise=('chaise', 'chaise2'), bookcase=('bookcase', 'bookcase2', 'bookcase3'), books=('books', 'books3'), books2=('books2', 'books4'), bottle=('bottle', 'bottle3', 'bottle2', 'bottle4', 'bottle5'), vest=('vest', 'vest2'), laundry=('laundry', 'laundry2'), bed_brass=('bed_brass2', 'bed_brass', 'bed_brass3', 'bed_brass2', 'bed_brass'), bed_single=('bed_single2', 'bed_single'), berth2=('berth4', 'berth2', 'berth3', 'berth4'), berth_box=('berth_box2', 'berth_box'), bunk=('bunk3', 'bunk', 'bunk2', 'bunk4', 'bunk3'), trunk=('trunk2', 'trunk3', 'trunk', 'trunk4'), crate=('crate2', 'crate3', 'crate', 'crate4', 'crate5'), shelf=('shelf', 'shelf2', 'shelf3'), boots=('boots', 'boots2', 'boots', 'boots3', 'boots'), suitcase=('suitcase', 'suitcase2', 'suitcase3', 'suitcase2'), towels=('towels', 'towels', 'towels2'))
BASE = {v: k for k, V in VAR.items() for v in V}; BASE.update(sofa_blue='sofa', sofa_blue2='sofa', armchair_blue='armchair_red', armchair_blue2='armchair_red', palm_stand='kentia', palm_stand2='kentia', rug_hall='rug', rug_hall2='rug')
def variant(n, x, y, own={}): V = own.get(n) or VAR.get(n); return V[int(abs(x*7.3+y*3.1)*10) % len(V)] if V else n      # the same thing in several makes, chosen by its place
@functools.lru_cache(None)
def shape(n): P = LIB[n][0]().arrays()[0]; return P, float(P[..., 2].min()), float(P[..., 2].max())
@functools.lru_cache(None)
def top(n, x, y):                                                      # height of a fitting's upper surface over a point of its footprint
    P = shape(n)[0]; a, b, c = P[:, 0], P[:, 1], P[:, 2]; d = (b[:, 1]-c[:, 1])*(a[:, 0]-c[:, 0])+(c[:, 0]-b[:, 0])*(a[:, 1]-c[:, 1]); ok = abs(d) > 1e-9; d = np.where(ok, d, 1)
    u = ((b[:, 1]-c[:, 1])*(x-c[:, 0])+(c[:, 0]-b[:, 0])*(y-c[:, 1]))/d; v = ((c[:, 1]-a[:, 1])*(x-c[:, 0])+(a[:, 0]-c[:, 0])*(y-c[:, 1]))/d; k = ok & (u >= -1e-6) & (v >= -1e-6) & (u+v <= 1+1e-6); return float((u*a[:, 2]+v*b[:, 2]+(1-u-v)*c[:, 2])[k].max()) if k.any() else 0.
def leaves(e):                                                         # room into which a door swings and the boxes of its open leaves (as in ATitanicShip::BuildDoors)
    if e['kind'] in ('open', 'wtd'): return None
    a, b = D['rooms'][e['a']], D['rooms'][e['b']]; f = lambda t: 4 if 'spiral' in t else 2 if 'stair' in t or t.startswith('hall') else 3 if t in ('corr', 'scotland_road') else 1
    v, u = ('x', 'y') if e['axis'] == 'x' else ('y', 'x'); mid = lambda r: (r[v+'0']+r[v+'1'])/2; ra, rb = f(a['type']), f(b['type']); low = e['axis'] == 'x' if ra == rb else (ra < rb) == (mid(a) < e[v])
    n = 2 if e['w'] > 1.3 else 1; lw = e['w']/n; c = e[v]-(lw/2 if low else -lw/2); out = []
    for k in range(n): h = e[u]-(-1 if k else 1)*e['w']/2; out.append((c-lw/2, h-.04, c+lw/2, h+.04) if v == 'x' else (h-.04, c-lw/2, h+.04, c+lw/2))
    return (a if (mid(a) < e[v]) == low else b)['id'], out
class Room:
    def __init__(s, r, doors, stairs, ladders, ends=()):
        s.r = r; s.z0 = Z[r['deck']]; s.q = np.random.default_rng(r['id']+7); T = .06; s.x0, s.x1 = r['x0']+T, r['x1']-T; s.occ = []; s.log = []; s.solid = []; s.tg = []; s.kids = {}; s.hung = []; s.dw = []; s.lad = ladders; top = min(r['h'], 1.9)
        if (r['hullP'] or r['hullS']) and s.x1-s.x0 > 3:               # rooms tapering towards stem or stern: keep the part that gives the largest rectangle
            X = np.linspace(s.x0, s.x1, 25); z = s.z0+G_sheer(X); hb = np.maximum(0, bw(r['deck'], X)-.5 if r['deck'] in ('A', 'BOAT') else np.minimum(half(X, z), half(X, z+top))-.42); lo = -hb if r['hullP'] else np.full(25, r['y0']); hi = hb if r['hullS'] else np.full(25, r['y1'])
            A_, i, j = max(((X[j]-X[i])*max(0, hi[i:j+1].min()-lo[i:j+1].max()), i, j) for i in range(24) for j in range(i+1, 25))
            if A_ > 1.12*(s.x1-s.x0)*max(0, hi.min()-lo.max()): s.end = {k: (x, float(max(lo[a], r['y0']+T)), float(min(hi[a], r['y1']-T))) for k, x, a, b in (('A', s.x0, 0, i), ('F', s.x1, 24, j)) if a != b}; s.x0, s.x1 = float(X[i]), float(X[j])      # end: the bulkhead beyond that part, with its breadth
        def edge(sg):                                                  # usable half breadth: narrowest point of the lining over furniture height
            xs = np.linspace(s.x0, s.x1, 5); z = s.z0+G_sheer(xs); return min(float((bw(r['deck'], xs)-.1 if r['deck'] in ('A', 'BOAT') else np.minimum(half(xs, z), half(xs, z+top))-.42).min()), 99)
        s.y0 = -edge(-1) if r['hullP'] else r['y0']+T; s.y1 = edge(1) if r['hullS'] else r['y1']-T
        for d in doors:
            w = d['w']/2+.12; big = .75 if d['kind'] == 'open' else 1.0; s.occ.append((d['x']-big, d['y']-w, d['x']+big, d['y']+w) if d['axis'] == 'x' else (d['x']-w, d['y']-big, d['x']+w, d['y']+big)); s.tg.append((d['x'], d['y'])); s.dw.append((d['axis'], d['x'], d['y'], d['w']/2+.14, d['kind']))
            if d.get('face') and d['face']*((r['x0']+r['x1'])/2-d['x']) > 0:      # bulkhead door on rails before this wall: nothing hangs or stands in its way
                f, k = d['face'], d['slide']; s.dw.append((d['axis'], d['x'], d['y']+k*(d['w']/2+.06), d['w']*(1 if k else .5)+.16, 'open')); k and s.solid.append((min(d['x'], d['x']+f*.30), d['y']-d['w']/2+min(0, k*d['w'])-.06, max(d['x'], d['x']+f*.30), d['y']+d['w']/2+max(0, k*d['w'])+.06))
            if (lf := leaves(d)) and lf[0] == r['id']: s.solid += lf[1]         # the open leaf stands in this room
        for t in stairs:                                               # landings before the first and behind the last step stay free
            st = t['kind'] in ('stair_out', 'edge_f', 'edge_a') or (t['kind'] == 'stair' and t['y1']-t['y0'] <= 1.7); s.solid.append((t['x0'], t['y0'], t['x1'], t['y1'])); s.occ.append((t['x0']-(1.4 if t['kind'] != 'grand' else 2.2), t['y0']-.5, t['x1']+(1.4 if st else .25), t['y1']+.5)); t['kind'] not in ('grand', 'ladder') and s.occ.extend([(t['x0']-1.3, t['y0']-1.0, t['x0']+.1, t['y1']+1.0), (t['x1']-.1, t['y0']-1.0, t['x1']+1.3, t['y1']+1.0)])   # room to turn at both ends
        for l in ladders: s.occ.append((l['x']-1.1, l['y']-.6, l['x']+.4, l['y']+.6))
        for x, y in ends: s.occ.append((x-.4, y-.4, x+.4, y+.4)); s.tg.append((x, y))
    end = {}; own = {}                                                           # makes used in this room instead of those in VAR
    L = property(lambda s: s.x1-s.x0); W = property(lambda s: s.y1-s.y0); cx = property(lambda s: (s.x0+s.x1)/2); cy = property(lambda s: (s.y0+s.y1)/2)
    def z(s, x): return s.z0+float(G_sheer(x))
    def side(s, k): return s.end[k] if k in s.end else {'P': (s.y0, s.x0, s.x1), 'S': (s.y1, s.x0, s.x1), 'A': (s.x0, s.y0, s.y1), 'F': (s.x1, s.y0, s.y1)}[k]      # place of a wall, extent along it
    def free(s, b, beyond=False): return (beyond or b[0] >= s.x0-.01 and b[1] >= s.y0-.01 and b[2] <= s.x1+.01 and b[3] <= s.y1+.01) and all(b[2] <= o[0]+.005 or b[0] >= o[2]-.005 or b[3] <= o[1]+.005 or b[1] >= o[3]-.005 for o in s.occ)
    def at(s, n, x, y, yaw=0, pad=.0, dz=0, jitter=0, force=False, fp=None, beyond=False):
        d, w = fp or LIB[n][3]; k = int(round(yaw/90)) % 2; a, b = (w, d) if k else (d, w); bx = (x-a/2-pad, y-b/2-pad, x+a/2+pad, y+b/2+pad)
        if pad: bx = (max(bx[0], min(s.x0, x-a/2)), max(bx[1], min(s.y0, y-b/2)), min(bx[2], max(s.x1, x+a/2)), min(bx[3], max(s.y1, y+b/2)))
        if not force and not s.free(bx, beyond): return False
        if not force and any(bx[0] < q[2] and bx[2] > q[0] and bx[1] < q[3] and bx[3] > q[1] and q[4] < shape(n)[2]-.02 and q[5] > dz for q in s.hung): return False      # nothing tall in front of what hangs there
        n = variant(n, x, y, s.own)
        s.occ.append((x-a/2, y-b/2, x+a/2, y+b/2)); t = put(n, x, y, s.z(x)+dz, yaw+jitter*s.q.uniform(-1, 1)); abs(dz) < .03 and FLOOR.append(t); s.log.append((n, AT[n][-1], (x-a/2, y-b/2, x+a/2, y+b/2), (LIB[n][1] == 0 or LIB[n][1] >= 3 and (n in trimmings.BULKY or s.L*s.W) < (45 if s.r['type'] in ('baggage', 'verandah', 'cargo') else 999 if s.r['type'] in ('grand_stair', 'aft_grand_stair') else 75)) and dz < 1 and LIB[n][4])); return True   # in cabins loose pieces count as obstacles too
    def on(s, n, dx=0, dy=0, yaw=0, jitter=0, dz=.004):                 # on top of the piece placed last, in its own axes
        if not s.log: return False
        m, t = s.log[-1][:2]; a = np.radians(t[3] if len(t) > 3 else 0); x, y = t[0]+dx*np.cos(a)-dy*np.sin(a), t[1]+dx*np.sin(a)+dy*np.cos(a); h = max([top(m, round(dx, 3), round(dy, 3))]+[slept.high(k, dx, dy) for k in slept.of(m, t[0], t[1])]); n = variant(n, x, y, s.own)
        UPON.append((put(n, x, y, t[2]+h+dz, (t[3] if len(t) > 3 else 0)+yaw+jitter*s.q.uniform(-1, 1)), t)); s.kids.setdefault(id(t), []).append((n, AT[n][-1])); return True
    def drop(s, e):
        n, t, b, _ = e; AT[n].remove(t); s.log.remove(e); s.occ.remove(b); [AT[m].remove(k) for m, k in s.kids.pop(id(t), [])]
    def plan(s, R=.30, c=.1):
        nx, ny = max(1, int(s.L/c)+1), max(1, int(s.W/c)+1); X, Y = np.meshgrid(s.x0+np.arange(nx)*c, s.y0+np.arange(ny)*c, indexing='ij'); f = (X >= s.x0+R-.12) & (X <= s.x1-R+.12) & (Y >= s.y0+R-.12) & (Y <= s.y1-R+.12)
        for b in s.solid: f &= ~((X > b[0]-R) & (X < b[2]+R) & (Y > b[1]-R) & (Y < b[3]+R))
        return X, Y, f, lambda b: (X > b[0]-R) & (X < b[2]+R) & (Y > b[1]-R) & (Y < b[3]+R), lambda x, y: (min(nx-1, max(0, int(round((x-s.x0)/c)))), min(ny-1, max(0, int(round((y-s.y0)/c)))))
    def region(s, f, idx):                                             # common free region of all targets, 0 cells if they are cut off from each other
        lab, n = label(f); hit = None
        for i, j in idx: w = lab[max(0, i-6):i+7, max(0, j-6):j+7]; k = set(np.unique(w[w > 0])); hit = k if hit is None else hit & k
        return max(((lab == k).sum() for k in hit), default=0) if hit else 0
    def ensure_paths(s, targets, area=None, heavy=False):                       # every door, stair foot and ladder stays connected and leads into the room; blocking pieces go
        X, Y, f0, box, ix = s.plan(); idx = [ix(x, y) for x, y in targets]; gone = 0; free = f0.sum()
        if not free: return 0
        lab, _ = label(f0); main = np.bincount(lab[lab > 0]).argmax(); idx = [(i, j) for i, j in idx if (lab[max(0, i-6):i+7, max(0, j-6):j+7] == main).any()]   # targets that the bare room cannot connect (sloping side) do not count
        if not idx: return 0
        need = min(free*(.42 if not heavy else .25), 90 if area is None else area, .9*(lab == main).sum())
        while True:
            B = [e for e in s.log if e[3] or heavy and LIB[e[0]][1] >= 8 and e[1][2]-s.z(e[1][0]) < .3]; M = [box(e[2]) for e in B]; f = f0 & ~np.any(M, axis=0) if M else f0; have = s.region(f, idx)
            if have >= need or not B: return gone
            best = None                                                # the one piece whose removal opens the way
            for k in range(len(B)-1, -1, -1):
                g = s.region(f0 & ~np.any(M[:k]+M[k+1:], axis=0) if len(M) > 1 else f0, idx)
                if g > have+4 and (best is None or g > best[0]): best = (g, k)
                if g >= need: break
            s.drop(B[best[1] if best else -1]); gone += 1
    def rib(s, n, gap): return max(gap, .115) if s.r['sty'] == 's' and shape(n)[2] > .95 and not n.startswith(('wardrobe', 'locker', 'screen', 'cubicle', 'sack', 'mail')) else gap      # tall things with an open back or a mirror stand in front of the wall stiffeners
    def near(s, n, px, py, walls='PSAF', gap=.02, far=False, pad=0, spread=0):  # free place at a wall closest to (or farthest from) a point
        d, w = LIB[n][3]; C = []; gap = s.rib(n, gap)
        for k in walls:
            at, lo, hi = s.side(k)
            for u in np.arange(lo+w/2+.02, hi-w/2-.01, .1): x, y, yaw = {'P': (u, at+d/2+gap, 90), 'S': (u, at-d/2-gap, 270), 'A': (at+d/2+gap, u, 0), 'F': (at-d/2-gap, u, 180)}[k]; C.append(((-1 if far else 1)*np.hypot(x-px, y-py)+spread*s.q.random(), x, y, yaw, k in s.end))
        return any(s.at(n, x, y, yaw, pad, beyond=e) for _, x, y, yaw, e in sorted(C))
    def flat(s, n, k, hi=False, gap=.03, front=False):                  # bed or berth lengthwise along wall k, head in the low or high corner; front: open side fixed by the wall
        l, w = LIB[n][3]; e = 1 if hi else 0
        if k in 'PS': x, y = (s.x1-l/2-gap if e else s.x0+l/2+gap), (s.y0+w/2+gap if k == 'P' else s.y1-w/2-gap); yaw = (0 if k == 'P' else 180) if front else 180*e
        else: x, y = (s.x0+w/2+gap if k == 'A' else s.x1-w/2-gap), (s.y1-l/2-gap if e else s.y0+l/2+gap); yaw = (270 if k == 'A' else 90) if front else 90+180*e
        return s.at(n, x, y, yaw)
    def hang(s, n, walls='AFPS', z=1.45, pick='mid', gap=.0, over=False, tol=99, deep=False):    # on the wall: clear of doors, of what hangs there already and of furniture as tall as it
        d, w = LIB[n][3]; _, lo_, hi_ = shape(n); lo_ += z; hi_ += z; h = s.r['h']
        if hi_ > h+.02: return False
        for k in walls:
            side = (k == 'P' and s.r['hullP']) or (k == 'S' and s.r['hullS'])
            if (side or k in s.r.get('glass', '')) and not deep: continue
            at, lo, hi = s.side(k); c = np.arange(lo+w/2+.03, hi-w/2-.02, .1)
            if not len(c): continue
            c = c[np.argsort(abs(c-(lo+hi)/2))] if pick == 'mid' else s.q.permutation(c) if pick == 'any' else c[np.argsort(abs(c-pick))]
            if tol < 99: c = c[abs(c-pick) < tol]
            rib = s.r['sty'] == 's'                                    # stiffeners every .9 m (gen_mesh.wall): hang between them, wide things in front of them
            if rib and w < .76: c = c[abs(np.mod(c, .9)-.45) < .45-w/2-.045]
            out = max(gap, .115) if rib and w >= .76 else gap if rib else gap+.018   # in front of the panel mouldings
            if side: out = -.13                                        # the deep case bridges the gap to the lining
            for u in c:
                x, y, yaw = {'P': (u, at-.02+out, 90), 'S': (u, at+.02-out, 270), 'A': (at-.02+out, u, 0), 'F': (at+.02-out, u, 180)}[k]; b = (x-w/2, y-d, x+w/2, y+d) if k in 'PS' else (x-d, y-w/2, x+d, y+w/2); hit = lambda q, e=0.: b[2]+e*(k == 'A') > q[0]+.01 and b[0]-e*(k == 'F') < q[2]-.01 and b[3]+e*(k == 'P') > q[1]+.01 and b[1]-e*(k == 'S') < q[3]-.01      # e: room left in front
                if any(abs((dx if k in 'PS' else dy)-u) < w/2+dw and abs((dy if k in 'PS' else dx)-(y if k in 'PS' else x)) < .3+gap and (lo_ < 2.1 or kd == 'open') for ax, dx, dy, dw, kd in s.dw): continue
                if any(hit(q) and q[4] < hi_ and q[5] > lo_ for q in s.hung) or any(hit(e[2], 0 if deep else .22) and shape(e[0])[2] > lo_+(.25 if deep else .02) for e in s.log) or any(hit(q) for q in s.solid) or any(np.hypot(x-c[0], y-c[1]) < w/2+.20 and c[2]-s.z(x)+shape(m)[2] > lo_ for v in s.kids.values() for m, c in v if m in ('table_lamp', 'oil_lamp', 'flowers', 'flowers2', 'flowers3')): continue      # nor coats into lampshades
                put(variant(n, x, y, s.own), x, y, s.z(x)+z, yaw); s.hung.append((*b, lo_, hi_)); return True
        return False
    def wall(s, n, walls='PSAF', order='any', gap=.02, dz=0, pad=0):    # P port, S starboard, A aft, F forward wall
        d, w = LIB[n][3]
        gap = s.rib(n, gap)
        if n.startswith('kentia') and min(s.L, s.W) > 3: gap = .32; w += .6    # room for the leaves
        for k in walls:
            at, lo, hi = s.side(k); c = np.arange(lo+w/2+.02, hi-w/2-.01, .1)
            if not len(c): continue
            if order == 'mid': c = c[np.argsort(abs(c-(lo+hi)/2))]
            elif order == 'end': c = c[::-1]
            elif order == 'any': c = s.q.permutation(c)
            for u in c:
                x, y, yaw = {'P': (u, at+d/2+gap, 90), 'S': (u, at-d/2-gap, 270), 'A': (at+d/2+gap, u, 0), 'F': (at-d/2-gap, u, 180)}[k]
                if s.at(n, x, y, yaw, pad, dz, beyond=k in s.end): return (x, y, yaw)
        return None
    def grid(s, n, dx, dy, fn=None, m=.5, yaw=0, on=()):                      # regular pattern over the free area
        N = n if isinstance(n, tuple) else (n,); d, w = np.max([LIB[k][3] for k in N], 0); nx, ny = max(1, int((s.L-2*m+dx-d)/dx)), max(1, int((s.W-2*m+dy-w)/dy)); c = 0      # several names: one after the other
        for i in range(nx):
            for j in range(ny):
                x, y = s.cx+(i-(nx-1)/2)*dx, s.cy+(j-(ny-1)/2)*dy
                if s.at(N[(i*3+j) % len(N)], x, y, yaw): c += 1; on and s.on(on[s.q.integers(len(on))], jitter=40); fn and fn(x, y)
        return c
APPL = ('egg_boiler', 'cutlery', 'slicer', 'moulds', 'toaster')
def G_sheer(x): x = np.asarray(x, float); return np.where(x > 10, 3.96*np.maximum(0, (x-10)/119.5)**2, 1.52*np.maximum(0, (-x-30)/99.5)**2)
def off(s, n, x, y, dx, dy, yaw, a): c, k = np.cos(np.radians(a)), np.sin(np.radians(a)); return s.at(n, x+dx*c-dy*k, y+dx*k+dy*c, yaw+a, jitter=4)
def seat_table(s, tab, ch, x, y, sides=2, long=1.9):                   # chairs along the long sides (table axis x)
    n = 3 if long > 1.8 else 2
    for i in range(n):
        for sg in (-1, 1): s.at(ch, x+(i-(n-1)/2)*(long-.7)/max(1, n-1), y+sg*.78, 270 if sg > 0 else 90, jitter=6)
WT = dict(bed_brass=6, bed_single=5, berth2=6, berth_box=4, bunk=5, washstand=4, washstand1=4, wardrobe=4, wardrobe1=3.5, sofa=3, dressing_table=3, desk=3, chaise=3, bedside=1.5, heater=1, armchair=1, armchair_red=1, stool=.6, stool3=.6, table_tea=1, trunk=.7, wardrobe_trunk=1, sea_chest=1, cot=1)
def trials(s, plan, n=9, area=1.1):
    """Tries several arrangements and keeps the best: complete, every piece within reach, room to move."""
    X, Y, f0, box, ix = s.plan(.28); idx = [ix(x, y) for x, y in s.tg] or [ix(s.cx, s.cy)]; best = None; o0 = list(s.occ)
    for k in range(n):
        AT.clear(); s.log, s.occ, s.kids, s.q = [], list(o0), {}, np.random.default_rng(s.r['id']*31+k); full = plan(s); f = f0.copy(); [f.__iand__(~box(e[2])) for e in s.log if e[3]]; lab, _ = label(f); hit = None
        for i, j in idx: w = lab[max(0, i-6):i+7, max(0, j-6):j+7]; v = set(np.unique(w[w > 0])); hit = v if hit is None else hit & v
        R_ = max(((lab == v) for v in hit or ()), key=lambda m: m.sum(), default=np.zeros_like(f)); A_ = R_.sum()*.01; sc = min(A_, 2.2)*2-(12 if A_ < area else 0)
        for e in s.log: b = e[2]; g = R_ & (X > b[0]-.62) & (X < b[2]+.62) & (Y > b[1]-.62) & (Y < b[3]+.62); sc += WT.get(BASE.get(e[0], e[0]), .4)*(1 if g.any() else -.3)
        if best is None or sc > best[0]: best = (sc, {n: list(v) for n, v in AT.items()}, s.log, s.occ, s.kids)
    AT.clear(); AT.update({n: list(v) for n, v in best[1].items()}); _, _, s.log, s.occ, s.kids = best; s.q = np.random.default_rng(s.r['id']+99)
    keep = {id(t) for v in AT.values() for t in v}; return keep
def cabin(s, cls):
    q0 = np.random.default_rng(s.r['id']*7+3); p, p2, p3 = q0.random(3); A_ = s.L*s.W; suite = s.r['type'] in ('suite', 'captain'); dx, dy = s.tg[0] if s.tg else (s.cx, s.cy)
    def beds(n, front=False, tries=8):                                 # corners, the ones away from the door first
        C = [(k, h) for k in 'PSAF' for h in (False, True)]; l = LIB[n][3][0]; pos = lambda k, h: ((s.x1-l/2 if h else s.x0+l/2), s.y0 if k == 'P' else s.y1) if k in 'PS' else (s.x0 if k == 'A' else s.x1, (s.y1-l/2 if h else s.y0+l/2)); C.sort(key=lambda c: -np.hypot(pos(*c)[0]-dx, pos(*c)[1]-dy)-1.6*s.q.random()); return any(s.flat(n, k, h, front=front) for k, h in C[:tries])
    def head(): n, t = s.log[-1][:2]; a = np.radians(t[3] if len(t) > 3 else 0); l = LIB[n][3][0]/2-.25; return t[0]-l*np.cos(a), t[1]-l*np.sin(a)
    def one(s):
        q = s.q
        if beds('bed_brass' if A_ > 8.5 or suite else ('bed_single' if p < .6 else 'berth_box'), front=A_ <= 8.5 and not suite and p >= .6) or beds('bed_single'):
            hx, hy = head(); p2 < .10 and s.on('teddy', -.45, .15, 20); .1 < p2 < .22 and s.on('books2', .1, .1, 30); .3 < p2 < .38 and s.on('carpetbag', .45, 0, 90)
            s.near('bedside', hx, hy) and s.on('table_lamp' if p3 < .7 else 'books2', -.04, .05) and (p < .5 and s.on('frame', .02, -.13, -15))
        A_ > 15 and beds('bed_single' if p3 < .55 or suite else 'berth2', front=not (p3 < .55 or suite)); s.near('washstand' if A_ > 8 else 'washstand1', dx, dy, spread=2) and jug(s); s.near('wardrobe' if A_ > 9.5 else 'wardrobe1', dx, dy, spread=2.2) and (s.on('vest', .0, -.25, 4), A_ > 9.5 and s.on('vest' if p < .5 else 'hatbox', 0, .25, -5))
        if A_ > 10.5: s.near('sofa' if p2 < .8 else 'chaise', s.cx, s.cy, far=True, spread=2)
        if A_ > 12.5 or p3 > .8:
            if p < .55:
                if s.near('dressing_table', s.cx, s.cy, far=True, spread=2): s.on('flowers' if p2 < .4 else 'frame', .05, .38); s.on('books2' if p3 < .3 else 'jug' if p3 > .8 else 'glasses', .08, -.36); t = s.log[-1][1]; a = np.radians(t[3] if len(t) > 3 else 0); s.at('stool', t[0]+.52*np.cos(a), t[1]+.52*np.sin(a), t[3] if len(t) > 3 else 0, jitter=10)
            elif s.near('desk', s.cx, s.cy, far=True, spread=2): s.on('letters', .06, 0); s.on('table_lamp', -.12, .42); s.on('frame' if p2 < .5 else 'books', -.1, -.42); t = s.log[-1][1]; a = np.radians(t[3] if len(t) > 3 else 0); s.at('chair_mah', t[0]+.66*np.cos(a), t[1]+.66*np.sin(a), (t[3] if len(t) > 3 else 0)+180, jitter=14)
        s.near('heater', s.cx, s.cy, spread=1.5) if p3 < .7 else None
        if A_ > 11: s.near('armchair_red' if p < .4 else 'armchair' if p < .8 else 'wicker', s.cx, s.cy, spread=1.5)
        if A_ > 16: loose(s, 'table_tea') and s.on('tea_tray' if p2 < .3 else 'flowers' if p2 < .7 else 'books')
        k = q.integers(5); s.near('trunk' if k < 2 else 'wardrobe_trunk' if k == 2 and A_ > 12 else 'suitcase', dx, dy, spread=3); p2 > .6 and s.near('suitcase' if p < .5 else 'carpetbag', dx, dy, spread=3); s.near('boots', s.cx, s.cy, spread=3); p3 > .75 and s.near('hatbox', dx, dy, spread=3); suite and p2 > .5 and s.near('screen', s.cx, s.cy, far=True, spread=2); suite and p < .15 and loose(s, 'cot')
    def two(s):
        beds('berth2', True); A_ > 9 and beds('berth2', True); s.near('washstand1' if A_ < 9 else 'washstand', dx, dy, spread=2.5) and jug(s); s.near('wardrobe1', dx, dy, spread=2.5) and s.on('vest', 0, 0, 3)
        A_ > 8.5 and s.near('sofa', s.cx, s.cy, far=True, spread=2); s.near('stool', s.cx, s.cy, spread=2); p < .7 and s.near('suitcase', dx, dy, spread=3); p2 < .35 and s.near('carpetbag', dx, dy, spread=3); p3 < .3 and s.near('trunk', dx, dy, spread=3); s.near('boots', s.cx, s.cy, spread=3); A_ > 12 and s.near('desk', s.cx, s.cy, far=True, spread=2) and (s.on('letters', .06, 0), s.on('books', -.08, .4))
    def three(s):
        for _ in range(1 if A_ < 5.5 else 2 if A_ < 10 else 3 if A_ < 15 else 4): beds('bunk')
        p < .2 and s.log and s.on('teddy', -.3, 0, 40); s.near('washstand1', dx, dy, spread=2.5) or s.near('basin', dx, dy, spread=2.5); s.near('stool3', s.cx, s.cy, spread=2)
        for n, u in (('suitcase', .8), ('carpetbag', .45), ('sack', .35), ('sea_chest', .3), ('basket', .3), ('vest', .6), ('boots', .9)): q0.random() < u and s.near(n, s.cx, s.cy, spread=3)
    trials(s, (one, two, three)[cls-1])
    if cls == 1 and p3 > .3:                                           # bedside rug
        for n, t, b, _ in list(s.log):
            if not n.startswith('bed_'): continue
            lx = b[2]-b[0] > b[3]-b[1]; cx, cy = (b[0]+b[2])/2, (b[1]+b[3])/2; o = ((b[3]-b[1]) if lx else (b[2]-b[0]))/2+.58; x, y = (cx, cy+(o if s.cy > cy else -o)) if lx else (cx+(o if s.cx > cx else -o), cy); hx, hy = (1.05, .52) if lx else (.52, 1.05)
            if s.x0 < x-hx and x+hx < s.x1 and s.y0 < y-hy and y+hy < s.y1 and not any(x-hx < c[2] and x+hx > c[0] and y-hy < c[3] and y+hy > c[1] for c in s.solid): FLOOR.append(put(variant('rug', x, y), x, y, s.z(x)+.004, 0 if lx else 90))
    # small things of the people who live here
    r5 = np.random.default_rng(s.r['id']*13+5); u = r5.random(8); had = {e[0] for e in s.log}
    if cls == 1:
        for n, t, b, _ in list(s.log):
            if n == 'dressing_table' and u[0] < .8: s.log.append((n, t, b, 0)); s.on('brush_set', .05, .02) ; s.log.pop()
            if n == 'dressing_table' and u[6] > .7: lay(s, (n, t, b, 0), 'jewel_box', 12, 20)
            if n in ('desk', 'sofa') and u[1] < .35: lay(s, (n, t, b, 0), 'newspaper', 12, 25); u[1] = 1
            if n == 'table_tea' and u[2] < .4: lay(s, (n, t, b, 0), 'jewel_box' if u[3] < .3 else 'pipe_set', 12)
    u[4] < (.6 if cls == 1 else .35) and s.near('slippers', s.cx, s.cy, spread=3); u[5] < .16 and s.near('doll' if u[6] < .5 else 'toy_top', s.cx, s.cy, spread=2); cls == 1 and A_ > 13 and u[7] < .08 and s.near('pram', dx, dy, spread=2); cls == 1 and u[7] > .6 and s.near('umbrellas', dx, dy, spread=1)
    # on the walls: coats, towels, pictures, notices, curtains at the ports
    if cls == 1: s.hang(f'pic{(0, 1, 2, 3, 4, 5, 6, 7, 16, 17, 18, 19)[q0.integers(12)]}', q0.permutation(list('AFPS')), 1.25, 'any') and A_ > 13 and s.hang(f'pic{(0, 1, 2, 3, 4, 5, 6, 7, 16, 17, 18, 19, 8, 9, 20, 21)[q0.integers(16)]}', q0.permutation(list('AFPS')), 1.25, 'any'); s.hang(('coat', 'coat2', 'coat3')[q0.integers(3)], 'AFPS', 1.75, dx if abs(s.cx-dx) < s.L/2-.3 else dy)
    elif cls == 2: s.hang('hooks', 'AFPS', 1.7, 'any'); s.hang(('coat', 'coat2', 'coat3')[q0.integers(3)], 'AFPS', 1.75, 'any'); p < .3 and s.hang('pic15', 'AFPS', 1.45, 'any')
    else: s.hang('hooks', 'AFPS', 1.7, 'any'); s.hang('coat' if p < .5 else 'coat2', 'AFPS', 1.7, 'any'); p2 < .4 and s.hang('coat2', 'AFPS', 1.7, 'any'); p < .25 and s.hang('pic11' if p2 < .5 else 'pic10', 'AFPS', 1.30, 'any')
    s.hang('towels', 'AFPS', 1.35, 'any'); cls < 3 and drapes(s, ('curtains_l', 'curtains_g', 'curtains_l')[s.r['id'] % 3] if cls == 1 else 'curtains_l')
def drapes(s, n):                                                      # curtains at the ports of the ship's side
    for sg, k in ((-1, 'hullP'), (1, 'hullS')):
        if not s.r[k]: continue
        for p in ports(s.r):
            x, z = p[0], s.z(p[0]); zt = z+min(p[1]+p[3]+.10, s.r['h']-.10); y = float(min(half(x, zt)-.27, half(x, zt-.65)-.13)); big = p[2] > .3
            if y > 1.3: put(('curtains' if n == 'curtains_l' else n) if big else 'curtains_l', x, sg*y, zt, -90*sg)
def scuttles(R):                                                       # the brass fittings of all round ports, set square to the plating
    for r in R:
        cased = [t for t in AT.get('win_dining', []) if r['type'] in ('dining1', 'reception')]      # leaded windows stand before most of the ports there
        for sg, k in ((-1, 'hullP'), (1, 'hullS')):
            for p in ports(r) if r.get(k) else ():
                x = p[0]; z = Z[r['deck']]+float(G_sheer(x))+p[1]; y = float(half(x, z)); e = .05
                if not p[4] or y <= 1.2 or any(abs(t[0]-x) < 1. and t[1]*sg > 0 and abs(t[2]-z) < 2 for t in cased): continue
                n = np.array([-(half(x+e, z)-half(x-e, z))/(2*e), 1, -(half(x, z+e)-half(x, z-e))/(2*e)], float); n /= np.linalg.norm(n); C = np.array([x, y-.24, z])-n*.006; h = int(abs(x*17.3+y*5.1+z*11)) % 23; free = r['type'] in ('cab3', 'crew', 'crew_dorm', 'crew_mess', 'hall3', 'open_space3', 'smoke3', 'galley', 'crew_galley', 'pantry2')
                put(f'scuttle{round(p[2]*100)}'+('_open' if h < 2 and free else '_ajar' if h < 4 and free else ''), C[0], sg*C[1], C[2], np.degrees(np.arctan2(-sg*n[1], -n[0])), float(np.degrees(np.arcsin(-n[2]))))
def panes(s): return [({('x', 1): 'A', ('x', -1): 'F', ('y', 1): 'P', ('y', -1): 'S'}[ax, n], at, n, u, z) for ax, at, n, u, z in s.r['wins']]
def window_curtains(s, n, only=None):
    for w in panes(s) if only is None else only:
        k, at, sg, u, z = w; a = at+sg*.055; put(n, *((a, u) if k in 'AF' else (u, a)), z+1.06, {'A': 0, 'F': 180, 'P': 90, 'S': 270}[k])
def stow(s, names, k, gap=1.0, big=2.7):                                 # cargo in blocks with alleys between them, fullest at the ship's sides
    c = 0; nx, ny = max(1, int((s.L-.6+gap)/(big+gap))), max(1, int((s.W-.6+gap)/(big+gap))); P = [(s.cx+(i-(nx-1)/2)*(big+gap), s.cy+(j-(ny-1)/2)*(big+gap)) for i in range(nx) for j in range(ny)]; P.sort(key=lambda p: -abs(p[1]-s.cy)-2*s.q.random())
    for x, y in P:
        if c >= k: break
        n = names[s.q.integers(len(names))]
        if s.at(n, x+s.q.uniform(-.2, .2), y+s.q.uniform(-.2, .2), 90*s.q.integers(2)): c += 1; n.startswith('crate') and s.q.random() < .4 and s.on('tea_chest', s.q.uniform(-.4, .4), s.q.uniform(-.5, .5), jitter=20); n == 'bales' and s.q.random() < .3 and s.on('lantern', 0, 0)
    return c
def pendants(s, n, dx=3., dy=3.):                                     # lamps hanging from the ceiling
    nx, ny = max(1, round(s.L/dx)), max(1, round(s.W/dy)); [put(n, x, y, s.z(x)+s.r['h']-.01) for i in range(nx) for j in range(ny) for x, y in ((s.x0+(i+.5)*s.L/nx+.6, s.y0+(j+.5)*s.W/ny+.4),) if s.x0+.3 < x < s.x1-.3 and s.y0+.3 < y < s.y1-.3]
def lifts(s, us):                                                      # gates of the electric lifts side by side in the forward or after wall
    for k in 'FA':
        if sum(s.hang('lift_gate', k, 0, u, over=True) for u in us): s.hang('sg_lifts', k, 1.95, us[-1], tol=1.8); return True
def loose(s, n, k=1):
    c = 0
    for _ in range(k*14):
        if s.at(n if n != 'sack' else (('mailbag', 'mailbag2', 'mailbag3') if s.r['type'] in ('mail_room', 'post_office') else ('sack', 'sack2', 'sack3'))[s.q.integers(3)], s.q.uniform(s.x0+.3, s.x1-.3), s.q.uniform(s.y0+.3, s.y1-.3), 90*s.q.integers(4), .02, jitter=14): c += 1
        if c >= k: break
    return c
def coal_floor(s, x0, x1, y0, y1, n):
    for _ in range(n): x, y = s.q.uniform(x0, x1), s.q.uniform(y0, y1); put(f'coal{s.q.integers(1, 4)}', x, y, s.z(x)+.02, s.q.uniform(0, 360))
def seating(s, chair, table, dx=2.6, dy=2.6, sofa=None, on=()):
    if sofa: [s.wall(sofa, k, 'mid') for k in 'PSAF']
    def ring(x, y):
        on and s.on(on[s.q.integers(len(on))], jitter=40)
        for a in (0, 90, 180, 270)[:3+s.q.integers(2)]: r = np.radians(a); s.at(chair, x+.86*np.cos(r), y+.86*np.sin(r), a+180, jitter=12)
    s.grid(table, dx, dy, ring, .9)
def dining(s, tab, ch, dx, dy, lng, on=()):
    s.grid(tab, dx, dy, lambda x, y: (on and s.on(on[s.q.integers(len(on))], jitter=20), covers(s, tab), seat_table(s, tab, ch, x, y, long=lng)), .6)
def bath_mat(s): t = s.log[-1][1]; a = np.radians(t[3] if len(t) > 3 else 0); x, y = t[0]+.72*np.cos(a), t[1]+.72*np.sin(a); s.x0+.3 < x < s.x1-.3 and s.y0+.3 < y < s.y1-.3 and FLOOR.append(put('bath_mat', x, y, s.z(x)+.003, np.degrees(a)))
def desk_like(s, n, ch, off):                                          # a chair in front of the piece of that name
    for e in s.log:
        if e[0] == n: t = e[1]; a = np.radians(t[3] if len(t) > 3 else 0); return s.at(ch, t[0]+off*np.cos(a), t[1]+off*np.sin(a), np.degrees(a)+180, jitter=14)
def jug(s):                                                             # beside the basin, not in it
    if s.r['id'] % 2 and s.log[-1][0] == 'washstand1' and s.r['type'] in ('cab2', 'officer', 'engineer'): s.on('shaving_set', .03, -.232, 90)
    return s.on('carafe_s', -.10, .235) if s.log[-1][0] == 'washstand1' else s.on('carafe', -.12, 0)
def desk_chair(s, ch='chair_mah'): t = s.log[-1][1]; a = np.radians(t[3] if len(t) > 3 else 0); return s.at(ch, t[0]+.68*np.cos(a), t[1]+.68*np.sin(a), np.degrees(a)+180, jitter=12)
def near_wall(s, n): return s.wall(n, s.q.permutation(list('PSAF')), 'any', gap=.12)
def band(s):                                                           # the musicians' corner by the piano just placed
    t = s.log[-1][1]; a = np.radians(t[3] if len(t) > 3 else 0); P = lambda n, f, l, yaw=0, j=10: s.at(n, t[0]+f*np.cos(a)-l*np.sin(a), t[1]+f*np.sin(a)+l*np.cos(a), np.degrees(a)+yaw, jitter=j)
    P('stool', .72, 0); P('music_stand', 1.0, 1.25, 180); P('chair_mah', .45, 1.6, 0) and s.on('violin', .02, 0, 60); P('music_stand', 1.1, -1.35, 180); P('cello', .5, -1.5, 0); return True
def entrance(s):                                                       # halls round the grand staircases: settees and chairs in blue, palms in holders; on B deck aft the white waiting room of the restaurant with cane seats on carpets
    t, d, h = s.r['type'], s.r['deck'], s.r['h']; w = s.wall; white = (t, d) == ('aft_grand_stair', 'B'); s.own = dict(kentia=('palm_stand', 'palm_stand2'), sofa=('sofa_blue', 'sofa_blue', 'sofa_blue2'), armchair_red=('armchair_blue', 'armchair_blue', 'armchair_blue2'), rug=('rug_hall',) if white else ('rug_hall2',))
    well = max(s.solid, key=lambda b: (b[2]-b[0])*(b[3]-b[1])) if s.solid else (s.cx, s.cy, s.cx, s.cy)
    t == 'grand_stair' and d in 'AB' and lifts(s, (-1.75, 0, 1.75))
    if d in 'ABC' and not white:                                       # oak pillars abreast of the well
        for sg in (-1, 1):
            for x in (well[0]-.5, well[2]+.5):
                y = sg*(max(abs(well[1]), abs(well[3]))+1.15); bx = (x-.25, y-.25, x+.25, y+.25); s.free(bx) and s.x0+1 < x < s.x1-1 and not any(np.hypot(x-a, y-b) < 1.3 for a, b in s.tg) and (s.occ.append(bx), s.solid.append((*bx, 0, h)), put('column_oak', x, y, s.z(x), s=round((h+.02)/2.6, 3)))
    d in 'ABC' and w('umbrellas', 'PSAF', 'any'); d == 'C' and s.hang('letter_box', 'PSAF', .95, 'any')
    d == 'BOAT' and t == 'grand_stair' and w('piano', 'PSAF', 'any', pad=.3) and band(s)      # the upright piano of the band stood on the boat deck
    (d, t) == ('A', 'grand_stair') and (s.hang('pic14', 'PS', 1.15, 'any') or s.hang('pic14', 'AF', 1.15, 'any'))      # chart of the track, filled in every noon
    seat, table = ('wicker', 'table_wicker') if white else ('armchair_red', 'table_tea')
    if d in 'ABC':                                                     # groups of seats in the side halls, half way between the well and the ship's side
        on = ('flowers', 'books', 'tea_tray', 'newspaper', 'flowers', 'cards'); k = 0; e = max(abs(well[1]), abs(well[3]))
        for sg in (-1, 1):
            for v in ((e+2.6, e+6.6, e+10.) if s.W > 24 else ((e+s.W/2)/2+.15,)):
                last = -99
                for x in np.arange(s.x0+1.7, s.x1-1.6, .1):
                    y = sg*v; q = (x-1.22, y-1.22, x+1.22, y+1.22)
                    if x-last < 3.7 or not s.free(q) or any(np.hypot(x-a, y-b) < 1.75 for a, b in s.tg): continue
                    last = x; (white or (k % 2 == 0 and d != 'C')) and FLOOR.append(put(variant('rug', x, y, s.own), x, y, s.z(x)+.004, 0)); k += 1
                    if s.at(table, x, y): s.on(on[s.q.integers(len(on))], jitter=40); [s.at(seat, x+.92*np.cos(a), y+.92*np.sin(a), np.degrees(a)+180, jitter=12) for a in np.radians((0, 90, 180, 270)[:3+s.q.integers(2)])]; s.at('ash_stand', x+.72, y+.72)
    [w('sofa', k, 'any', gap=.12) and w('ash_stand', k, 'any', gap=.15) for k in ('PSPS' if d != 'E' else 'PS')]; [w('kentia', k, 'any') for k in 'PSAFPSAF'[:8 if s.L*s.W > 120 else 4]]
    for _ in range(2 if d in 'ABC' else 1): near_wall(s, 'armchair_red')
    [w('table_tea', k, 'any') and s.on('flowers') for k in 'PS']; d in 'AB' and w('console', 'AF', 'any') and s.on('flowers', .02, 0)
    s.hang('pic12', 'AFPS', 1.2); s.hang('pic13', 'AFPS', 1.2); [s.hang(f'pic{i}', 'PSAF', 1.3, 'any') for i in (8, 9, 4, 6)]
def officer(s):
    s.flat('berth_box', 'P' if s.cy < 0 else 'S', False, front=True) or s.flat('berth_box', 'A', front=True); s.wall('desk', 'FAPS', 'end') and (s.on('letters', .06, 0), s.on('table_lamp', -.12, .42), desk_chair(s, 'chair_oak')); s.wall('wardrobe1', 'AFPS', 'end') and s.on('vest', 0, 0, 3); s.wall('washstand1', 'AFPS'); s.hang('coat2', 'AFPS', 1.75, 'any'); s.hang('pic14' if s.L > 3 else 'pic1', 'AFPS', 1.25, 'any'); s.wall('boots', 'AFPS', 'any'); s.wall('sea_chest', 'AFPS', 'any')
def meat(s, n):                                                        # carcasses on rails in the cold rooms
    h = s.r['h']; c = 0
    for x in np.arange(s.x0+.9, s.x1-.6, .62):
        for y in (s.cy-1.3, s.cy+1.3):
            if c < n and s.free((x-.24, y-.2, x+.24, y+.2)): put('carcass', x, y, s.z(x)+h-.04, s.q.uniform(-25, 25)); s.occ.append((x-.24, y-.2, x+.24, y+.2)); s.log.append(('carcass', AT['carcass'][-1], s.occ[-1], 1)); c += 1
def mirrored(s, tries=14):                                             # console table with its glass over it: both must fit
    for _ in range(tries):
        if not s.hang('pier_glass', s.q.permutation(list('PSAF')), .93, 'any'): return False
        x, y, _, yaw = AT['pier_glass'][-1][:4]; a = np.radians(yaw); d = LIB['console'][3][0]/2+.02
        if s.at('console', x+d*np.cos(a), y+d*np.sin(a), yaw): return True
        AT['pier_glass'].pop(); s.hung.pop()
    return s.wall('console', 'PSAF', 'any')
def above(s, n, m, z):                                                 # something hung over the piece just put at the wall
    x, y, _, yaw = AT[n][-1][:4]; k = {0: 'A', 90: 'P', 180: 'F', 270: 'S'}[round(yaw) % 360]; return s.hang(m, k, z, x if k in 'PS' else y, tol=.06)
def halls(s):
    third = s.r['type'] in ('hall3', 'open_space3', 'spiral_hall'); s.hang('notice' if third else 'pic12', 'AFPS', 1.2); s.hang('hose', 'AFPS', .9, 'any') and above(s, 'hose', 'sg_hose', 1.78); s.hang('fire_buckets', 'AFPS', 1.5, 'any'); s.L*s.W > 25 and (s.hang('pic10' if third else 'pic3', 'AFPS', 1.2, 'any'), s.hang('pic13' if not third else 'pic11', 'AFPS', 1.2, 'any'), not third and [s.wall('kentia2', k, 'any') for k in 'AF'], third and [s.wall('spittoon', k, 'any') for k in 'AP'])
def gather(s): s.grid('table_long', 3.4, 4.0, lambda x, y: s.q.random() < .75 and (s.on(('cards', 'mess', 'chess', 'books')[s.q.integers(4)], 0, .1), [s.at('bench_long', x+sg*.62, y) for sg in (-1, 1)]), 1.2); [near_wall(s, n) for n, k in (('sea_chest', 3), ('chair_3rd', 5), ('concertina', 1), ('doll', 1), ('toy_top', 1)) for _ in range(k)]
def covers(s, n):                                                      # loose plate and wine glass before every chair of the table placed last
    l, w = LIB[n][3]; t = s.log[-1]
    for x in np.linspace(-l/2+.35, l/2-.35, 3 if l > 1.8 else 2):
        for sg in (-1, 1): s.on('dplate', x, sg*(w/2-.17), 0, 20); s.on('wine', x+.14, sg*(w/2-.17)-sg*.13)
def passage(s):                                                        # fire gear and pictures along the corridors
    long = 'PS' if s.L > s.W else 'AF'; L = max(s.L, s.W); st = s.r['sty']; m = (s.x0, s.x1) if s.L > s.W else (s.y0, s.y1)
    if L < 5: return
    for i, u in enumerate(np.arange(m[0]+2.5, m[1]-1, 9.)):
        k = long[(i+s.r['id']) % 2]; n = ('hose', 'fire_buckets')[i % 2] if st == 's' or i % 3 == 0 else f'pic{(i*5+s.r["id"]) % 8}'; s.hang(n, k, {'hose': .75, 'fire_buckets': 1.5}.get(n, 1.25), u)
def columns(s, n, h, dx=5.5, dy=5.0):
    nx, ny = max(1, int(s.L/dx)), max(2, int(s.W/dy)//2*2)
    for i in range(nx):
        for j in range(ny): x, y = s.cx+(i-(nx-1)/2)*dx, s.cy+(j-(ny-1)/2)*dy; bx = (x-.25, y-.25, x+.25, y+.25); s.free(bx) and (s.occ.append(bx), put(n, x, y, s.z(x), s=round((h+.02)/(2.6 if n != 'pillar' else 2.3), 3)))
def shell_doors(s):                                                    # gangway doors in the ship's side, before anything else takes the place
    import gangway
    for d, x in gangway.PLACES:
        if s.r['deck'] != d or not s.r['x0'] < x < s.r['x1']: continue
        for sg, k in ((-1, 'hullP'), (1, 'hullS')):
            if not s.r[k] or (X := gangway.spot(s.r, x, ports)) is None: continue
            z = s.z(X); e = .05; lean = float(half(X, z+1.9)-half(X, z+.1))/1.8; y = float(min(half(X+a, z+.05) for a in (-.9, 0, .9)))-(.235 if s.r['sty'] != 's' else .345); pitch = float(np.degrees(np.arctan(lean))); yaw = 90 if sg < 0 else -90; first = s.r['sty'] == 'p'; turn = -sg*float(np.degrees(np.arctan((half(X+.9, z+1)-half(X-.9, z+1))/1.8)))*-1
            put('shell_door1' if first else 'shell_door', X, sg*y, z, yaw+turn, pitch); first and put('entry_gate', X, sg*(y-.27), z, yaw+turn)
            s.occ.append((X-1.05, *sorted((sg*(y-1.5), sg*(y+.3)))[:1], X+1.05, max(sg*(y-1.5), sg*(y+.3)))); s.solid.append((X-1.02, min(sg*(y-.32), sg*(y+.3)), X+1.02, max(sg*(y-.32), sg*(y+.3)))); s.dw.append(('y', X, sg*y, 1.10, 'open'))
def furnish(s):
    t, w, q = s.r['type'], s.wall, s.q; A_ = s.L*s.W; h = s.r['h']; shell_doors(s)
    if t in ('cab1', 'suite', 'captain'): cabin(s, 1); t == 'captain' and w('bathtub')
    elif t in ('cab2', 'engineer'): cabin(s, 2)
    elif t == 'officer': officer(s)
    elif t == 'cab3': cabin(s, 3)
    elif t in ('crew', 'crew_dorm', 'berths3'):
        s.grid('bunk', 2.35, 1.75, m=.15); [w('sea_chest', 'PSAF', 'any') for _ in range(int(min(6, A_/12)))]; loose(s, 'suitcase', min(5, int(A_/11))); loose(s, 'vest', min(4, int(A_/14))); loose(s, 'boots', min(6, int(A_/8))); loose(s, 'chair_3rd', 1); [s.hang('hooks', k, 1.7, 'any') for k in 'PSAF']; [s.hang(n, 'PSAF', 1.7, 'any') for n in (('oilskin', 'coat2', 'oilskin', 'coat') if t != 'berths3' else ('coat', 'coat2', 'coat3'))]; A_ > 25 and s.at('table_long', s.cx, s.cy, 0) and (s.on('mess'), s.on('lantern', 0, .9)); s.hang('notice', 'AFPS', 1.2); t != 'berths3' and [w('lockers', k, 'any') for k in 'AFPS'[:1+int(A_ > 30)]]; s.hang('clothesline', 'AFPS', 1.95, 'any'); s.q.random() < .4 and loose(s, 'concertina')
    elif t == 'bath': w('bathtub', 'PSAF') and bath_mat(s); A_ > 13 and w('bathtub', 'SPFA', 'end') and bath_mat(s); A_ > 13 and (w('cubicle', 'PSAF', 'any'), near_wall(s, 'screen')); w('basin'); w('toilet'); s.hang('shelf_glass', 'AFPS', 1.25, 'any'); loose(s, 'stool3'); [s.hang('towels', k, 1.35, 'any') for k in 'AF']; loose(s, 'laundry') if A_ > 14 else None
    elif t == 'lav' and s.r['hullS'] and s.lad: [w('cubicle_s', 'S', 'row', gap=.01) for _ in range(4)]; [w('basin', 'AF', pad=.05) for _ in range(2)]; s.hang('towels', 'AFPS', 1.35, 'any')      # a ladder in the middle: one row along the ship's side
    elif t == 'lav': [w('cubicle_shut' if k % 3 == 1 else 'cubicle', 'PSAF', 'row', gap=.01) or w('cubicle_s', 'PSAF', 'row', gap=.01) or w('toilet', 'PSAF', pad=.12) for k in range(int(A_/3.6)+1)]; s.r['id'] % 2 and A_ > 9 and [w('urinal', 'SPFA', 'row') for _ in range(min(4, int(A_/6)))]; [w('basin', 'SPFA', pad=.1) for _ in range(int(A_/4)+1)]; loose(s, 'bucket'); s.hang('towels', 'AFPS', 1.35, 'any'); s.hang('broom', 'AFPS', .0, 'any', gap=.3)
    elif t == 'reception':
        columns(s, 'column', h, 5.2, 5.2); [w('sofa', k, 'mid') for k in 'PSPS']; w('piano', 'FA', 'mid') and (s.on('flowers', -.15, .5), band(s)); [w('kentia', k, 'any') for k in 'PSAFPS']; seating(s, 'wicker', 'table_wicker', 3.1, 3.0); s.hang('pic12', 'AF', 1.2); s.hang('wall_clock', 'FA', 2.0)
    elif t == 'dining1': columns(s, 'column', h, 5.6, 5.4); [w('sideboard', k, 'mid') for k in 'AAFF']; w('piano', 'AF') and s.on('flowers', -.15, .5); [w('kentia2', k, 'any') for k in 'AFAF']; dining(s, 'table_dining', 'chair_leather', 3.0, 2.75, 1.9, ('flowers', 'cooler', 'flowers', 'bottle')); s.hang('wall_clock', 'FA', 2.2)
    elif t == 'restaurant': columns(s, 'column_oak', h, 5, 6); [w('sideboard', k, 'mid') for k in 'AF']; [w('kentia', k, 'any') for k in 'AFPS']; dining(s, 'table_dining4', 'chair_mah', 2.4, 2.5, 1.3, ('table_lamp',)); [s.hang(f'pic{i}', k, 1.2, 'any') for i, k in ((5, 'A'), (2, 'F'), (4, 'P'))]
    elif t == 'cafe_parisien': [w(('ivy', 'ivy2', 'ivy3')[i % 3], k, 'any') for i, k in enumerate('PSAFPSPSPS')]; s.grid('table_cafe', 2.4, 2.2, lambda x, y: [s.at('wicker', x+.85*c, y, 180 if c > 0 else 0, jitter=8) for c in (-1, 1)], .3, on=('flowers', 'tea_tray', 'glasses')); [w('kentia2', k, 'any') for k in 'AFAF']
    elif t == 'dining2': columns(s, 'column_oak', h, 6, 6); w('piano', 'AF', 'mid'); w('sideboard', 'AF'); dining(s, 'table_dining', 'chair_leather', 2.9, 2.6, 1.9, ('carafe', 'flowers', 'carafe')); s.hang('wall_clock', 'FA', 2.2); [s.hang(f'pic{i}', 'AF', 1.3, 'any') for i in (1, 3)]
    elif t == 'dining3': columns(s, 'pillar', h, 6, 5); s.grid('table_long', 2.75, 3.3, lambda x, y: (s.on('mess'), [[s.at('chair_3rd', x+sg*.68, y+dy, 180 if sg > 0 else 0, jitter=5) for dy in (-.85, 0, .85)] for sg in (-1, 1)]), .55); [s.hang(n, 'AF', 1.15, 'any') for n in ('pic10', 'pic11', 'pic15', 'pic0')]; w('sideboard', 'AF', 'any') and s.on('urn', 0, -.5); s.hang('wall_clock', 'FA', 1.75)
    elif t == 'lounge': s.own = dict(armchair=('armchair', 'armchair_red2', 'armchair'), sofa=('sofa3', 'sofa2')); columns(s, 'column_oak', h, 7, 6.5); w('fireplace', 'AF', 'mid') and (s.on('flowers', -.05, .6), s.on('flowers', -.05, -.6)); [w('bookcase', k) for k in 'FF']; [w('statue', k, 'any') for k in 'PS']; [w('kentia', k, 'any') for k in 'PSAF']; w('desk', 'PS', 'any') and s.on('letters', .06, 0); seating(s, 'armchair', 'table_tea', 3.4, 3.2, 'sofa', ('books', 'tea_tray', 'flowers', 'cards', 'newspaper', 'chess')); [s.hang(f'pic{i}', k, 1.35, 'any') for i, k in ((2, 'A'), (4, 'F'), (6, 'A'), (8, 'P'), (9, 'S'))]
    elif t == 'reading_room': w('fireplace', 'AF', 'mid') and s.on('flowers', -.05, .6); [w('desk', 'PSAF', 'mid', pad=.45) and (s.on('letters', .06, 0), s.on('table_lamp', -.12, .42), desk_chair(s)) for _ in range(5)]; A_ > 60 and [s.at('writing_table', x, s.cy, 0) and [s.at('chair_mah', x+e*.95, s.cy, 180 if e > 0 else 0, jitter=8) for e in (-1, 1)] for x in (s.cx-2, s.cx+2)]; [w('fern', k, 'any') for k in 'PS']; seating(s, 'armchair_red', 'table_tea', 3.4, 3.2, 'sofa', ('books', 'flowers', 'letters')); [s.hang(f'pic{i}', k, 1.35, 'any') for i, k in ((4, 'A'), (9, 'F'))]
    elif t == 'smoking_room': columns(s, 'column_oak', h, 7, 6); w('fireplace_dark', 'AF', 'mid') and s.hang('pic3', 'AF', 1.45); [w('spittoon', k, 'any') for k in 'PSAF']; [w('kentia2', k, 'any') for k in 'PS']; seating(s, 'armchair_leather', 'table_card', 3.1, 3.1, 'sofa_leather', ('cards', 'ashtray', 'glasses', 'pipe_set', 'cards', 'chess', 'newspaper')); [s.hang(f'pic{i}', k, 1.35, 'any') for i, k in ((0, 'P'), (1, 'S'), (7, 'P'), (6, 'S'), (8, 'F'))]
    elif t in ('smoke2', 'library2', 'smoke3', 'general3', 'maids_saloon'):
        columns(s, 'column_oak' if t in ('smoke2', 'library2') else 'pillar', h, 6, 5.5); [w('bookcase', k) for k in ('AF' if t == 'library2' else '')]
        if t in ('smoke3', 'general3'): t == 'general3' and w('piano', 'AF', 'mid') and s.on('books2', -.15, .4); t == 'smoke3' and w('bar', 'AF', 'mid'); [w('settee3', k) for k in 'PSPS']; s.grid('table_card', 3, 2.6, lambda x, y: (s.on(('cards', 'glasses', 'ashtray', 'books', 'chess', 'pipe_set')[s.q.integers(6)]), [s.at('chair_3rd', x+.8*np.cos(a), y+.8*np.sin(a), np.degrees(a)+180, jitter=10) for a in (0, PI2, 2*PI2, 3*PI2)]), .7); [s.hang(n, 'AFPS', 1.15, 'any') for n in ('pic10', 'pic11', 'notice')]; t == 'smoke3' and [w('spittoon', k, 'any') for k in 'PSA']
        else:
            t == 'smoke2' and w('bar', 'AF', 'mid'); t == 'library2' and [w('desk', k, 'any', pad=.4) and (s.on('letters', .06, 0), s.on('table_lamp', -.12, .42), desk_chair(s)) for k in 'PSPS']; [w('kentia2', k, 'any') for k in 'PSA']; seating(s, 'armchair_leather' if t == 'smoke2' else 'chair_mah', 'table_card', 3, 2.9, 'sofa_leather' if t == 'smoke2' else 'sofa', ('cards', 'ashtray', 'glasses', 'pipe_set', 'chess') if t == 'smoke2' else ('books', 'books2', 'letters', 'tea_tray', 'newspaper')); [s.hang(f'pic{i}', k, 1.3, 'any') for i, k in ((1, 'A'), (0, 'F'), (7, 'P'), (3, 'S'))]
    elif t == 'verandah': [w(('ivy', 'ivy2', 'ivy3')[i % 3], k, 'any') for i, k in enumerate('PSAFPS')]; [w('kentia', k, 'any') for k in 'PSAF']; seating(s, 'wicker', 'table_wicker', 2.7, 2.6, None, ('tea_tray', 'flowers', 'glasses'))
    elif t in ('restaurant_reception',): [w('kentia', k, 'any') for k in 'AF']; seating(s, 'armchair_red', 'table_tea', 3, 3, 'sofa', ('flowers', 'glasses'))
    elif t in ('grand_stair', 'aft_grand_stair'): entrance(s)
    elif t in ('hall2', 'hall3', 'open_space3', 'hall_baths', 'spiral_hall'): A_ > 25 and [w('settee3' if t != 'hall2' else 'settle', k, 'mid') for k in ('PS' if t not in ('open_space3', 'hall2') else 'PPPSSSAF' if t != 'hall2' else 'PSAF')]; t == 'open_space3' and (columns(s, 'pillar', h, 5, 5), gather(s)); t == 'hall2' and A_ > 100 and (lifts(s, (0,)), s.hang('letter_box', 'PSAF', .95, 'any'), w('umbrellas', 'PSAF', 'any'), w('kentia2', 'PS', 'any'), w('table_tea', 'PS', 'any') and s.on('newspaper', 0, 0, 20)); t in ('hall3', 'open_space3') and A_ > 60 and (s.hang('fountain', 'AFPS', .75, 'any'), [near_wall(s, n) for n, k in (('trunk', 2), ('suitcase', 4), ('carpetbag', 3), ('basket', 2), ('pram', 1)) for _ in range(k)]); halls(s)
    elif t in ('pantry', 'pantry2', 'galley', 'galley3', 'crew_galley'):
        big = A_ > 60; [w(n, k, 'any', pad=.05) for n, k in ((('oven', 'PSAF'), ('kettles', 'SPAF'), ('mixer', 'PSAF'), ('sink', 'AFPS'), ('sink', 'FAPS'), ('ice_box', 'AFPS')) if t in ('galley', 'galley3') else (('hot_press', 'AFPS'), ('sink', 'FAPS'), ('ice_box', 'PSAF')) if t in ('pantry', 'pantry2') else (('sink', 'PSAF'),))]; [s.hang('plate_rack', k, 1.2, 'any') for k in ('AF' if big else 'P')]; t in ('galley', 'galley3', 'crew_galley') and s.grid('range', 4.2, 3.4, lambda x, y: s.on('pots', .1, -.3) if s.q.random() < .8 else s.on('urn', 0, .5), m=1.2); columns(s, 'pillar', h, 6, 5)
        def dress_counter(x, y):                                       # one larger appliance and two small things, or three small things
            if s.log[-1][0] != 'counter': return
            if t in ('pantry', 'pantry2', 'galley') and s.q.random() < .62: s.on(APPL[len([e for e in s.log if e[0] == 'counter']) % len(APPL)], -.02, -.42, jitter=3); [s.on(n, .0, dy, jitter=25) for n, dy in zip(s.q.choice(['plates', 'cups', 'glasses', 'scale', 'linen_stack', 'basket_food'], 2, False), (.28, .74))]; return
            [s.on(n, dx, dy, jitter=20) for (dx, dy), n in zip(((-.05, -.62), (.02, -.1), (-.02, .5)), s.q.choice(['plates', 'cups', 'pots', 'basket_food', 'basket_veg', 'scale', 'plates', 'tea_tray', 'glasses', 'bottle', 'linen_stack'], 3, False)) if n != 'pots' or dy == -.1]
        t in ('pantry', 'pantry2') and (w('urns', 'PSAF', 'any', pad=.05), w('knife_cleaner', 'AFPS', 'any', pad=.1), loose(s, 'milk_churn', 3 if big else 1), loose(s, 'freezer', 1)); t == 'galley' and (w('urns', 'PSAF', 'any', pad=.05), loose(s, 'milk_churn', 3))
        s.grid(('counter', 'service', 'counter', 'bain_marie', 'counter', 'dish_rack', 'counter') if t in ('pantry', 'pantry2') and big else ('counter', 'counter', 'service') if t == 'galley' else 'counter', 2.9, 2.7, dress_counter, m=1.3)
        [w('shelf', k, 'any') for k in 'PSAFPSAF'[:8 if big else 3]]; [w('bread', k, 'any') for k in ('AF' if big else 'A')]; big and [w('block', k, 'any') for k in 'PS']; [s.hang(n, 'AFPS', 1.95, 'any') for n in ('pan_rack', 'ladles', 'pan_rack')]; loose(s, 'bucket', 2); loose(s, 'sack', 3 if big else 1); loose(s, 'barrel', 2 if big else 0); s.hang('wall_clock', 'FAPS', 1.8, 'any')
    elif t == 'crew_mess':                                              # tables stand with one end against the ship's side, benches along them
        y = s.y1-1.34 if s.cy > 0 else s.y0+1.34; [s.at('table_long', x, y) and (s.on('mess' if i % 2 else 'lunch'), i % 2 and s.on('lantern', 0, .95), [s.at('bench_long', x+sg*.62, y) for sg in (-1, 1)]) for i, x in enumerate(np.arange(s.x0+1.25, s.x1-1.15, 2.05))]
        w('shelf'); w('counter') and s.on('urn', 0, .5); w('lockers', 'AF', 'any'); s.hang('notice', 'AFPS', 1.2, 'any'); [s.hang('oilskin', k, 1.7, 'any') for k in 'AF']; s.hang('coat_rail', 'PSAF', 1.55, 'any')
    elif t == 'engineers_mess': s.grid('table_long', 2.3, 3.0, lambda x, y: (s.on('mess'), s.on('lantern', 0, .95), [s.at('bench_long', x+sg*.62, y) for sg in (-1, 1)]), .5); w('shelf'); w('counter') and s.on('urn', 0, .5); s.hang('notice', 'AFPS', 1.2, 'any'); [s.hang('oilskin', k, 1.7, 'any') for k in 'AF']
    elif t == 'gymnasium':
        s.hang('racedial', 'FA', 1.55); s.hang('pic14', 'PSAF', 1.2); s.hang('wall_clock', 'AF', 1.9); [w('wallbars', k, 'any') for k in 'PSPS']; [w('pulleys', k, 'any') for k in 'FA']; w('bench_long', 'P', 'any')
        for n, x, y, yaw in (('gymbike', 2.6, -1.2, 0), ('gymbike', 2.6, .6, 0), ('camel', .2, -1.1, 90), ('gymhorse', -1.4, -1.1, 90), ('gymhorse', -3.0, -1.1, 90), ('rower', -.6, 1.2, 0), ('rower', -3.6, 1.2, 0), ('punchball', 4.6, .2, 0), ('punchball', -5.2, -.4, 0)):
            any(s.at(n, s.cx+x+dx, s.cy+y+dy, yaw, .12) for dx in (0, .4, -.4, .8, -.8) for dy in (0, .3, -.3))
    elif t == 'squash_court': put('courtlines', s.x0+.05, s.cy, s.z(s.x0), 0); put('courtfloor', s.cx, s.cy, s.z(s.cx)+.003, 180); s.hang('rackets', 'PSA', 1.5, 'any')
    elif t in ('turkish_cooling', 'turkish_bath', 'turkish_shampoo'): columns(s, 'column', h, 3.5, 3) if t == 'turkish_cooling' else None; t != 'turkish_shampoo' and pendants(s, 'moor_lamp', 3.4, 3.4); s.hang('fountain', 'AFPS', .75, 'any'); t == 'turkish_cooling' and ([w('turk_couch', k, 'any', pad=.1) and s.near('moor_table', s.log[-1][1][0], s.log[-1][1][1]) and s.on(('tea_tray', 'glasses', 'newspaper')[s.q.integers(3)]) for k in 'PSAFPSAF'], [w('kentia', k, 'any') for k in 'PS']); t == 'turkish_bath' and ([w('turk_couch', k, 'any') for k in 'PS'], [near_wall(s, 'moor_table') for _ in range(2)], s.hang('towels', 'AF', 1.35, 'any')); t == 'turkish_shampoo' and (s.grid('massage_slab', 2.6, 2.2, m=.7), [w('basin', k) for k in 'PSAF'], loose(s, 'stool3', 2), loose(s, 'bucket', 2), [s.hang('towels', k, 1.35, 'any') for k in 'AF'])
    elif t == 'swimming_bath': s.at('pool', s.cx, s.y1-2.52, 0, force=True) and s.on('pool_water', 0, 0) and AT['pool_water'][-1].__setitem__(2, AT['pool'][-1][2]); [w('bench_long', k) for k in 'AFP']; [s.hang('towels', k, 1.35, 'any') for k in 'PPAF']; s.hang('lifebuoy', 'AF', 1.5); s.hang('wall_clock', 'AF', 1.9)
    elif t in ('purser', 'enquiry', 'cloakroom', 'surgery', 'office', 'officers_smoke'): 
        t in ('purser', 'enquiry') and (s.at('grille', s.cx-.5, s.cy, 0) or s.at('grille', s.cx-.3, s.cy, 0) or s.at('grille', s.cx-.3, s.cy, 90), w('safe', 'PSAF', 'end'), s.hang('key_board', 'PSAF', 1.15)); t == 'surgery' and ([w(n, 'PSAF', 'any') for n in ('exam_table', 'med_cabinet', 'basin_stand')], loose(s, 'trolley')); w('desk', 'PSAF', 'mid') and (s.on('typewriter' if t in ('purser', 'enquiry', 'office') else 'letters', .06, 0), s.on('table_lamp', -.12, .42), desk_chair(s)); w('counter_oak', 'PSAF') and (s.on('books', 0, -.4), t == 'surgery' and s.on('sterilizer', 0, .22)); t in ('purser', 'enquiry', 'office') and (w('files', 'AFPS', 'any'), w('copy_press', 'PSAF', 'any')); t == 'office' and (w('files', 'PSAF', 'any'), A_ > 20 and w('writing_table', 'PSAF', 'any', pad=.7) and desk_like(s, 'writing_table', 'chair_oak', .9)); w('bookcase'); loose(s, 'chair_oak', 1); t == 'officers_smoke' and w('sofa_leather'); t == 'surgery' and s.flat('berth_box', 'P'); t == 'cloakroom' and [w('coat_stand', k, 'any') for k in 'PSAF']; t == 'cloakroom' and [s.hang(f'coat{i}', k, 1.7, 'any') for i in ('', 2, 3) for k in 'AF']; s.hang('wall_clock', 'AFPS', 1.8); s.hang('pic14' if t == 'office' else 'pic1', 'AFPS', 1.2, 'any')
    elif t == 'hospital': [s.at('hosp_bed', x, y, 90 if s.L < 5 else 0) for x in (np.arange(s.x0+1.1, s.x1-.9, 2.4) if s.L >= 5 else (s.x0+.5,)) for y in ((s.y0+.5, s.y1-.5) if s.L >= 5 else np.arange(s.y1-1.1, s.y0+1, -2.5))]; w('basin'); w('med_cabinet', 'AFPS', 'any'); [w('hosp_locker', k, 'any') and s.on('medicine' if k == 'A' else 'carafe') for k in 'AF']; w('basin_stand', 'AFPS', 'any'); loose(s, 'trolley'); A_ > 14 and loose(s, 'hosp_screen'); s.hang('towels', 'AF', 1.35, 'any'); loose(s, 'chair_3rd'); [s.hang(n_, 'PSAF', z_, 'any') for n_, z_ in (('wall_clock', 1.85), ('notice', 1.25), ('shelf_glass', 1.35), ('hooks', 1.7))]
    elif t == 'barber':
        u = w('barber_unit', 'SPAF', 'mid')
        if u: c_, s_ = np.cos(np.radians(u[2])), np.sin(np.radians(u[2])); [s.at('barber_chair', u[0]+1.12*c_-d_*s_, u[1]+1.12*s_+d_*c_, u[2]+180, jitter=9) for d_ in (-.56, .56)]
        w('souvenirs', 'PSAF', 'any'); w('settle', 'AFPS', 'any') and s.on('newspaper', 0, .3); w('coat_stand', 'AFPS', 'any'); s.hang('barber_pole', 'AFPS', 1.7, 'any'); s.hang('wall_clock', 'AFPS', 1.85); s.hang('towels', 'AFPS', 1.35, 'any'); s.hang('pic13', 'AFPS', 1.3, 'any'); loose(s, 'stool3')
    elif t == 'marconi': w('marconi', 'FAPS', 'mid'); s.hang('marconi_wall', 'PSAF', .95); w('spark_set', 'PSAF', 'any'); s.hang('pneu_tube', 'AFPS', .95, 'any'); s.at('berth_box', s.x0+1, s.y0+.4, 0) and s.on('books2', .3, .1); desk_like(s, 'marconi', 'chair_oak', .75); s.hang('wall_clock', 'FAPS', 1.8); s.hang('coat2', 'AFPS', 1.7, 'any')
    elif t == 'chart_room': w('chart_table', 'AFP'); w('counter_oak', 'PAF') and (s.on('books2', 0, -.4), s.on('lantern', 0, .5)); w('settle', 'APF'); s.hang('barometer', 'PAF', 1.2); s.hang('wall_clock', 'APF', 1.85); s.hang('pic14', 'APF', 1.2); s.hang('phones', 'APF', 1.2)
    elif t == 'navigating_room': w('desk', 'AF', 'mid') and (s.on('books2', 0, -.35), s.on('table_lamp', 0, .4)); w('flag_locker', 'AFPS'); w('bookcase', 'AFPS'); s.hang('barometer', 'AFPS', 1.2); s.hang('pic14', 'AFPS', 1.2); s.hang('key_board', 'AFPS', 1.3)
    elif t == 'wheelhouse': [(put('whwin', s.x1, y, s.z(s.x1)+1.0), s.hung.append((s.x1-.3, y-.48, s.x1+.1, y+.48, 1.0, 2.0))) for y in WHWIN]; s.at('wheel', s.x1-1.6, 0, 180, force=True); s.at('binnacle', s.x1-.55, 0, 0, force=True); [s.at('telegraph', s.x1-1.0, y, 90) for y in (-2, 2)]; w('flag_locker', 'AP'); w('counter_oak', 'A') and (s.on('books2', 0, -.4), s.on('lantern', 0, .5)); w('settle', 'SPA'); s.hang('phones', 'FAPS', 1.2); s.hang('wtd_panel', 'FSPA', 1.2, 'any'); s.hang('voice_pipes', 'FSPA', 1.45, 'any'); s.hang('barometer', 'APS', 1.1); s.hang('wall_clock', 'APS', 1.85); s.hang('pic14', 'APS', 1.2)
    elif t == 'bridge': [s.at('telegraph', s.x1-1.3, y, 90, force=True) for y in (-5, -2.4, 2.4, 5)]; s.at('binnacle', s.x1-1.3, 0, 0, force=True); s.at('wheel', s.x1-2.2, 0, 180); [s.at('locker', s.x0+.5, y, 0) for y in (-6.3, 6.3)]; [s.at('chart_table', s.x1-1.6, 7.0, 0) and s.on('lantern', -.3, -.6)]
    elif t in ('store', 'linen', 'cold_store', 'engine_stores', 'workshop', 'baggage', 'mail_room', 'post_office', 'cargo', 'cold_cargo'):
        if t == 'post_office': [w('post_rack', k) for k in 'PSAFSF']; w('counter_oak') and (s.on('scale', 0, -.4), s.on('letters', 0, .3)); s.grid('sort_table', 2.6, 3.6, m=1.); s.hang('wall_clock', 'AFPS', 1.7); loose(s, 'sack', 14); loose(s, 'chair_oak', 2)
        elif t == 'mail_room': [w('post_rack', k) for k in 'SAF']; s.at('sort_table', s.cx+2, s.cy, 0); [s.at('mail_pile', x, y, 0) for x, y in ((s.x0+2.2, s.y0+2), (s.cx, s.y0+2), (s.x1-2, s.cy+2))]; loose(s, 'sack', 60)
        elif t == 'baggage': [w(('luggage_pile', 'luggage_pile2')[i % 2], k, 'any', pad=.05) for i, k in enumerate('PSAFPSPS')]; loose(s, 'trunk', 24); loose(s, 'suitcase', 30); loose(s, 'crate', 6); loose(s, 'pram', 2); loose(s, 'tea_chest', 4); loose(s, 'wardrobe_trunk', 5); loose(s, 'hatbox', 8); loose(s, 'carpetbag', 8); loose(s, 'sea_chest', 4)
        elif t == 'cargo': (s.r['deck'] == 'O' and s.x0 > 81 and s.x0 < 87 and s.at('renault', s.cx, s.cy+4, 0)); stow(s, [k for k in ('crate_stack', 'crate_stack2', 'cask_row', 'bales', 'sack_pile', 'crate_stack') if shape(k)[2] < h-.15], int(A_/17)); n = int(min(60, A_/6)); loose(s, 'crate_big', n//4); loose(s, 'crate', n//2); loose(s, 'barrel', n//2); loose(s, 'tea_chest', n//2); loose(s, 'sack', n//3)
        elif t in ('cold_store', 'cold_cargo'): [w('coldpipes', k) for k in 'PSAF']; t == 'cold_cargo' and stow(s, ['crate_stack', 'crate_stack2', 'cask_row', 'sack_pile'], 12); meat(s, min(24, int(A_/2.2))) if s.r['id'] % 2 or t == 'cold_cargo' else loose(s, 'basket_veg', 4); loose(s, 'crate', min(10, int(A_/4))); loose(s, 'barrel', min(6, int(A_/7))); [w('shelf', k) for k in 'AF']
        elif t == 'linen': [w('counter', k) and (s.on('linen_stack', 0, -.6), s.on('linen_stack', 0, 0), s.on('linen_stack', 0, .6)) for k in 'PSAF']; [w('shelf_linen', k) for k in 'PSAFPS']; loose(s, 'laundry', 4)
        elif t == 'workshop': [w('workbench', k) and (s.on('oilcan', .1, -.3), s.on('lantern', -.1, .2)) for k in 'SFAP']; [s.at('lathe', s.cx+d_, s.cy, 90) and put('countershaft', *AT['lathe'][-1]) for d_ in (-4, 0, 4)]; [w(n_, 'SFAP', 'any', pad=.25) for n_ in ('drill', 'grindstone')]; s.hang('fusebox', 'SAF', 1.0, 'any'); s.hang('spanner_rack', 'SFA', .1, 'any'); [w('shelf', k) for k in 'SF']; s.hang('gauges', 'AF', 1.1); loose(s, 'crate', 3); loose(s, 'bucket', 2)
        elif t == 'engine_stores': [w('shelf', k) for k in 'PSAFPSPS']; w('workbench', 'PSAF') and s.on('oilcan', .1, -.3); [loose(s, n, k) for n, k in (('oilcan', 5), ('crate', 7), ('barrel', 6), ('bucket', 3), ('rope_coil', 2))]
        else: [w('shelf', k) for k in 'PSAF']; loose(s, 'crate', min(7, int(A_/6))); loose(s, 'rope_coil', 1); loose(s, 'laundry', 1); s.hang('broom', 'AFPS', 0, 'any', gap=.3); loose(s, 'barrel', min(6, int(A_/7))); loose(s, 'sack', 2)
    elif t == 'windlass': s.at('capstan_gear', 116.4, 0, 0) or print('windlass: no room for the capstan gear'); [w('hawser_reel', k, 'any', pad=.1) for k in 'PSPS']; w('paint_pots', 'PS', 'any'); s.hang('fire_buckets', 'APS', 1.5, 'any'); [s.at('chain_pipe', ft(38), y, 0) for y in (-1.6, 1.6)]; loose(s, 'barrel', 3); loose(s, 'rope_coil', 6); w('workbench', 'A', 'any') and s.on('lantern', 0, .3); s.hang('oilskin', 'A', 1.7, 'any')
    elif t.startswith('boiler_room'):
        n = int(t[-1]); ys = {6: (-7.95, -2.65, 2.65, 7.95), 5: (-9.85, -4.92, 0, 4.92, 9.85)}.get(n, (-10.45, -5.6, 0, 5.6, 10.45)); b = 'boiler' if n > 1 else 'boiler1'; xb = s.cx-(.8 if n == 5 else 0) if n > 1 else s.x0+3.2      # room 5 narrows forward: its boilers stand closer together and a little further aft
        for i, y in enumerate(ys): turn = 180*(i % 2) if n > 1 else 0; up = .26 if n == 5 and abs(y) > 9 else 0; z = s.z(xb)+up; wd = float(half(xb, z+1.2)); (abs(y)+2.5 < wd+.6) and (s.at(b, xb, y, turn, dz=up, force=True, fp=(7.3 if n > 1 else 4.3, 4.85)), put('furnace_fire' if n > 1 else 'furnace_fire1', xb, y, z, turn), [put('uptake', xb+e, y, z+4.4, 0 if e > 0 else 180) for e in ((-2.5, 2.5) if n > 1 else (2.0,))])
        for sg, xw in ((-1, s.x0), (1, s.x1)):                         # stokehold plates at each end: coal, tools, men's barrows
            xa, xc = sorted((xw, xb+sg*(3.9 if n > 1 else 2.6)))
            if xc-xa < 2: continue
            for y in ys: s.at('coalpile_s', xw-sg*1.0, y+(1.2 if y <= 0 else -1.2), 0 if sg < 0 else 180); [s.at('shovel', q.uniform(xa+.6, xc-.6), y+q.uniform(-1.6, 1.6), 90*q.integers(4), jitter=30) for _ in range(2)]
            coal_floor(s, xa+.3, xc-.3, s.y0+1.5, s.y1-1.5, 34); [s.at('barrow', q.uniform(xa+1, xc-1), q.uniform(-8, 8), 90, jitter=15) for _ in range(2)]; s.at('bucket', (xa+xc)/2, 6, 0); [s.hang('fire_irons', 'A' if sg < 0 else 'F', 0, 'any') for _ in range(3)]
    elif t == 'reciprocating_engine_room': [s.at('engine', s.cx, y, 0, force=True) for y in (-5.6, 5.6)]; [w('pump', k) for k in 'PSPS']; s.at('workbench', s.x0+1.6, 0, 0); s.at('telegraph', s.x1-2.2, -1.6, 180); s.at('telegraph', s.x1-2.2, 1.6, 180); [w('evaporator', k, 'any') for k in 'PS']; [w(n_, k, 'any') for n_, k in (('strainer', 'P'), ('strainer', 'S'), ('manifold', 'F'), ('manifold', 'A'), ('lube_tanks', 'A'), ('lube_tanks', 'F'))]; [s.hang('spanner_rack', k, .2, 'any') for k in 'FA']; [s.hang('fusebox', k, 1.0, 'any') for k in 'AF']; [s.hang('gauges', k, 1.15, y_) for k, y_ in (('F', -3), ('F', 3), ('A', -4), ('A', 4))]; [loose(s, 'valve', 1) for _ in range(6)]; loose(s, 'bucket', 2); loose(s, 'oilcan', 6)
    elif t == 'turbine_room': s.at('turbine', s.cx+.4, 0, 0, force=True); [w('pump', k) for k in 'PSPSA']; [w(n_, k, 'any') for n_, k in (('manifold', 'AF'), ('lube_tanks', 'FA'), ('strainer', 'PS'))]; s.hang('spanner_rack', 'AF', .2, 'any'); s.hang('fusebox', 'FA', 1.0, 'any'); s.hang('gauges', 'FA', 1.15); loose(s, 'valve', 4); loose(s, 'oilcan', 3)
    elif t == 'electric_engine_room': [s.at('dynamo', s.cx+dx, y, 0) for dx in (-5, 2.2) for y in (-2.9, 2.9)]; w('switchboard', 'FA', 'mid'); [w('pump', k) for k in 'PS']; w('evaporator', 'PS', 'any'); w('evaporator', 'SP', 'any'); [s.hang('gauges', k, 1.1, 'any') for k in 'AF']; w('lube_tanks', 'AFPS', 'any'); w('manifold', 'PSAF', 'any'); s.hang('fusebox', 'AFPS', 1.0, 'any'); w('workbench', 'AFPS', 'any') and s.on('oilcan', .1, -.3); loose(s, 'oilcan', 2)
    elif t == 'shaft_tunnel':
        for i in range(int((s.L-1.2)/4)): (s.at('gangway', s.x0+2.8+4*i, 1.55, 0) or s.at('gangway', s.x0+2.8+4*i, -1.55, 180)) if s.W > 5 else None
        [put('shaft', s.x0+5+10*i, y, s.z(s.cx)) for i in range(max(1, int(s.L/10))) for y in ((-5.2, 0, 5.2) if s.W > 13 else (0,))]
        fore = s.W > 5; (put('shaft_ext', s.x0+10, 0, s.z(s.cx)) if fore else put('shaft_tail', s.x0, 0, s.z(s.cx)))
    elif t == 'steering_gear': s.at('steering_engine', -129.1, 0, 180, force=True); [w('workbench', k, 'any') and s.on('oilcan', .1, -.3) for k in 'FP']; w('evaporator', 'S', 'any'); w('shelf', 'PSF', 'any'); w('lube_tanks', 'AFPS', 'any'); w('strainer', 'SPAF', 'any'); s.hang('spanner_rack', 'AFPS', .1, 'any'); s.hang('fusebox', 'FAPS', 1.0, 'any'); s.hang('gauges', 'F', 1.1, 'any'); [loose(s, n, k) for n, k in (('barrel', 3), ('rope_coil', 4), ('oilcan', 3), ('lantern', 2), ('bucket', 1))]
    elif t in ('scotland_road', 'corr'): passage(s)
    elif t == 'private_promenade': [w('kentia', k, 'any') for k in 'AF']; seating(s, 'wicker', 'table_wicker', 3.6, 3, None, ('tea_tray', 'flowers', 'cooler')); w('chaise', 'PS', 'any')
    elif t == 'promenade2' and s.W > 3: [w('bench', k, 'mid') for k in 'PSPS']; s.L > 10 and s.at('shuffleboard', s.cx+2.4, s.cy, 0); w('deckchair_stack', 'PSAF', 'any'); [w('deckchair', k, 'any', pad=.15) for k in 'PSPS']; s.hang('notice', 'AFPS', 1.2, 'any'); 6 < s.L < 10 and s.at('quoits', s.cx, s.cy, 0)
    elif t == 'deck' and s.r['deck'] == 'A' and s.L > 8: [s.at('deckchair', x, y, 270 if s.cy > 0 else 90, jitter=3) for x in np.arange(s.x0+.6, s.x1-.5, .85) for y in ((s.y0+1.1) if s.cy > 0 else (s.y1-1.1),) if abs(s.cy) > 5 and int(x*1.2) % 5]
    elif t == 'deck' and s.r['deck'] == 'BOAT' and s.L > 6: [w('bench', 'P' if s.cy > 0 else 'S', 'mid') for _ in range(2) if abs(s.cy) > 5]
PI2 = np.pi/2; GONE = collections.Counter()
BOATS = [(1, 212, 1, 'cutter'), (3, 243, 1, 'boat'), (5, 278, 1, 'boat'), (7, 313, 1, 'boat'), (9, 512, 1, 'boat'), (11, 547, 1, 'boat'), (13, 582, 1, 'boat'), (15, 617, 1, 'boat'), (2, 212, -1, 'cutter'), (4, 243, -1, 'boat'), (6, 278, -1, 'boat'), (8, 313, -1, 'boat'), (10, 512, -1, 'boat'), (12, 547, -1, 'boat'), (14, 582, -1, 'boat'), (16, 617, -1, 'boat')]
LAUNCH = {7: 60, 5: 63, 3: 75, 8: 80, 1: 85, 6: 90, 16: 100, 14: 105, 12: 110, 9: 110, 11: 115, 13: 120, 15: 121, 2: 125, 10: 130, 4: 130}   # minutes after the impact (Wormstedt, Fitch, Behe: approx. local time 0:40-1:50)
def outside(lamps):
    zb = lambda x: Z['BOAT']+float(G_sheer(x)); X = []; rf = 2.62; boats = []
    for n, f, h in (('funnel', 245, rf), ('funnel2', 366, rf), ('funnel3', 490, rf), ('funnel4', 611, 1.0)): [put(k, ft(f), 0, zb(ft(f))+h) for k in (n, 'funnel_base')]      # names and places as in heavy.py
    for no, f, sg, kind in BOATS:
        l = 7.7 if kind == 'cutter' else 9.14; x = ft(f); y = sg*12.45; boats.append(dict(no=no, x=r3(x), y=r3(y), z=r3(zb(x)+.35), side=sg, t=LAUNCH[no], mesh=kind, dv=[[r3(x+s*(l/2-.6)), r3(zb(x+s*(l/2-.6)))] for s in (-1, 1)])); [put('davit', x+s*(l/2-.6), sg*12.2, zb(x), 0 if sg > 0 else 180) for s in (-1, 1)]
    for sg in (-1, 1): put('collapsible', ft(228), sg*4.4, zb(ft(228))+rf+.05, 0)
    for a, b, h in ((249, 5.9, rf), (258, 5.2, rf), (352, 7.4, 0), (380, 7.4, 0), (478, 6.0, 0), (502, 6.0, 0), (395, 5, 1), (470, 5, 1), (420, 9, 1), (450, 9, 1), (530, 7, 1), (555, 7, 1), (590, 6, 1), (635, 6, 1), (655, 5, 0)):
        for sg in (-1, 1): put('cowl_big' if h == 0 else 'cowl', ft(a), sg*b, zb(ft(a))+(rf if sg > 0 and a in (352, 380) else h), 0 if (a//2) % 2 else 180)      # to starboard on the roof of the gymnasium
    for f, l, a in ((405, 1, 0), (432, 1, 0), (458, 1, 0), (535, 1, 0), (586, 1, 0), (633.5, 1, 90)): put('skylight', ft(f), 0, zb(ft(f))+l, a)      # clear of the funnel casings
    for f, y in ((372, 4.6), (350, -4.6), (500, 8.5), (508, -8.5)): put('ventbox', ft(f), y, zb(ft(f))+(rf if f < 400 else 0))
    put('dome', 31.0, 0, zb(31.0)+rf+.02); put('dome_aft', -39.6, 0, zb(-39.6)+1.02); put('bridge', ft(185), 0, zb(ft(185)))
    # clock and cherub of the forward grand staircase, on the landing between A and boat deck
    x = ft(308); za, zq = Z['A']+float(G_sheer(x)), zb(x); zm = (za+zq)/2; put('clock', x-.12, 0, zm+.02, 180); put('cherub', 29.70-.1, 0, za, 180)
    i = 0                                                              # oil paintings over the other half landings (gen_mesh.grand)
    for e in D['stairs']:
        if 'grand' in e['name'] and e['kind'] == 'grand' and (e['name'], e['lo']) != ('grand_fwd', 'A'): xm = (e['x0']+e['x1'])/2; c_ = lambda d: Z[d]+float(G_sheer(xm)); put(f'canvas{i}', e['x1']-.03-.002, 0, (c_(e['lo'])+c_(e['hi']))/2+.50, 180); i += 1
    cz = lambda d, x: Z[d]+float(G_sheer(x)); fx = ft(120); put('foremast', fx, 0, cz('B', fx)); mx = ft(690); put('mainmast', mx, 0, zb(mx)-3)
    zf_, zm_ = cz('B', fx)+41, zb(mx)-3+38; mid = (fx-6+mx-6)/2; put('aerial', mid, 0, (zf_+zm_)/2, 0, float(np.degrees(np.arctan2(zf_-zm_, fx-mx))))
    [put('chain_stopper', 121.2, sg*1.453, cz('B', 121.2), -sg*6) for sg in (-1, 1)]      # cables pass through them on their way to the hawse pipes
    for x, y in ((ft(16), 0),): put('anchor', x, y, cz('B', x)); put('crane', x-6, 0, cz('B', x-6), 0)
    for x, y in ((ft(44), -2.2), (ft(44), 2.2), (ft(56), -3.4), (ft(56), 3.4), (ft(850), -3), (ft(850), 3), (ft(835), -4), (ft(835), 4)): put('capstan', x, y, cz('B', x))
    for f in (30, 70, 100, 790, 820, 845):
        for sg in (-1, 1): x = ft(f); y = sg*max(1.2, float(half(x, cz('B', x)))-1.1); put('bollard', x, y, cz('B', x), 0)
    for sg in (-1, 1): put('chain', ft(32), sg*1.6, cz('B', ft(32)), sg*-6)
    put('breakwater', ft(66), 0, cz('B', ft(66)))
    for f, y in ((138, 3.2), (138, -3.2), (744, 7.6), (744, -7.6), (766, 7.6), (766, -7.6)): put('crane', ft(f), y, cz('C', ft(f)), 180 if f in (138, 766) else 0)
    for f, y in ((82, 3), (82, -3), (112, 3), (112, -3)): put('winch', ft(f), y, cz('B', ft(f)))
    for f, y in ((92, 5), (92, -5), (782, 7), (782, -7), (820, 6), (820, -6)): put('cowl', ft(f), y, cz('B', ft(f)), 0)
    for f, y in ((780, 3), (800, 3), (780, -3), (800, -3), (825, 0), (835, 1.5)): FLOOR.append(put('bench', ft(f), y, cz('B', ft(f)), 90))
    bx = ft(828); bz = cz('B', bx)-.03; put('docking_bridge', bx, 0, bz); [put(n, bx+dx, y, bz+2.5, yaw) for n, dx, y, yaw in (('wheel', .05, 0, 180), ('binnacle', .72, 0, 0), ('telegraph', .55, -1.9, 90), ('telegraph', .55, 1.9, 90), ('bridge_phone', .80, -3.1, 180))]
    put('flagstaff', ft(878), 0, cz('B', ft(878))); put('flagstaff', ft(4), 0, cz('B', ft(4)))
    for sg, n in ((-1, 'prop_wing_p'), (1, 'prop_wing_s')): put('bossing' if sg > 0 else 'bossing_p', -119.5, sg*5.7, 3.9); put(n, -120.6, sg*5.7, 3.9)
    put('prop_center', -126.75, 0, 3.6); put('rudder', -129.75, 0, .5)      # in its aperture before the rudder post; the stock stands on the after perpendicular
    X += [[r3(fx-24*.155+.9), 0, r3(cz('B', fx)+24.2), 900, 60]]; deck_gear(cz)
    return boats, X
@functools.lru_cache(None)
def foot(n):                                                           # room taken on the deck; where the table gives none: of the lowest 1.5 m of the piece
    if LIB[n][3] != (0, 0) or n in ('bridge', 'docking_bridge', 'aerial', 'chain', 'breakwater', 'bossing', 'bossing_p', 'rudder'): return LIB[n][3]
    if n in ('foremast', 'mainmast'): return (1.6, 1.6)                # without the rigging
    P = shape(n)[0]; P = P[P[..., 2].min(1) < 1.5].reshape(-1, 3); return (2*float(abs(P[:, 0]).max()), 2*float(abs(P[:, 1]).max())) if len(P) else (0, 0)
def deck_gear(cz):
    """Small gear of the open decks: lifebuoys on the rails, lockers, mushroom ventilators, fairleads, coils, deck games. Keeps clear of doors, steps and everything that already stands there."""
    DK = [r for r in D['rooms'] if r['deck'] in ('BOAT', 'A', 'B') and r['type'] in ('deck', 'promenade2')]; busy = collections.defaultdict(list)
    for n, v in AT.items():
        for a in v:
            for d in ('BOAT', 'A', 'B', 'C'):
                if -.4 < a[2]-cz(d, a[0]) < 1.6: w = foot(n); c, s_ = abs(np.cos(np.radians(a[3]))), abs(np.sin(np.radians(a[3]))); hx, hy = (w[0]*c+w[1]*s_)/2, (w[0]*s_+w[1]*c)/2; busy[d].append((a[0]-hx, a[1]-hy, a[0]+hx, a[1]+hy))
    for t in D['stairs']:
        for d in {t['lo'], t['hi']} & {'BOAT', 'A', 'B', 'C'}: busy[d].append((t['x0']-1.6, t['y0']-.6, t['x1']+1.6, t['y1']+.6))
    for e in D['doors']:
        if e['deck'] in ('BOAT', 'A', 'B', 'C'): o = e['w']/2+.5; busy[e['deck']].append((e['x']-1.2, e['y']-o, e['x']+1.2, e['y']+o) if e['axis'] == 'x' else (e['x']-o, e['y']-1.2, e['x']+o, e['y']+1.2))
    def gear(n, d, x, y, yaw=0, pad=.15, dz=0, room=True):
        w = foot(n); k = round(yaw/90) % 2; hx, hy = (w[1]/2, w[0]/2) if k else (w[0]/2, w[1]/2); b = (x-hx, y-hy, x+hx, y+hy)
        if room and not any(r['deck'] == d and r['x0']+.1 <= b[0] and b[2] <= r['x1']-.1 and r['y0']+.05 <= b[1] and b[3] <= r['y1']-.05 for r in DK): return False
        if any(b[0]-pad < o[2] and b[2]+pad > o[0] and b[1]-pad < o[3] and b[3]+pad > o[1] for o in busy[d]): return False
        busy[d].append(b); t = put(n, x, y, cz(d, x)+dz, yaw); abs(dz) < .03 and FLOOR.append(t); return True
    edge = lambda d, x: float(bw(d, x))
    for d, X, step in (('BOAT', (-78, 67), 13), ('B', (-137, -108), 9), ('B', (92, 127), 10), ('B', (-95, -69), 12)):
        for x0 in np.arange(X[0], X[1], step):                         # lifebuoys on the inside of the rail
            for sg in (-1, 1):
                for dx in (0, 1.2, -1.2, 2.4, -2.4, 3.6):
                    x = float(x0+dx); y = sg*(edge(d, x)-.13); slope = float(np.degrees(np.arctan2(edge(d, x+.5)-edge(d, x-.5), 1)))
                    if d == 'BOAT' and any(abs(x-ft(f)) < 5.4 and sg == s_ for _, f, s_, _ in BOATS): continue
                    b = (x-.42, min(y, y-sg*.2), x+.42, max(y, y-sg*.2))
                    if any(b[0] < o[2] and b[2] > o[0] and b[1] < o[3] and b[3] > o[1] for o in busy[d]): continue
                    put('lifebuoy', x, y, cz(d, x)+.62, 270+slope if sg > 0 else 90-slope); break
    for f, y in ((205, 7.4), (262, 9.2), (296, 9.2), (330, 9.2), (430, 9.2), (468, 9.2), (520, 9.2), (566, 9.2), (600, 9.2), (640, 9.2), (664, 6), (676, 3)):
        for sg in (-1, 1): any(gear('locker', 'BOAT', ft(f)+dx, sg*(y+dy), 270 if sg > 0 else 90) for dx in (0, 1.5, -1.5, 3, -3) for dy in (0, -1.2, -2.2, .4))
    for f, y in ((222, 9.6), (285, 9.9), (344, 9.9), (408, 9.9), (444, 9.9), (486, 9.9), (536, 9.9), (578, 9.9), (625, 9.9), (652, 8), (670, 9), (682, 5)):
        for sg in (-1, 1): any(gear('mushroom', 'BOAT', ft(f)+dx, sg*(y+dy)) for dx in (0, .8, -.8, 1.6) for dy in (0, -.6, .6))
    for f, y in ((22, .9), (38, 3.4), (50, 5), (64, 6), (98, 3.4), (104, 7), (116, 7.4), (126, 6), (790, 5), (806, 6), (842, 5.4), (858, 3), (868, 2)):
        for sg in (-1, 1): gear('mushroom', 'B', ft(f), sg*y)
    for f in (18, 44, 86, 118, 786, 812, 838, 860):                    # rope leads through the bulwark: fairleads at the edge, coils beside the bollards
        for sg in (-1, 1): x = ft(f); a = float(np.degrees(np.arctan2(edge('B', x+.5)-edge('B', x-.5), 1))); gear('fairlead', 'B', x, sg*(edge('B', x)-.42), 90+sg*a, room=False)
    for f in (34, 60, 74, 104, 794, 816, 849):
        for sg in (-1, 1): x = ft(f); any(gear('rope_coil', 'B', x+dx, sg*(edge('B', x)-2.2-dy), 0) for dy in (0, .8, 1.6) for dx in (0, .8, -.8))
    any(gear('bell', 'B', ft(f), 0, 0) for f in (108, 104, 100, 125))
    for f in (640, 664): [any(gear('quoits', 'BOAT', ft(f)+dx, sg*y, 0) for y in (11.2, 10.4, 6) for dx in (0, 1, 2, -1, -2)) for sg in (-1, 1)]
    for f in (150, 300, 480): [any(gear('quoits', 'A', ft(f)+dx, sg*12.4, 0) for dx in (0, 1, 2, -1, -2)) for sg in (-1, 1)]
    for f in (655, 668, 680):                                          # second class sat out here, aft on the boat deck
        for sg in (-1, 1): [gear('bench', 'BOAT', ft(f), sg*y, 90, .5) for y in (4.6, 8.2)]
    trimmings.decks(cz, edge, gear, busy, BOATS); trimmings.roofs(cz, ROOMS)
OF = dict(smoking_room='smoke', smoke2='smoke', smoke3='smoke', officers_smoke='smoke', library2='library', general3='general', reading_room='reading', gymnasium='gym', squash_court='squash', squash_gallery='squash', swimming_bath='pool', turkish_bath='turkish', turkish_cooling='turkish', turkish_shampoo='turkish', cafe_parisien='cafe', restaurant_reception='restaurant', post_office='post', mail_room='mail', galley='galley', galley3='galley', crew_galley='galley', pantry='pantry', pantry2='pantry', engineers_mess='mess', crew_mess='mess', engineer='engineers', reciprocating_engine_room='engine', turbine_room='engine', electric_engine_room='electric', steering_gear='steering', cold_store='cold', officer='officers', maids_saloon='maids', wheelhouse='bridge', scotland_road='scotland', engine_stores='store', promenade2='promenade', bath='bath', chart_room='chart')
STAIR = {'grand_stair', 'aft_grand_stair', 'hall2', 'hall3', 'spiral_hall', 'open_space3'}
def door_signs(R):
    """Enamel plates over the doors, on the side one comes from; at the stairs the deck and the way to the boats."""
    by = {r['id']: r for r in R}; seen = collections.Counter()
    for e in D['doors']:
        a, b = by[e['a']], by[e['b']]
        if e['kind'] == 'open': continue
        for r, q in ((a, b), (b, a)):                                  # sign for room r, seen from q
            k = OF.get(r['type'], r['type']); k = 'gents' if r['type'] == 'lav' and r['id'] % 2 else 'ladies' if r['type'] == 'lav' else 'stairs' if r['type'] in STAIR and q['type'] not in STAIR else 'wtd' if e['kind'] == 'wtd' else 'wine' if r['type'] == 'cold_store' and r['id'] % 4 == 0 else ('stewards' if r['x0'] < 60 else ('firemen', 'seamen')[r['id'] % 2]) if r['type'] in ('crew', 'crew_dorm') else k
            if k in ('scotland', 'promenade') and q['type'] not in STAIR | {'corr'}: continue
            if k not in signs.SIGNS or q['out'] and q['open'] or seen[r['id'], q['id']] > 1 or q['type'] == 'machinery_void': continue
            seen[r['id'], q['id']] += 1; T = .065; low = q['h'] < 2.2; z = q['z']-float(G_sheer((q['x0']+q['x1'])/2))+float(G_sheer(e['x']))+(1.62 if low else 2.10 if q['h'] < 2.45 else 2.22); dx = dy = 0
            if low:                                                    # no room over the door on the lowest decks: beside it, where the wall is free
                v, lo, hi = ('y', q['y0'], q['y1']) if e['axis'] == 'x' else ('x', q['x0'], q['x1']); W = LIB['sg_'+k][3][1]/2; F = lambda o: lo+.05 < e[v]+o-W and e[v]+o+W < hi-.05 and not any(np.hypot(t[0]-e['x']-(0 if v == 'y' else o), t[1]-e['y']-(o if v == 'y' else 0)) < W+max(LIB[n][3])/2 and z-1.9 < t[2] < z+.15 for n in AT if n in LIB for t in AT[n])
                o = next((o for o in (e['w']/2+W+.10, -e['w']/2-W-.10) if F(o)), None)
                if o is None: continue
                dx, dy = (0, o) if v == 'y' else (o, 0)
            if e['axis'] == 'x': s = 1 if (q['x0']+q['x1'])/2 > e['x'] else -1; put('sg_'+k, e['x']+s*T, e['y']+dy, z, 0 if s > 0 else 180)
            else: s = 1 if (q['y0']+q['y1'])/2 > e['y'] else -1; put('sg_'+k, e['x']+dx, e['y']+s*T, z, 90 if s > 0 else 270)
def extras(s):                                                         # third set of fittings (details3), placed where the first two left room
    t, h, A_, w, p = s.r['type'], s.r['h'], s.L*s.W, s.wall, (s.r['id']*0.618034) % 1; n = lambda k, x: [near_wall(s, x) for _ in range(k)]
    hoist = lambda k: h < 4 and [put('chain_hoist', x, s.cy+(1.2 if i % 2 else -1.2), s.z(x)+h-.16) for i, x in enumerate(np.linspace(s.x0+2, s.x1-2, k)) if s.L > 5 and h > 2.05 and s.free((x-.3, s.cy+(1.2 if i % 2 else -1.2)-.3, x+.3, s.cy+(1.2 if i % 2 else -1.2)+.3))]
    if t in ('hall3', 'open_space3', 'dining2', 'dining3', 'general3', 'smoke2', 'smoke3', 'library2', 'crew_mess', 'engineers_mess', 'hospital', 'barber', 'spiral_hall', 'officers_smoke', 'post_office'): [w('radiator', k, 'any') for k in ('PSAF' if A_ > 150 else 'PS' if A_ > 40 else 'P')]; t in ('hall3', 'open_space3') and (w('sand_bin', 'AFPS', 'any'), s.hang('wall_clock', 'AFPS', 1.85, 'any'))
    if t.startswith('boiler_room'): [s.hang('kilroy', k, 2.15, 'any') for k in 'AFAF']; s.hang('telegraph_wall', 'AF', 1.65); s.hang('telegraph_wall', 'FA', 1.65); [w('ash_ejector', k, 'any', pad=.05) for k in 'AF']; w('water_cask', 'AF', 'any'); s.hang('tool_board', 'AF', .85, 'any'); n(1, 'toolbox')
    elif t in ('reciprocating_engine_room', 'turbine_room', 'electric_engine_room', 'workshop', 'steering_gear', 'engine_stores'):
        [s.hang('tool_board', k, .85, 'any') for k in ('AF' if t != 'engine_stores' else 'P')]; n(3 if A_ > 150 else 1, 'toolbox'); t[:4] in ('reci', 'turb', 'elec') and (s.hang('telegraph_wall', 'FA', 1.6), s.hang('wall_fan', 'AFPS', min(1.95, h-.50), 'any')); t in ('workshop', 'steering_gear', 'engine_stores') and hoist(3 if A_ > 150 else 1); k_ = s.r['id']
        for n_, z_ in dict(reciprocating_engine_room=(('bolt_rack', .75), ('rings', .1), ('tackle', .2), ('spindles', .5), ('bolt_rack', .75)), turbine_room=(('spindles', .5), ('tackle', .2), ('bolt_rack', .75)), electric_engine_room=(('bolt_rack', .75), ('tackle', .2)), workshop=(('spindles', .5), ('bolt_rack', .75), ('tackle', .2), ('rings', .1)), steering_gear=(('tackle', .2), ('bolt_rack', .75)), engine_stores=(('rings', .1), ('spindles', .5), ('bolt_rack', .75), ('tackle', .2), ('spindles', .5))).get(t, ()): s.hang(n_, 'PSAF'[k_ % 4:]+'PSAF'[:k_ % 4], z_, 'any'); k_ += 1
        [s.wall(n_, 'SPFA' if k_ % 2 else 'PSAF', 'any') for n_ in dict(reciprocating_engine_room=('brasses', 'drums', 'brasses'), turbine_room=('valves', 'drums'), electric_engine_room=('drums',), workshop=('valves', 'brasses'), engine_stores=('valves', 'drums', 'brasses'), steering_gear=('drums', 'valves', 'lockers', 'shelf2')).get(t, ())]; n(2 if t != 'steering_gear' else 1, 'waste')
    elif t in ('hall3', 'open_space3', 'berths3') and A_ > 45: [s.hang('bostwick', k, 0, 'any') for k in 'PS']; [w(('luggage_pile', 'luggage_pile2')[i % 2], k, 'any', pad=.04) for i, k in enumerate('PSAFPS'[:6 if A_ > 150 else 3])]; w('water_cask', 'AFPS', 'any'); n(5 if A_ > 120 else 2, 'bundle'); n(1, 'suitcase_open')
    elif t == 'hall3': n(2, 'bundle'); s.hang('bostwick', 'PSAF', 0, 'any')
    elif t == 'scotland_road': s.L > 6 and (s.hang('bostwick', 'AF', 0, 'any'), n(1, 'mop'), p < .5 and n(1, 'toolbox'))
    elif t == 'corr': s.L > 9 and s.W > 1.3 and p < .5 and n(1, 'mop')
    elif t in ('crew_mess', 'engineers_mess'):
        w('dresser', 'PSAF', 'any'); w('water_cask', 'AFPS', 'any'); w('bread', 'FAPS', 'any'); w('lockers', 'SPFA', 'any'); [(s.hang('hooks', k, 1.7, 'any'), s.hang(c, k, 1.7, 'any')) for k, c in (('P', 'coat2'), ('S', 'coat3'))]; s.hang('plate_rack', 'PSAF', 1.35, 'any'); s.hang('fire_buckets', 'SPAF', 1.5, 'any'); s.hang('barometer', 'AFPS', 1.2, 'any'); [loose(s, k, 1) for k in ('sea_chest', 'bucket', 'stool3', 'concertina', 'cap', 'boots')]; s.hang('wall_fan', 'AFPS', min(1.95, h-.50), 'any')
    elif t == 'crew_dorm': w('water_cask', 'AFPS', 'any'); w('drying_rack', 'PSAF', 'any'); n(3, 'bundle')
    elif t in ('pantry', 'pantry2', 'galley', 'galley3', 'crew_galley'): [w('dresser', k, 'any', pad=.04) for k in ('PS' if A_ > 60 else 'P')]; 'galley' in t and [w('dough_trough', k, 'any', pad=.05) for k in ('AF' if A_ > 60 else 'A')]; [s.hang('wall_fan', k, min(1.95, h-.50), 'any') for k in ('AF' if A_ > 60 else 'A')]; n(1, 'mop'); w('drying_rack', 'AFPS', 'any')
    elif t == 'linen': w('mangle', 'PSAF', 'any', pad=.05) or s.at('mangle', s.cx, s.cy, 0); w('iron_table', 'AFPS', 'any', pad=.05) or s.at('iron_table', s.cx-1, s.cy, 90); w('drying_rack', 'AFPS', 'any')
    elif t == 'lav': p < .6 and n(1, 'mop')
    elif t == 'hospital': s.hang('stretcher', 'PSAF', .5, 'any'); p < .6 and n(1, 'wheelchair'); w('drying_rack', 'AFPS', 'any')
    elif t == 'surgery': n(1, 'wheelchair'); s.hang('wall_fan', 'AFPS', min(1.95, h-.50), 'any')
    elif t in ('smoking_room', 'smoke2', 'purser', 'office', 'officers_smoke'): s.hang('half_model', 'AFPS', 1.62, 'any'); s.hang('wall_fan', 'PSAF', min(1.95, h-.50), 'any')
    elif t == 'hall2':
        s.r['deck'] in 'BCD' and s.hang('half_model', 'AFPS', 1.6, 'any'); s.hang('wall_clock', 'AFPS', 1.85, 'any'); [w('radiator', k, 'any') for k in ('PS' if A_ > 100 else 'PSAF')[:3]]
        for k in range(1+(A_ > 100)):
            if mirrored(s): s.on(('flowers2', 'table_lamp', 'flowers')[(s.r['id']+k) % 3], -.02, 0); s.on('letters', .03, -.34, 20); s.on('newspaper', -.01, .33, 12)
        w('paper_stand', 'AFPS', 'any'); [s.hang(k, 'PSAF', 1.42, 'any') for k in ('wall_bracket', 'wall_bracket2')]; [w('chair_mah', k, 'any') for k in ('AF' if A_ < 60 else '')]; w('sand_bin', 'AF', 'any') if s.r['deck'] in 'EFG' else w('coat_stand', 'PSAF', 'any')
    elif t in ('library2', 'reading_room', 'captain', 'lounge'): n(1, 'globe'); t == 'captain' and s.hang('half_model', 'AFPS', 1.62, 'any')
    elif t in ('marconi', 'gymnasium', 'restaurant', 'cafe_parisien', 'maids_saloon'): s.hang('wall_fan', 'AFPS', min(1.95, h-.50), 'any')
    elif t == 'squash_gallery': [w('bench', k, 'any') for k in 'PSA']; [s.hang(k, 'APSF', h_, 'any') for k, h_ in (('notice', 1.2), ('rackets', 1.5), ('hooks', 1.7), ('coat3', 1.7), ('wall_clock', 1.85), ('pic5', 1.2))]; loose(s, 'umbrellas', 1)
    elif t == 'cloakroom': s.grid('coat_rail', 1.9, 2.5, None, .7); w('luggage_pile2', 'AFPS', 'any', pad=.08); s.hang('hooks', 'PSAF', 1.7, 'any'); w('counter_oak', 'FA', 'any'); loose(s, 'umbrellas', 1)
    elif t in ('cab1', 'cab2', 'suite', 'cab3', 'officer'): p < (.34 if t != 'cab3' else .22) and A_ > 5 and near_wall(s, 'suitcase_open'); t == 'cab3' and p > .55 and near_wall(s, 'bundle')
    elif t == 'engineer': p < .4 and near_wall(s, 'toolbox')
def lay(s, e, n, tries=7, jitter=35):                                  # somewhere level on the piece e, clear of what lies there
    (m, t), (d, w), (a, b) = e[:2], LIB[e[0]][3], LIB[n][3]; R = np.hypot(a, b)/2*.85; g = lambda v, r: round(round(s.q.uniform(-max(0, v/2-r), max(0, v/2-r))/.04)*.04, 3); c, k = np.cos(np.radians(t[3] if len(t) > 3 else 0)), np.sin(np.radians(t[3] if len(t) > 3 else 0))
    for _ in range(tries):
        dx, dy = g(d, min(a, b)/2+.02), g(w, min(a, b)/2+.02); x, y = t[0]+dx*c-dy*k, t[1]+dx*k+dy*c; h = top(m, dx, dy)
        if any(np.hypot(x-u[0], y-u[1]) < R+np.hypot(*LIB[o][3])/2*.8 for o, u in s.kids.get(id(t), [])) or max(abs(top(m, round(dx+i*a*.4, 3), round(dy+j*b*.4, 3))-h) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))) > .035 or m.startswith('washstand') and abs(h-.835) > .01: continue
        s.log.append(e); s.on(n, dx, dy, 0, jitter); s.log.pop(); return True
    return False
TABLES = ('dressing_table', 'desk', 'table_tea', 'bedside', 'washstand', 'washstand1', 'table_card', 'writing_table'); SOFT = ('bed_brass', 'bed_single', 'berth_box', 'sofa', 'chaise', 'berth2', 'bunk', 'settee3')
def belongings(s):                                                     # fourth set (details4): windows, brackets, table silver, what people left lying about
    t, h, A_, q = s.r['type'], s.r['h'], s.L*s.W, np.random.default_rng(s.r['id']*13+5); s.q = q; P = q.random; has = lambda K: [e for e in s.log if BASE.get(e[0], e[0]) in K]
    def put_on(K, items, p=1.):
        E = has(K)
        for n in items:
            if E and P() < p: any(lay(s, E[i], n) for i in q.permutation(len(E))[:4])
    def row(n, z, step, walls='PS', deep=False):
        for k in walls:
            lo, hi = (s.x0, s.x1) if k in 'PS' else (s.y0, s.y1); m = max(1, int((hi-lo-.6)/step)); [s.hang(n, k, z, (lo+hi)/2+(i-(m-1)/2)*step, tol=.35, deep=deep) for i in range(m)]
    def cased(n, z, every=1): [s.hang(n, k, z, p[0], tol=.06, deep=True) for i, p in enumerate(ports(s.r)) if i % every == 0 for k in 'PS' if s.r['hull'+k]]      # leaded windows in deep cases, each before a porthole
    def glaze(*N):                                                     # leaded lights before the windows of the deckhouse
        window_curtains(s, 'curtains_g', [w for i, w in enumerate(panes(s)) if not s.hang(N[i % len(N)], w[0], w[4]-s.z(w[3] if w[0] in 'PS' else w[1])-.03, w[3], tol=.12, deep=True, gap=.05)])
    if s.r['sty'] in 'pn' and t not in ('lounge', 'reading_room', 'restaurant', 'smoking_room', 'cafe_parisien', 'verandah', 'gymnasium', 'wheelhouse', 'chart_room', 'navigating_room') and not s.r['out']: window_curtains(s, ('curtains', 'curtains_g')[s.r['id'] % 2] if s.r['sty'] == 'p' else 'curtains')
    if t in ('dining1', 'reception'): cased('win_dining', .98); row('sconce', 1.75, 3.2, 'AF')
    elif t in ('lounge', 'reading_room'): glaze('win_light'); t == 'lounge' and row('win_light', .98, 2.4, 'AF'); row('sconce', 1.75, 2.9, 'PSAF')
    elif t == 'restaurant': cased('win_lounge2', .84, 2); glaze('win_light'); row('sconce', 1.7, 2.9, 'AF')
    elif t == 'smoking_room': glaze('win_smoke', 'win_smoke2'); row('win_smoke', 1.0, 2.6, 'AF'); row('sconce', 1.75, 1.7, 'PSAF')
    elif t in ('grand_stair', 'aft_grand_stair', 'restaurant_reception', 'maids_saloon', 'library2', 'smoke2', 'dining2'): row('sconce', 1.75, 2.9, 'PSAF')
    elif t in ('suite', 'captain'): row('sconce', 1.62, 2.4, 'AF')
    elif t == 'cab1': s.hang('sconce1', 'AFPS', 1.6, 'any'); A_ > 13 and s.hang('sconce1', 'FAPS', 1.6, 'any')
    t in ('cab1', 'cab2', 'cab3', 'berths3', 'engineer') and P() < .75 and s.hang('sg_belts', 'AFPS', 1.92, 'any'); t in ('cargo', 'baggage', 'mail_room', 'library2', 'store', 'linen') and s.hang('sg_smoking', 'AFPS', 1.9, 'any'); t in ('hall2', 'hall3') and s.hang('sg_down' if s.r['deck'] in ('BOAT', 'A') else 'sg_up', 'PSAF', 1.7, 'any')
    if t in ('purser', 'enquiry', 'office', 'marconi', 'post_office', 'officers_smoke', 'surgery', 'chart_room', 'galley1', 'crew_mess', 'engineers_mess', 'engineer', 'barber') or t == 'officer' and P() < .4: s.hang('calendar', 'AFPS', 1.45, 'any')
    if t in ('chart_room', 'navigating_room', 'bridge', 'engineers_office', 'captain'): [lay(s, e, n) for e in has(('chart_table', 'desk'))[:1] for n in ('logbook', 'telegram2', 'telegram')]
    if t == 'marconi': [lay(s, e, n) for e in has(('marconi',)) for n in ('msg_spike', 'headphones', 'cigar_box', 'telegram')]
    if t == 'bath': near_wall(s, 'towel_horse'); P() < .3 and near_wall(s, 'weigh_scale')
    if t in ('gymnasium', 'turkish_shampoo', 'surgery', 'hospital', 'swimming_bath'): near_wall(s, 'weigh_scale'); t in ('swimming_bath', 'turkish_shampoo') and near_wall(s, 'towel_horse')
    if t in ('hall2', 'hall_baths') and A_ > 45: seating(s, 'armchair_red' if s.r['deck'] in 'BCD' else 'chair_mah', 'table_tea', 4.2, 4.0, 'settle', ('newspaper', 'books', 'flowers', 'tea_tray'))
    if t in ('dining1', 'dining2', 'dining3', 'restaurant', 'cafe_parisien', 'verandah', 'reception'):
        for e in has(('table_dining', 'table_dining4', 'table_long', 'table_cafe', 'table_wicker')):
            n = {'dining1': ('menu', 'cruet', ('candelabrum', 'fruit_stand', 'coffee_pot')[q.integers(3)]), 'dining2': ('menu', 'cruet'), 'dining3': ('cruet', 'coffee_pot', 'menu3'), 'restaurant': ('menu', 'cruet'), 'cafe_parisien': ('menu', 'cake_stand'), 'verandah': (('cake_stand', 'coffee_pot', 'menu')[q.integers(3)],), 'reception': (('cake_stand', 'coffee_pot', 'menu', 'opera_glasses')[q.integers(4)],)}[t]; [P() < .8 and lay(s, e, k, 12, 20) for k in n]
        for e in has(('sideboard',)): [lay(s, e, k, 10, 10) for k in ('cloche', 'candelabrum', 'fruit_stand', 'coffee_pot', 'cake_stand')[:3 if t == 'dining3' else 5]]
    elif t in ('pantry', 'pantry2', 'galley'): [P() < .5 and lay(s, e, ('cloche', 'coffee_pot', 'cake_stand', 'cloche')[q.integers(4)], 8) for e in has(('counter',))]
    elif t in ('lounge', 'reading_room', 'library2', 'restaurant_reception', 'grand_stair', 'aft_grand_stair'): [P() < .3 and lay(s, e, ('coffee_pot', 'opera_glasses', 'cake_stand', 'sewing')[q.integers(4)]) for e in has(TABLES)]; put_on(('sofa', 'armchair', 'armchair_red'), ('hat_lady', 'hat_top', 'parasol', 'sewing', 'hat_bowler')); t == 'lounge' and s.wall('table_tea', 'PSAF', 'any') and s.on('gramophone', 0, 0, 0, 20)
    elif t in ('smoking_room', 'smoke2', 'smoke3'): [P() < .3 and lay(s, e, ('cigar_box', 'watch', 'cigar_box')[q.integers(3)]) for e in has(TABLES)]; put_on(('sofa_leather', 'armchair_leather', 'settee3', 'chair_3rd'), ('hat_bowler', 'hat_top', 'hat_bowler') if t != 'smoke3' else ('cap', 'cap', 'cap'))
    elif t in ('suite', 'cab1', 'captain'):
        hi = t == 'suite'; put_on(TABLES, [k for k, p in (('watch', .35), ('opera_glasses', .22), ('medicine', .22), ('kodak', .12), ('cigar_box', .15), ('coffee_pot', .12)) if P() < p and t != 'captain']); put_on(SOFT, [k for k, p in (('hat_lady', .3), ('hat_top', .22), ('hat_bowler', .15), ('parasol', .15), ('hat_boater', .08)) if P() < p and t != 'captain'])
        if t != 'captain' and P() < (.8 if hi else .5): s.hang(('gown', 'gown2', 'gown3')[q.integers(3)], 'AFPS', 1.80, 'any')
        if t != 'captain' and P() < (.35 if hi else .05): w_ = s.wall('table_tea', 'PSAF', 'any'); w_ and s.on('gramophone', 0, 0, 0, 20)
        if t != 'captain' and P() < .12: loose(s, 'toy_train'); loose(s, 'blocks')
    elif t in ('cab2', 'engineer', 'officer'): put_on(TABLES, [k for k, p in (('watch', .3), ('medicine', .25), ('candle', .2), ('kodak', .06), ('cigar_box', .1)) if P() < p]); put_on(SOFT, [k for k, p in ((('hat_bowler', .3), ('hat_boater', .15), ('sewing', .2), ('violin_case', .06), ('hat_lady', .1)) if t == 'cab2' else (('cap', .7),)) if P() < p]); t == 'cab2' and P() < .2 and s.hang('gown3', 'AFPS', 1.86, 'any'); t == 'cab2' and P() < .08 and loose(s, 'blocks')
    elif t in ('cab3', 'berths3'): put_on(('washstand1', 'stool3', 'sea_chest'), [k for k, p in (('candle', .35), ('medicine', .15), ('watch', .1)) if P() < p]); put_on(SOFT, [k for k, p in (('cap', .4), ('lunch', .3), ('sewing', .3), ('violin_case', .07), ('cap', .3)) if P() < p]); P() < .45 and near_wall(s, 'chamber_pot'); A_ > 7 and P() < .16 and (near_wall(s, 'cradle') or s.at('cradle', s.cx, s.cy, 0)); P() < .14 and loose(s, 'blocks'); P() < .06 and loose(s, 'toy_train')
    if t in ('cab2', 'cab3', 'berths3', 'crew', 'crew_dorm', 'engineer') and P() < .3: s.hang('vest_hung', 'AFPS', 1.62, 'any')
    if t in ('crew', 'crew_dorm'): put_on(('bunk',), ['cap']*(1+int(A_ > 25)*2)); put_on(('sea_chest', 'table_long'), ['candle', 'watch'], .4)
    elif t in ('hall3', 'open_space3', 'general3') and A_ > 60:
        t == 'hall3' and s.grid('bench_double', 3.0, 3.1, lambda x, y: P() < .25 and lay(s, s.log[-1], 'cap'), 1.0); loose(s, 'blocks'); loose(s, 'toy_train'); [lay(s, e, ('lunch', 'cap', 'sewing', 'lunch')[q.integers(4)]) for e in has(('table_long', 'settee3', 'bench_long'))[:14] if P() < .55]; loose(s, 'violin_case')
def follows(n): _, lo, hi = shape(n); return hi-lo < 1.25 and max(LIB[n][3]) < 3.3 and n not in slept.COVERS and not n.startswith(('bed_', 'berth', 'bunk'))
def settle():                                                          # low pieces follow the sheer of the deck, and with them what stands on them; high ones stand as plumb as the walls
    U = np.array([t[:4] for n in VAR['rug'] for t in AT.get(n, [])])
    for n, v in AT.items() if len(U) else ():                          # small things on the floor stand on the rug, not in it
        for t in v if 0 < LIB[n][1] < 30 else (): a = np.radians(U[:, 3]); dx, dy = t[0]-U[:, 0], t[1]-U[:, 1]; t[2] = r3(t[2]+.013*bool(((abs(dx*np.cos(a)+dy*np.sin(a)) < 1.05) & (abs(dy*np.cos(a)-dx*np.sin(a)) < .55) & (abs(t[2]-U[:, 2]) < .05)).any()))
    floor, upon = {id(t) for t in FLOOR}, {id(t): p for t, p in UPON}; low = {id(t) for n, v in AT.items() for t in v if id(t) in floor and follows(n)}
    for t in [t for v in AT.values() for t in v]:
        p = upon.get(id(t)); k = float(G_sheer((p or t)[0]+.5)-G_sheer((p or t)[0]-.5))
        if len(t) > 4 or abs(k) < .0015 or not (id(t) in low or p is not None and id(p) in low): continue
        if p is not None: h = t[2]-p[2]; t[2] = r3(t[2]+k*(t[0]-p[0])); t[0] = r3(t[0]-k*h)
        a = np.radians(t[3]) if len(t) > 3 else 0; t[3:] = [t[3] if len(t) > 3 else 0, r3(np.degrees(np.arctan(k*np.cos(a)))), r3(np.degrees(np.arctan(k*np.sin(a))))]
    FLOOR.clear(); UPON.clear()
def one_room(k):
    r, dd, sd, lad, ends = JOBS[k]; AT.clear(); s = Room(r, dd, sd, lad, ends)
    if s.L <= .8 or s.W <= .8: return {}, 0
    r.get('kennel') and s.wall('kennel', 'PSAF', 'any')
    furnish(s); extras(s); belongings(s); trimmings.switches(s); trimmings.trim(s)
    if r['type'] in STAIR and r['h'] > 2 and r['deck'] in signs.SIGNS: s.hang('sg_'+r['deck'], 'AFPS', 1.85); s.hang('sg_'+r['deck'], 'FASP', 1.85); r['deck'] != 'BOAT' and s.hang('sg_to_boats', 'AFSP', 1.70)
    g = s.ensure_paths(s.tg)+(s.ensure_paths(s.tg, 12, heavy=True) if r['sty'] == 's' and sum(LIB[e[0]][1] >= 8 for e in s.log) < 90 else 0) if s.tg and not r['type'].startswith(('boiler', 'recip', 'turb')) else 0
    if r['type'] in ('crew_mess', 'engineers_mess', 'dining3', 'open_space3'): T = [e[1] for e in s.log if e[0] == 'table_long']; [s.drop(e) for e in list(s.log) if e[0] == 'bench_long' and not any(np.hypot(e[1][0]-t[0], e[1][1]-t[1]) < 1. for t in T)]      # benches whose table had to go
    settle(); return {n: v for n, v in AT.items() if v}, g
def build(R, S, L, ends={}):
    global JOBS, ROOMS; ROOMS = R
    dd = collections.defaultdict(list); sd = collections.defaultdict(list)
    SD = {d['id']: d for d in S['doors']}
    for i, e in enumerate(D['doors']): e.update({k: SD[i][k] for k in ('face', 'slide') if k in SD.get(i, {})}); dd[e['a']].append(e); dd[e['b']].append(e)
    od = list(Z); od.sort(key=lambda d: Z[d])
    for t in D['stairs']:
        for r in R:                                                    # shafts also take room on the decks they only pass
            if od.index(t['lo']) <= od.index(r['deck']) <= od.index(t['hi']) and r['x0'] < t['x1'] and r['x1'] > t['x0'] and r['y0'] < t['y1'] and r['y1'] > t['y0']: sd[r['id']].append(t)
    O_ = [q for q in R if q['type'] in ('deck', 'promenade2', 'well_deck', 'private_promenade', 'cafe_parisien')]; JOBS = []; KEN = max((q for q in R if q['type'] == 'store' and q['deck'] == 'F'), key=lambda q: (q['x1']-q['x0'])*(q['y1']-q['y0']), default=dict(id=-1))['id']      # one store on F deck keeps the passengers' dogs
    for r in R:
        if r['type'] in ('casing', 'roof', 'hatch', 'machinery_void', 'firemens_tunnel', 'well_deck'): continue
        lad = [l for l in S['ladders'] if r['x0']-.3 <= l['x'] <= r['x1']+.3 and r['y0']-.3 <= l['y'] <= r['y1']+.3 and l['z0']-.8 <= r['z'] <= l['z1']+.8]; t = lambda q: q['deck'] == r['deck'] and q is not r
        glass = ''.join(k for k, c in dict(P=lambda q: abs(q['y1']-r['y0']) < .1 and q['x0'] < r['x1']-.2 and q['x1'] > r['x0']+.2, S=lambda q: abs(q['y0']-r['y1']) < .1 and q['x0'] < r['x1']-.2 and q['x1'] > r['x0']+.2, A=lambda q: abs(q['x1']-r['x0']) < .1 and q['y0'] < r['y1']-.2 and q['y1'] > r['y0']+.2, F=lambda q: abs(q['x0']-r['x1']) < .1 and q['y0'] < r['y1']-.2 and q['y1'] > r['y0']+.2).items() if any(t(q) and c(q) for q in O_)); JOBS.append(({**r, 'kennel': r['id'] == KEN, 'glass': glass, 'wins': [w[1:] for w in S['wins'] if w[0] == r['id']]}, dd[r['id']], sd[r['id']], lad, ends.get(r['id'], ())))
    import concurrent.futures as cf, multiprocessing as mp
    with cf.ProcessPoolExecutor(16, mp_context=mp.get_context('fork')) as X: res = list(X.map(one_room, range(len(JOBS)), chunksize=12))
    AT.clear()
    for (r, *_), (a, g) in zip(JOBS, res): [AT[n].extend(v) for n, v in a.items()]; GONE[r['type']] += g
    for t in D['stairs']:                                              # gates in the forward face of the lift shafts
        if t['kind'] == 'lift':
            z = Z[t['lo']]+float(G_sheer(t['x1'])); [put('lift_gate', t['x1']-.004, (t['y0']+t['y1'])/2+d, z, 0) for d in (-1.80, 0, 1.80)]; [put('sg_lifts', (t['x0']+t['x1'])/2, y+e*.03, z+1.90, 90*e % 360) for y, e in ((t['y0'], -1), (t['y1'], 1))]
    door_signs(R); trimmings.doors(R); trimmings.LAD = S['ladders']; trimmings.voids(R, L); print('removed for free passage:', sum(GONE.values()), {k: v for k, v in GONE.most_common(8) if v}); boats, extra = outside(L)
    settle(); scuttles(R)
    from bisect import bisect
    for e in D['stairs']:                                              # no lustres in the wells of the grand staircases, they would hang before the paintings and low over the landings: brackets beside the canvas instead
        if e['kind'] != 'grand' or (e['name'], e['lo']) == ('grand_fwd', 'A'): continue
        xm = (e['x0']+e['x1'])/2; za, zb_ = (Z[d]+float(G_sheer(xm)) for d in (e['lo'], e['hi'])); zm = (za+zb_)/2; H = [l for l in L if len(l) == 5 and e['x0'] < l[0] < e['x1'] and abs(l[1]) < 2.7 and za+.5 < l[2] < zb_]
        for l in H: L.remove(l)
        for sg in (-1, 1): put('sconce', e['x1']-.052, sg*1.42, zm+1.18, 180); L.append([r3(e['x1']-.32), sg*1.42, r3(zm+1.38), 330, 9, 0])
    for l in L:                                                        # visible fitting for every lamp
        if len(l) > 5: continue                                        # light only, no fixture
        x, y, z, lum, rad = l[:5]; kind = 'lamp_bulkhead'; best = None
        for r in R:
            if r['x0'] <= x <= r['x1'] and r['y0'] <= y <= r['y1'] and r['z']+.5 < z < r['z']+max(r['h'], 2)+1 and (best is None or r['z'] > best['z']): best = r
        if best is None: continue
        big = best['type'] in ('dining1', 'lounge', 'grand_stair', 'aft_grand_stair', 'reception', 'restaurant', 'smoking_room', 'reading_room'); kind = 'lamp_crystal' if big else 'lamp_bowl' if best['sty'] in 'pn' else 'lamp_bulkhead'; ceil = best['z']-float(G_sheer((best['x0']+best['x1'])/2))+float(G_sheer(x))+best['h']; l[2] = r3((ceil if best['h'] < 6 else z)-.24); put(kind, x, y, ceil if best['h'] < 6 else z+.05)
    for b in slept.COVERS:                                             # the blankets of the beds that were slept in
        for t in AT.get(b, []): [AT[c].append(list(t)) for c in slept.of(b, t[0], t[1])]
    P = {n: dict(mass=LIB[n][1], vol=LIB[n][2], coll=bool(LIB[n][4]), at=a) for n, a in sorted(AT.items())}
    for i in range(1, 7):                                              # glow of the open ash pits
        r = next(r for r in R if r['type'] == f'boiler_room_{i}')
        for t in [a for a in AT['boiler' if i > 1 else 'boiler1'] if r['x0'] < a[0] < r['x1']]:
            for sg in ((-1, 1) if i > 1 else (1,)): extra.append([r3(t[0]+sg*(3.75 if i > 1 else 2.3)), t[1], r3(t[2]+1.5), 260, 6, 1])
    return P, extra, boats
import trimmings                                                       # needs the names above
