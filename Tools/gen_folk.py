"""Where the people are and when: Data/level.json + the figures of folk_cast.py -> Data/folk.json. Minutes after the collision; each entry [figure, x, y, z, yaw, from, to, {material swaps}]. Nobody is named: the scenes follow what survivors described, the faces are invented."""
import functools, json, pathlib, struct, sys
import numpy as np
R = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R/'Tools')); from furnish import G_sheer
from meshlib import Mesh
L = json.load(open(R/'Data/level.json')); FI = {p.stem: json.loads(p.read_text()) for p in sorted((R/'build/folk').glob('*.json'))}; RO = {r['id']: r for r in L['rooms']}; q = np.random.default_rng(1912); OUT = []; A = np.asarray
DZ = {}
for r in L['rooms']: DZ.setdefault(r['deck'], r['z']-float(G_sheer((r['x0']+r['x1'])/2)))
def fz(r, x): return DZ[r['deck']]+float(G_sheer(x)) if r['deck'] in DZ else r['z']
_b = {}
def box(n):                                                             # bounds of a fitting, metres
    if n not in _b:
        f = R/f'build/mesh/{n}.tmesh'
        if not f.exists(): _b[n] = None
        else:
            b = f.read_bytes(); o = 12; k = struct.unpack_from('<i', b, 8)[0]
            for _ in range(k): o += 4+struct.unpack_from('<i', b, o)[0]
            nv = struct.unpack_from('<i', b, o)[0]; V = np.frombuffer(b, '<f4', nv*3, o+4).reshape(-1, 3)/100; _b[n] = (V.min(0), V.max(0), V)
    return _b[n]
LOW = {n for n in L['props'] if (b := box(n)) is None or b[1][2]-b[0][2] < .07 and b[1][2] < .1 or n.startswith(('runner', 'door_mat', 'rug', 'carpet'))}            # lies flat: one stands on it
ALL = [(n, t) for n, p in L['props'].items() for t in p['at'] if n not in LOW]; PX = A([[t[0], t[1], t[2]] for _, t in ALL])
def solid(r):                                                           # footprints standing on the floor of room r: (x, y, half x, half y, cos, sin)
    i = np.where((PX[:, 0] > r['x0']-1) & (PX[:, 0] < r['x1']+1) & (PX[:, 1] > r['y0']-1) & (PX[:, 1] < r['y1']+1) & (abs(PX[:, 2]-r['z']) < 2.4))[0]; O = []
    for k in i:
        n, t = ALL[k]; b = box(n); z = fz(r, t[0])
        if b is None or t[2]+b[0][2] > z+1.95 or t[2]+b[1][2] < z+.06: continue
        a = np.radians(t[3]); c, s = np.cos(a), np.sin(a); m = (b[0]+b[1])/2; O.append((t[0]+m[0]*c-m[1]*s, t[1]+m[0]*s+m[1]*c, (b[1][0]-b[0][0])/2, (b[1][1]-b[0][1])/2, c, s))
    return A(O) if O else np.zeros((0, 6))
_f = {}
def fits(n, x, y, z, yaw, lim=60, seat=None):                           # the real body of the figure against fittings and steel: not in a stair, a post or a hat on the chair
    import folkclash as fc
    if n not in FI: return True
    k = (n, round(float(x), 3), round(float(y), 3), round(float(z), 3), round(float(yaw), 1), seat)
    if k not in _f: _f[k] = max(fc.around(*k[:5], seat).values(), default=0)
    return _f[k] < lim
TAKEN = []                                                              # x, y, z, t0, t1, figure
DOORS = A([[d['x'], d['y'], d['z']] for d in L['doors']]); LAD = A([[l['x'], l['y'], l['z0'], l['z1']] for l in L['ladders']])
_s = {}
def gap(r, x, y):                                                       # clear distance to fittings
    O = _s[r['id']] if r['id'] in _s else _s.setdefault(r['id'], solid(r))
    if not len(O): return 9.
    dx, dy = x-O[:, 0], y-O[:, 1]; u = abs(dx*O[:, 4]+dy*O[:, 5])-O[:, 2]; v = abs(-dx*O[:, 5]+dy*O[:, 4])-O[:, 3]; return float((np.hypot(np.maximum(u, 0), np.maximum(v, 0))+np.minimum(np.maximum(u, v), 0)).min())
@functools.lru_cache(None)
def about(i):                                                           # what matters near room i: doors, ladders, stairs, rooms standing in it
    r = RO[i]; z = r['z']; b = (r['x0']-1.5, r['x1']+1.5, r['y0']-1.5, r['y1']+1.5); near = lambda P: P[(P[:, 0] > b[0]) & (P[:, 0] < b[1]) & (P[:, 1] > b[2]) & (P[:, 1] < b[3])]; S = []
    for s in L['stairs']:
        w = A(s['way']); lo, hi = w.min(0)-.7, w.max(0)+.7
        if s['z0']-2 < z < s['z1']+2 and lo[0] < b[1] and hi[0] > b[0] and lo[1] < b[3] and hi[1] > b[2]: S.append((s['z0']-.5, s['z1']+.5, lo[0], hi[0], lo[1], hi[1]))
    return near(DOORS), near(LAD), S, [(o['x0']-.25, o['x1']+.25, o['y0']-.25, o['y1']+.25) for o in RO.values() if o['deck'] == r['deck'] and o['id'] != i and not (o['out'] and r['out']) and o['x0'] < r['x1'] and o['x1'] > r['x0'] and o['y0'] < r['y1'] and o['y1'] > r['y0']]
def free(r, x, y, t0, t1, d=.30, edge=.35, between=.62, doors=1.0):
    if not (r['x0']+edge < x < r['x1']-edge and r['y0']+edge < y < r['y1']-edge): return False
    z = fz(r, x); D, K, S, I = about(r['id'])
    if doors and ((np.hypot(D[:, 0]-x, D[:, 1]-y) < doors) & (abs(D[:, 2]-z) < 1)).any(): return False
    if ((np.hypot(K[:, 0]-x, K[:, 1]-y) < 1.1) & (K[:, 2] < z+1) & (K[:, 3] > z-1)).any(): return False
    if any(a < z < b and x0 < x < x1 and y0 < y < y1 for a, b, x0, x1, y0, y1 in S) or any(x0 < x < x1 and y0 < y < y1 for x0, x1, y0, y1 in I): return False
    if r['out'] and abs(y) > half(r, x)-.55: return False
    return gap(r, x, y) > d and all(abs(x-a[0]) > between or abs(y-a[1]) > between or np.hypot(x-a[0], y-a[1]) > between or abs(z-a[2]) > 1 or a[3] >= t1 or a[4] <= t0 for a in TAKEN)
from gen_mesh import half as hull_half
@functools.lru_cache(None)
def half_(d, x): return float(hull_half(x, DZ[d]+float(G_sheer(x))+.3)) if d not in ('A', 'BOAT') else float(min(hull_half(x, 22.), 14.1))
def half(r, x): return half_(r['deck'], round(float(x), 1))
WOOL = ['wool_grey', 'wool_brown', 'wool_navy', 'wool_black', 'wool_green']
def swap(n):                                                            # other cloth for passengers
    sw = {}
    if n.split('_')[0] in ('coat', 'fur', 'poor', 'wife', 'girl', 'boy', 'gent', 'lady'):
        for k in [k[5:] for k in FI[n]['mats'] if k.startswith('folk_')] if n in FI else []:
            if k in WOOL and q.random() < .6 and not (n.startswith('gent') and k == 'wool_black'): sw['folk_'+k] = 'folk_'+str(q.choice(WOOL))
            if k.startswith('velvet') and q.random() < .6: sw['folk_'+k] = 'folk_'+str(q.choice(['velvet_red', 'velvet_green', 'velvet_blue', 'wool_black']))
    return sw
def put(n, x, y, z, yaw, t0, t1, vary=True):
    sw = swap(n) if vary else {}; OUT.append([n, round(float(x), 3), round(float(y), 3), round(float(z), 3), round(float(yaw) % 360, 1), round(float(t0), 2), round(float(t1), 2)]+([sw] if sw else [])); TAKEN.append((x, y, z, t0, t1, n))
def choose(pool, x, y, t0, t1, z=None):                                 # a figure not already standing within sight
    P = list(q.permutation(pool)); near = {a[5] for a in TAKEN if np.hypot(a[0]-x, a[1]-y) < 16 and a[3] < t1 and a[4] > t0 and (z is None or abs(a[2]-z) < 2)}; return next((p for p in P if p not in near), P[0])
def rooms(ty, deck=None): return [r for r in L['rooms'] if r['type'] == ty and (deck is None or r['deck'] == deck)]
# offsets of the hips from the seat's origin and how many can sit side by side
SEATS = dict(armchair_blue=(0, 1), armchair_blue2=(0, 1), sofa_blue=(0, 2), sofa_blue2=(0, 2), armchair=(0, 1), armchair2=(0, 1), armchair_leather=(0, 1), armchair_red=(0, 1), armchair_red2=(0, 1), chair_mah=(0, 1), chair_mah2=(0, 1), chair_mah3=(0, 1), chair_leather=(0, 1), chair_3rd=(0, 1), chair_oak=(0, 1), sofa=(0, 2), sofa2=(0, 2), sofa3=(0, 2), sofa_leather=(0, 2), bench=(0, 2), bench_long=(0, 3), settee3=(0, 2), stool=(0, 1), stool2=(0, 1), stool3=(0, 1), wicker=(0, 1), wicker2=(0, 1))
@functools.lru_cache(None)
def perch(kind):                                                        # the seat itself: its back edge, front edge and height, from the mesh
    T = Mesh.read(R/f'build/mesh/{kind}.tmesh').arrays()[0]; a, b, c = T[:, 0], T[:, 1], T[:, 2]; d = (b[:, 1]-c[:, 1])*(a[:, 0]-c[:, 0])+(c[:, 0]-b[:, 0])*(a[:, 1]-c[:, 1]); k = abs(d) > 1e-12; a, b, c, d = a[k], b[k], c[k], d[k]; H = []
    for x in np.arange(a[:, 0].min(), a[:, 0].max(), .02):
        u = ((b[:, 1]-c[:, 1])*(x-c[:, 0])+(c[:, 0]-b[:, 0])*(.07-c[:, 1]))/d; v = ((c[:, 1]-a[:, 1])*(x-c[:, 0])+(a[:, 0]-c[:, 0])*(.07-c[:, 1]))/d; w = 1-u-v; z = (u*a[:, 2]+v*b[:, 2]+w*c[:, 2])[(u >= 0) & (v >= 0) & (w >= 0)]; H.append((x, z.max() if len(z) else 0))
    H = A(H); on = H[(H[:, 1] > .38) & (H[:, 1] < .53)]; h = float(np.median(on[:, 1])); on = on[abs(on[:, 1]-h) < .035]; return float(on[0, 0]), float(on[-1, 0]), h
WOMEN = ('lady', 'fur', 'wife', 'girl', 'maid', 'boy', 'boat_a', 'boat_b', 'boat_c', 'boat_e')
def seats(r, kinds=None):
    O = []
    for n, (dx, k) in SEATS.items():
        if n not in L['props'] or (kinds and n not in kinds): continue
        for t in L['props'][n]['at']:
            if r['x0'] < t[0] < r['x1'] and r['y0'] < t[1] < r['y1'] and abs(t[2]-r['z']) < 1.2: O += [(n, t, (i-(k-1)/2)*.62) for i in range(k)]
    return O
def place(s, n): kind, t, off = s; a = np.radians(t[3]); b, f, h = perch(kind); dx = max(b+.13, f-(.27 if n.startswith(WOMEN) else .31)) if f-b > .36 else (b+f)/2-.01; dz = float(np.clip(h-.012-.462, -.03, .03)); return t[0]+dx*np.cos(a)-off*np.sin(a), t[1]+dx*np.sin(a)+off*np.cos(a), t[2]+dz, t[3]
def seat(s, n, t0, t1, **k): put(n, *place(s, n), t0, t1, **k)
def sit(r, pool, n, t0, t1, kinds=None, spread=0):
    S = seats(r, kinds); S = [S[i] for i in q.permutation(len(S))] if S else []; k = 0
    for s in S:
        if k >= n: break
        x, y, z = s[1][:3]; a = np.radians(s[1][3]); px, py = x-s[2]*np.sin(a), y+s[2]*np.cos(a)
        if any(np.hypot(px-b[0], py-b[1]) < .5 and abs(z-b[2]) < 1 and b[3] < t1 and b[4] > t0 for b in TAKEN): continue
        f_ = choose(pool, x, y, t0, t1, z)
        if not fits(f_, *place(s, f_), 90, s[0]): continue                # a hat or some needlework lies there, or a table is too near
        seat(s, f_, t0+float(q.uniform(-spread, spread)), t1+float(q.uniform(-spread, spread))); k += 1
    return k
def stand(r, pool, n, t0, t1, area=None, face=None, group=False, spread=0, d=.30, doors=1.0, edge=.35):   # area (x0, x1, y0, y1); face: point to look at, 'out' to the sea, 'wall' back to the nearest wall
    x0, x1, y0, y1 = area or (r['x0'], r['x1'], r['y0'], r['y1']); k = 0; c = None; last = []
    for _ in range(n*200):
        if k >= n: break
        if group and c is not None and len(last) < group: a = q.uniform(0, 2*np.pi); x, y = c[0]+q.uniform(.72, .95)*np.cos(a), c[1]+q.uniform(.72, .95)*np.sin(a)
        else: x, y = q.uniform(x0, x1), q.uniform(y0, y1); c = None
        if not (x0 <= x <= x1 and y0 <= y <= y1) or not free(r, x, y, t0, t1, d, doors=doors, edge=edge):
            if group and c is not None and q.random() < .08: c = None
            continue
        if group and c is None: a = q.uniform(0, 2*np.pi); c = (x+.8*np.cos(a), y+.8*np.sin(a)); last = []
        if group: yaw = np.degrees(np.arctan2(c[1]-y, c[0]-x))+q.normal(0, 10)
        elif face == 'out': yaw = 90*np.sign(y)+q.normal(0, 25)
        elif face == 'wall': dd = [(x-r['x0'], 0), (r['x1']-x, 180), (y-r['y0'], 90), (r['y1']-y, 270)]; yaw = min(dd)[1]+q.normal(0, 14)
        elif face is not None: yaw = np.degrees(np.arctan2(face[1]-y, face[0]-x))+q.normal(0, 18)
        else: yaw = q.uniform(0, 360)
        f_ = choose(pool, x, y, t0, t1, r['z'])
        if not fits(f_, x, y, fz(r, x), yaw): continue
        put(f_, x, y, fz(r, x), yaw, t0+float(q.uniform(-spread, spread)), t1+float(q.uniform(-spread, spread))); last.append(0); k += 1
    return k
def wall(r, pool, n, t0, t1, spread=0):                                 # along the sides of a passage, back to the wall, so that one gets by
    k = 0; longx = r['x1']-r['x0'] > r['y1']-r['y0']
    for _ in range(n*60):
        if k >= n: break
        s = q.choice([-1, 1]); e = .30
        if longx: x = q.uniform(r['x0']+.5, r['x1']-.5); y = (r['y0']+e if s < 0 else r['y1']-e); yaw = 90 if s < 0 else 270
        else: y = q.uniform(r['y0']+.5, r['y1']-.5); x = (r['x0']+e if s < 0 else r['x1']-e); yaw = 0 if s < 0 else 180
        if not free(r, x, y, t0, t1, .22, .25, 1.3, .85): continue
        f_ = choose(pool, x, y, t0, t1, r['z']); yaw += q.normal(0, 12)
        if not fits(f_, x, y, fz(r, x), yaw): continue
        put(f_, x, y, fz(r, x), yaw, t0+float(q.uniform(-spread, spread)), t1+float(q.uniform(-spread, spread))); k += 1
    return k
WALK = []
def pace(r, n, t0, t1, pool, longest=26., shortest=5., tries=420, spread=5, d=.30, between=.60, lane=None, edge=.33):    # n people going up and down in room r along straight clear lines
    from gen_mesh import XB
    k = 0
    for _ in range(tries):
        if k >= n: break
        longx = r['x1']-r['x0'] >= r['y1']-r['y0']; L_ = r['x1']-r['x0'] if longx else r['y1']-r['y0']; W_ = (r['y1']-r['y0']) if longx else r['x1']-r['x0']; l = min(L_-1.0, q.uniform(shortest, longest))
        if l < shortest: break
        u = q.uniform(.5, L_-.5-l); a = q.uniform(edge, W_-edge) if W_ > 2*edge else W_/2; b = a if W_ < 3 else np.clip(a+q.normal(0, .05*l), edge, W_-edge); at = lambda f: (r['x0']+u+l*f, r['y0']+a+(b-a)*f) if longx else (r['x0']+a+(b-a)*f, r['y0']+u+l*f)
        if lane is not None and abs(at(.5)[1]) < lane: continue
        xa, xb = at(0)[0], at(1)[0]
        if (min(xa, xb)-.5 < XB < max(xa, xb)+.5): continue
        m = int(l/.35)+2; P = [at(f) for f in np.linspace(0, 1, m)]
        if not all(free(r, x, y, t0, t1, d, edge, between, 0) for x, y in P): continue
        n_ = choose(pool, *at(.5), t0, t1, r['z']); e_ = A(at(1))-A(at(0)); e_ = float(np.degrees(np.arctan2(e_[1], e_[0])))
        if not all(fits(n_, *at(f), fz(r, at(f)[0]), e_, 90) for f in np.linspace(0, 1, int(l/.5)+2)): continue
        Q = [at(f) for f in np.linspace(0, 1, 2+int(l/7))]; way = [round(float(v), 3) for x, y in Q for v in (x, y, fz(r, x))]; v = float(q.uniform(.80, 1.0) if n_.startswith(WOMEN) else q.uniform(.95, 1.3)); ta, tb = t0+float(q.uniform(-spread, spread)), t1+float(q.uniform(-spread, spread)); sw = swap(n_); WALK.append([n_, round(ta, 2), round(tb, 2), round(v, 2), way]+([sw] if sw else [])); k += 1
        TAKEN.extend((x, y, fz(r, x), t0-spread, t1+spread, n_) for x, y in P[::2])
    return k
def lean(r, pool, n, t0, t1, spread=8):                                  # hands on the rail at the ship's side, looking out
    from gen_mesh import bw
    k = 0
    for _ in range(n*60 if r['x1']-r['x0'] > 2 else 0):
        if k >= n: break
        x = q.uniform(r['x0']+.6, r['x1']-.6); s = 1 if (r['y0']+r['y1'])/2 > .5 else -1 if (r['y0']+r['y1'])/2 < -.5 else q.choice([-1, 1]); y = s*(float(bw(r['deck'], x))-.06-.43); z = fz(r, x)
        if not (r['y0']-.1 < y < r['y1']+.1) or gap(r, x, y) < .22 or any(np.hypot(x-a[0], y-a[1]) < .75 and abs(z-a[2]) < 1 and a[3] < t1 and a[4] > t0 for a in TAKEN): continue
        if any(b['side']*s > 0 and abs(x-b['x']) < 6 for b in L['boats']) and r['deck'] == 'BOAT': continue
        slope = np.degrees(np.arctan2(float(bw(r['deck'], x+.3))-float(bw(r['deck'], x-.3)), .6)); f_ = str(q.choice(pool))
        if not fits(f_, x, y, z, s*(90-slope), 300): continue
        put(f_, x, y, z, s*(90-slope), t0+float(q.uniform(-spread, spread)), t1+float(q.uniform(-spread, spread))); k += 1
    return k
GENT, GENTS = ['gent_a', 'gent_c', 'gent_d', 'gent_e'], ['gent_b', 'gent_f']; LADY = ['lady_a', 'lady_b', 'lady_d']; COAT = ['coat_a', 'coat_b', 'coat_c', 'coat_d']; FUR = ['fur_a', 'fur_b', 'fur_c', 'fur_d']; POOR = ['poor_b', 'poor_c', 'wife_b', 'wife_c', 'wife_d', 'girl', 'boy']; POORS = ['poor_a', 'poor_e', 'wife_a', 'boy_b']; DECK = COAT+FUR+['girl_b']; STOK = ['stoker_a', 'stoker_b']
def one(ty, deck=None): return rooms(ty, deck)[0]
def scenes():
    # ---- an ordinary Sunday night
    r = one('smoking_room'); sit(r, GENT, 13, -30, 38, ('armchair_leather', 'armchair', 'armchair2'), 8); stand(r, GENTS+['steward_a'], 4, -30, 34, spread=6); stand(r, ['gent_f'], 1, 118, 152, area=(-66.0, -62.5, -2.2, 2.2), face=(-66.4, 0))
    r = one('lounge'); sit(r, LADY+['gent_e'], 8, -30, 28, None, 6); stand(r, ['lady_c', 'gent_b', 'steward_a'], 4, -30, 26, group=3); sit(r, ['fur_e', 'gent_e'], 7, 34, 72, None, 6); stand(r, DECK+GENTS, 14, 32, 74, group=4, spread=6)
    for r in rooms('reading_room'): sit(r, LADY, 2, -30, 8, None, 5)
    r = one('cafe_parisien'); sit(r, ['gent_d', 'lady_a', 'gent_a', 'lady_d'], 6, -30, 22, None, 5)
    r = one('reception'); sit(r, LADY+GENT, 6, -30, 12, None, 6); stand(r, ['steward_b', 'lady_c', 'gent_b'], 3, -30, 18); stand(r, DECK, 8, 38, 78, group=4, spread=8)
    r = one('smoke2'); sit(r, ['gent_e', 'poor_e', 'gent_c'], 8, -30, 30, None, 6); stand(r, ['gent_f', 'steward_a'], 2, -30, 30)
    r = one('library2'); sit(r, ['lady_b', 'gent_e', 'lady_d'], 4, -30, 14, None, 4); stand(r, DECK, 6, 35, 80, group=3, spread=6)
    for ty in ('general3', 'smoke3'): r = one(ty); sit(r, POORS if ty == 'general3' else ['poor_a', 'poor_e'], 13, -30, 118, None, 20); stand(r, POOR if ty == 'general3' else ['poor_b', 'poor_c'], 7, -30, 112, group=3, spread=15)
    r = one('open_space3'); sit(r, POORS, 9, -30, 46, None, 8); stand(r, POOR, 10, 6, 62, group=4, spread=10)
    for r in rooms('crew_mess'): sit(r, ['stoker_c', 'poor_e'], 5, -30, 26, None, 6)
    # ---- the watch on duty
    r = one('bridge'); z = lambda x: fz(r, x); put('officer_a', 72.2, -3.4, z(72.2), 0, -30, 24); put('officer_c', 72.45, 6.2, z(72.45), 0, -30, 130); put('captain', 70.9, 3.0, z(70.9), 20, 2.5, 146); put('officer_b', 71.0, -7.4, z(71.), 200, 4, 120); put('seaman_b', 70.0, 9.6, z(70.), 90, -30, 60)
    r = one('wheelhouse'); w = [t for t in L['props']['wheel']['at'] if 60 < t[0] < 68.5][0]; put('seaman_c', w[0]-.62, w[1], fz(r, w[0]-.62), 0, -30, 20)
    w = [t for t in L['props']['wheel']['at'] if t[0] > 70][0]
    for ty in ('boiler_room_6', 'boiler_room_5', 'boiler_room_4', 'boiler_room_3', 'boiler_room_2'):
        r = one(ty); k = 0
        END = [(t, e, y) for n in L['props'] if n.startswith('boiler') and box(n) is not None and 4 < box(n)[1][0]-box(n)[0][0] < 9 for t in L['props'][n]['at'] if r['x0'] < t[0] < r['x1'] for e in (-1, 1) for y in (-1.1, 1.1, 0)]
        for f in q.permutation(len(END)):                               # at the furnace mouths, both ends of every boiler
            t, e, dy = END[f]
            if k >= 5: break
            x, y = t[0]+e*(3.7+1.05), t[1]+dy
            if free(r, x, y, -30, 10, .25, between=1.8): put('stoker_a', x, y, fz(r, x), (180 if e > 0 else 0)+q.normal(0, 8), -30, {'6': 1.5, '5': 14, '4': 88, '3': 92, '2': 96}[ty[-1]]); k += 1
        stand(r, ['stoker_b', 'engineer_a'], 4, -30, {'6': 1.5, '5': 60, '4': 90, '3': 94, '2': 98}[ty[-1]], d=.25); sit(r, ['stoker_c'], 1, -30, 1.)
    r = one('reciprocating_engine_room'); stand(r, ['engineer_a', 'engineer_b', 'stoker_b'], 7, -30, 146, d=.26, spread=3)
    for t in L['props']['telegraph']['at'][:2]: a = np.radians(t[3]); x, y = t[0]+.55*np.cos(a), t[1]+.55*np.sin(a); put('engineer_a', x, y, fz(r, x), t[3]+180, -30, 140)
    r = one('electric_engine_room'); stand(r, ['engineer_b', 'engineer_a'], 4, -30, 154, d=.26)
    stand(one('turbine_room'), ['engineer_b', 'stoker_b'], 2, -30, 120, d=.26); r = one('steering_gear'); stand(r, ['seaman_b', 'engineer_b'], 2, -30, 90)
    for ty in ('mail_room', 'post_office'): stand(one(ty), ['gent_f', 'steward_b', 'poor_b', 'steward_a'], 3, -30, 22, face=(75., 7.))
    for r in rooms('galley'): stand(r, ['cook'], 2, -30, 62)
    r = one('marconi'); S = seats(r)
    if S: seat(S[0], 'wireless', -30, 140)
    stand(r, ['officer_b'], 1, 30, 128); stand(one('enquiry'), ['gent_f'], 1, -30, 50); stand(one('purser'), ['officer_b'], 1, -30, 78); stand(one('gymnasium'), ['gent_b'], 1, -30, 6); stand(one('gymnasium'), DECK, 9, 48, 104, group=3, spread=8); sit(one('gymnasium'), ['fur_e'], 1, 50, 96)
    # ---- at the rail: first curious about the ice, later looking for the lights of a ship
    for r in rooms('deck', 'A')+rooms('deck', 'BOAT')+rooms('deck', 'B')+rooms('deck', 'C'):
        n = max(1, int((r['x1']-r['x0'])/22)); lean(r, ['coat_e'], n if r['deck'] != 'BOAT' else 1, 24, 126); lean(r, ['poor_d'], n if r['x1'] < -60 else 0, 45, 150)
    # ---- people on their way
    STAFF = ['steward_c', 'steward_a', 'maid']; OUTSIDE = ['coat_a', 'coat_b', 'fur_a', 'fur_c', 'fur_b']; LOW = ['poor_b', 'poor_c', 'wife_b', 'wife_c', 'wife_d', 'boy', 'girl']
    for r in sorted((r for r in L['rooms'] if r['type'] in ('corr', 'hall2', 'hall3') and max(r['x1']-r['x0'], r['y1']-r['y0']) > 9), key=lambda r: r['id']):
        big = max(r['x1']-r['x0'], r['y1']-r['y0']); d = r['deck']; aft = (r['x0']+r['x1'])/2 < -50; poor = (d in 'EFG' and (aft or (r['x0']+r['x1'])/2 > 70)) or 'hall3' in r['type']
        if q.random() < .55: pace(r, 1, -30, 8, ['steward_a', 'maid', 'steward_a'])
        pace(r, 1+(big > 22), 14, 70, STAFF+(LOW if poor else OUTSIDE))
    for r in rooms('scotland_road'): pace(r, 3, -30, 8, ['steward_a', 'stoker_b', 'poor_b'], 30); pace(r, int((r['x1']-r['x0'])/8), 12, 78, LOW+['steward_c', 'stoker_b', 'seaman_b'], 30)
    for r in rooms('deck', 'A')+rooms('deck', 'B')+rooms('promenade2'):
        n = int(max(r['x1']-r['x0'], r['y1']-r['y0'])/14); pace(r, max(1, n//3) if r['deck'] == 'A' else 0, -30, 14, ['coat_a', 'officer_b'], 40); pace(r, n, 34, 118, OUTSIDE+['steward_c', 'officer_b'], 30)
    for r in rooms('deck', 'BOAT'): n = int((r['x1']-r['x0'])/10); pace(r, n, 24, 100, OUTSIDE+['seaman_b', 'seaman_c', 'officer_b'], 24); pace(r, n, 100, 148, ['coat_a', 'poor_b', 'fur_b', 'stoker_b', 'wife_b', 'seaman_b'], 18)
    for r in rooms('well_deck'): pace(r, 3, 30, 130, LOW, 12)
    for ty, n, t1, P in (('boiler_room_5', 2, 60, ['stoker_b']), ('boiler_room_4', 2, 88, ['stoker_b']), ('boiler_room_3', 2, 92, ['stoker_b']), ('boiler_room_2', 2, 96, ['stoker_b']), ('reciprocating_engine_room', 3, 140, ['stoker_b', 'officer_b']), ('general3', 1, 110, LOW), ('open_space3', 2, 50, LOW), ('reception', 2, 76, OUTSIDE), ('lounge', 1, 70, ['steward_a', 'fur_a']), ('dining1', 2, 20, ['steward_a']), ('galley', 1, 50, ['cook', 'steward_a'])):
        for r in rooms(ty): pace(r, n, 10 if ty in ('general3', 'open_space3', 'reception', 'lounge') else -30, t1, P, 14, 3.5, d=.34)
    # ---- passages: stewards at night, later the roused passengers
    C = [r for r in L['rooms'] if r['type'] in ('corr', 'hall2', 'hall3') and max(r['x1']-r['x0'], r['y1']-r['y0']) > 7]
    for r in C:
        big = max(r['x1']-r['x0'], r['y1']-r['y0']); d = r['deck']; fwd = (r['x0']+r['x1'])/2 > 20; first = d in 'ABC' or (d == 'D' and fwd); aft = (r['x0']+r['x1'])/2 < -50; poor = (d in 'EFG' and (aft or (r['x0']+r['x1'])/2 > 70)) or 'hall3' in r['type']
        if q.random() < .30: wall(r, ['steward_a', 'maid'], 1, -30, 24)
        if poor: wall(r, POOR, int(1+big/9), 8, 46, 10)
        elif first: wall(r, COAT+FUR+['gent_b', 'lady_c'], int(big/8), 26, 62, 10); q.random() < .5 and wall(r, ['steward_c', 'steward_b', 'maid'], 1, 14, 66, 5)
        else: wall(r, COAT+FUR+['poor_b', 'wife_d'], int(big/10), 28, 66, 10); q.random() < .5 and wall(r, ['steward_c', 'steward_b'], 1, 14, 70, 5)
    for r in rooms('scotland_road'): wall(r, POOR+['stoker_b', 'steward_b'], int((r['x1']-r['x0'])/2.6), 10, 76, 12)
    for deck, t0, t1, n in (('E', 30, 60, 3), ('C', 30, 76, 9), ('B', 32, 84, 9), ('A', 30, 96, 14), ('BOAT', 40, 112, 10)):
        for r in rooms('grand_stair', deck)+rooms('aft_grand_stair', deck): sit(r, GENT, 2, -30, 22, spread=8); sit(r, ['fur_e', 'gent_e', 'lady_b', 'gent_c'], n//2+1, t0+2, t1-6, spread=6)
        for r in rooms('grand_stair', deck): stand(r, DECK+(['gent_b'] if deck in 'ABC' else []), n, t0, t1, group=4, spread=8); stand(r, ['steward_b', 'steward_c'], 1, 12, t1)
        for r in rooms('aft_grand_stair', deck): stand(r, DECK, n//2+1, t0+4, t1, group=3, spread=8)
    # ---- the band: lounge, then by the entrance on the boat deck to the end
    r = one('lounge'); p = [t for t in L['props']['piano']['at'] if r['x0'] < t[0] < r['x1'] and abs(t[2]-r['z']) < 1]; c = (p[0][0], p[0][1]) if p else (-3., 5.); stand(r, ['band_a', 'band_b', 'band_c'], 3, 36, 62, area=(c[0]-3, c[0]+3, c[1]-3, c[1]+3), face=((r['x0']+r['x1'])/2, 0))
    r = [r for r in rooms('deck', 'BOAT') if r['x0'] < 30 < r['x1'] and r['y1'] < 0][0]
    spot = lambda x, y: [(n, x+1.15*i, y, fz(r, x+1.15*i), 270+(1-i)*14) for i, n in enumerate(('band_a', 'band_b', 'band_c'))]; best = min((spot(29.2+dx, y) for y in (-9.15, -9.6, -8.7) for dx in (0, .6, -.6, 1.2, -1.2, 1.8, -1.8, 2.4, -2.4, 3.2, -3.2, 4, -4)), key=lambda S: sum(not fits(*p, 90) for p in S)); [put(*p, 64, 153) for p in best]      # by the first class entrance, where the benches leave room
    # ---- the boats
    for b in L['boats']:
        y, T = b['side'], b['t']; R_ = [r for r in rooms('deck', 'BOAT') if r['x0']-.01 <= b['x'] <= r['x1']+.01 and (r['y0']+r['y1'])*y > 0]
        if not R_: continue
        r = R_[0]; in_ = abs(r['y0'] if y > 0 else r['y1'])+.6; ar = (max(r['x0'], b['x']-4.6), min(r['x1'], b['x']+4.6), min(y*in_, y*10.6), max(y*in_, y*10.6))
        for s in (-1, 1): x = b['x']+s*3.9; yy = y*10.75; free(r, x, yy, T-24, T, .2) and put('seaman_a', x, yy, fz(r, x), 90*y, T-24, T+1.)
        stand(r, ['officer_a', 'officer_b'], 1, T-24, T+1, area=(b['x']-1.6, b['x']+1.6, min(y*9.9, y*10.9), max(y*9.9, y*10.9)), face=(b['x'], y*13)); stand(r, FUR+['girl_b', 'wife_b', 'lady_c'], 7, T-20, T-4.6, area=ar, face=(b['x'], y*13), spread=1.2); stand(r, COAT+['poor_c', 'gent_b', 'steward_b'], 6, T-18, T+5, area=ar, face=(b['x'], y*13), spread=3)
    # ---- steerage passengers in the well, later everybody climbing aft
    w = [r for r in rooms('well_deck') if r['x0'] < 0][0]; stand(w, POOR, 20, 34, 132, group=4, spread=12); w = [r for r in rooms('well_deck') if r['x0'] > 0][0]; stand(w, ['poor_b', 'poor_c', 'boy', 'seaman_b'], 7, 1.5, 24, group=4, spread=3)
    for r in rooms('deck', 'A'): n = int((r['x1']-r['x0'])/5); stand(r, DECK, n, 40, 128, face='out', spread=14)
    for r in rooms('deck', 'BOAT'):
        xm = (r['x0']+r['x1'])/2
        if xm < 20: stand(r, DECK+['poor_c', 'wife_b', 'poor_b', 'stoker_b'], int((r['x1']-r['x0'])*abs(r['y1']-r['y0'])/16), 112, 150 if xm > -45 else 155, group=3, spread=5)
    for r in rooms('deck', 'B'):
        if r['x1'] < -60: stand(r, POOR+DECK, int((r['x1']-r['x0'])*(r['y1']-r['y0'])/(11 if r['x1'] < -100 else 9)), 96, 157, group=4, spread=12, face='out')
    for r in rooms('deck', 'C')+rooms('promenade2'): stand(r, ['coat_a', 'fur_a', 'coat_d', 'poor_b'], 2, 30, 110, face='out', spread=10)
ASLEEP = dict(bed_brass2='abw', bed_brass3='cv', bed_single2='de', berth4='fgtu', berth3='h', berth_box2='ix', bunk3='jknorsy', bunk2='lp', bunk4='mq'); NIGHT = []
def sleepers():                                                         # cabins whose people were in bed: who lies in which, and when they are woken
    import folk_cast
    B = {}; sex = lambda n: folk_cast.CAST[n]['sex']; hi = lambda n: folk_cast.CAST[n]['bed'][1][0] > 1
    for kind, k in ASLEEP.items():
        for t in L['props'].get(kind, dict(at=[]))['at']:
            r = next((r for r in L['rooms'] if r['x0'] < t[0] < r['x1'] and r['y0'] < t[1] < r['y1'] and abs(t[2]-r['z']) < 1.2), None)
            if r and ['slp_'+c for c in k if 'slp_'+c in FI]: B.setdefault(r['id'], []).append((kind, t))
    on = [(t, *box(n)[:2]) for n, p in L['props'].items() if p['mass'] > 0 and p['mass'] < 9 and box(n) is not None for t in p['at']]; ox = A([[t[0], t[1], t[2]] for t, _, _ in on])
    def littered(t, up):                                                # something lies where the sleeper would
        a = np.radians(t[3]); d = ox-t[:3]; x, y = d[:, 0]*np.cos(a)+d[:, 1]*np.sin(a), -d[:, 0]*np.sin(a)+d[:, 1]*np.cos(a); z = d[:, 2]; return bool(((abs(x) < 1.0) & (abs(y) < .48) & (z > (1.2 if up else .35)) & (z < (2.1 if up else 1.15))).any())
    for i, beds in sorted(B.items()):
        r = RO[i]; ty, fwd = r['type'], (r['x0']+r['x1'])/2 > 20
        p, a, b = dict(cab1=(.50, 22, 52), suite=(.4, 24, 45), cab2=(.82, 24, 50), crew=(.65, 16, 27), crew_dorm=(.65, 16, 27), officer=(.5, 12, 20)).get(ty, (.85, 2, 9) if ty == 'berths3' else (.85, 5, 20) if fwd else (.85, 14, 52))
        if q.random() > p or ty in ('hospital', 'captain'): continue
        t1 = float(q.uniform(a, b)); man = ty in ('crew', 'crew_dorm', 'officer') or q.random() < .55; k = 0; own = man
        for kind, t in beds:
            F = ['slp_'+c for c in ASLEEP[kind] if 'slp_'+c in FI]; own = (not own) if ty in ('cab1', 'suite') else man
            for up in sorted({hi(n) for n in F}):
                G = [n for n in F if hi(n) == up]; S = [n for n in G if (sex(n) == 'male') == own] or ([] if ty in ('crew', 'crew_dorm', 'officer') else G)
                if not S or littered(t, up) or q.random() < (.10 if ty != 'crew' else .25): continue
                put(choose(S, t[0], t[1], -30, t1, t[2]), *t[:4], -30, t1, vary=False); k += 1
        if not k: continue
        NIGHT.append([round((r['x0']+r['x1'])/2, 2), round((r['y0']+r['y1'])/2, 2), round(r['z']+.9, 2), round(t1, 2)])
        if q.random() < .4: stand(r, ['steward_b', 'seaman_b', 'stoker_b'] if ty in ('crew', 'crew_dorm') else ['officer_b'] if ty == 'officer' else COAT+FUR if ty in ('cab1', 'suite', 'cab2') else POOR, 1, t1+.5, t1+float(q.uniform(5, 14)), d=.22, doors=.8)     # dressing, then off to the deck
HEM = dict(ulster=.34, evening=.80, suit=.80, steward=.86, cook=.78, jersey=.83, stoker=.90, gown=.045, dress=.045, poor=.075, maid=.09)
def legs(n):                                                            # hip joint and hem above the floor: the walking legs need them
    import folk, folk_cast
    c = folk_cast.CAST.get(n)
    if c is None: return dict(hip=.9, hem=.8, turn=.85)
    p = folk.Poser(folk.body(c['sex'], c['age'], c.get('weight', 0), c.get('height', 0), c.get('seed', 0), c.get('face', ()))); z = p.V[:13380, 2]; k = np.ptp(z)/1.75; w = c['wear']; h = HEM.get(w, (.36 if c.get('great') else .79*k) if w == 'officer' else (.30 if c['sex'] == 'female' else .42)*k); h = h*k if w in ('evening', 'suit', 'steward', 'cook', 'jersey', 'stoker') else h; return dict(turn=.28 if c.get('hat') == 'shawl' else .85, hip=round(float(p.H['upperleg01.R'][2]-z.min()+.02), 3), hem=round(float(h), 3))
if __name__ == '__main__':
    if not FI: print('keine Figuren: Tools/folk.sh braucht Blender'); sys.exit(0)
    scenes(); sleepers(); D = dict(night=NIGHT, figures={n: dict(neck=v['neck'], sit=v['sit'], sleep=v.get('sleep', False), head=v['head'], **legs(n)) for n, v in FI.items()}, at=sorted(OUT, key=lambda a: a[5]), walk=WALK); (R/'Data/folk.json').write_text(json.dumps(D, separators=(',', ':'))); import collections
    c = collections.Counter(a[0] for a in OUT); print(len(OUT), 'people placed,', len(WALK), 'walk,', len(c), 'figures; missing:', sorted(set(c)-set(FI))); print(len(NIGHT), 'dark cabins,', sum(c[n] for n in c if n.startswith('slp')), 'asleep'); print('unused:', sorted(set(FI)-set(c))); T = np.arange(-20, 160, 20); print({int(t): sum(a[5] <= t < a[6] for a in OUT) for t in T})
