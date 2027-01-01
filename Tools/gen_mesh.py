"""Build the ship's fixed structure from Data/ -> build/mesh/*.tmesh and build/struct.json (openings, ports, wall runs for later stages)."""
import collections, json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import gen_ship as G
from meshlib import *
ROOT, FT = G.ROOT, .3048; OUTD = ROOT/'build/mesh'
XB = -5.0                                                              # fracture plane; must equal Simulation::breakX (Data/ship.txt break_x)
D = json.loads((ROOT/'Data/rooms.json').read_text()); HL = json.loads((ROOT/'Data/hull.json').read_text())
ORDER = list(D['decks']); ZD = D['decks']; IDX = {d: i for i, d in enumerate(ORDER)}
hx, hz, hy = A(HL['x']), A(HL['z']), A(HL['half_breadth'])
def sheer(x): x = A(x, float); return np.where(x > 10, 3.96*np.maximum(0, (x-10)/119.5)**2, 1.52*np.maximum(0, (-x-30)/99.5)**2)
def half(x, z):
    x, z = np.broadcast_arrays(A(x, float), A(z, float)); i = np.clip(np.searchsorted(hx, x), 1, len(hx)-1); j = np.clip(np.searchsorted(hz, z), 1, len(hz)-1)
    t = np.clip((x-hx[i-1])/(hx[i]-hx[i-1]), 0, 1); s = np.clip((z-hz[j-1])/(hz[j]-hz[j-1]), 0, 1); return (1-t)*((1-s)*hy[i-1, j-1]+s*hy[i-1, j])+t*((1-s)*hy[i, j-1]+s*hy[i, j])
def zf(d, x): return ZD[d]+sheer(x)
def hin(x, z): return np.where(A(x, float) < -126, np.minimum(half(x, z), half(x, A(z)-.5)), half(x, z))   # for inner parts: clear of the flat counter plating
def bw(d, x): return np.minimum(half(x, zf(d, x)+.6), 14.1) if d in ('A', 'BOAT') else half(x, zf(d, x))
# ---- styles: wall, dado, floor, ceiling, kind (p panelled, n plain, s bare steel, o outdoors)
def st(w, dado, f, c, k): return dict(w=w, d=dado, f=f, c=c, k=k)
S1 = st('panel_white', 'panel_white', 'carpet_red', 'ceil_white', 'p'); S2 = st('panel_white', 'oak', 'lino_red', 'ceil_white', 'n'); S3 = st('steel_rw', 'pine', 'floor_pine', 'steel_white', 's'); SC = st('steel_rw', 'steel_rw', 'floor_pine', 'steel_white', 's')
SW = st('steel_rg', 'steel_rg', 'floor_steel', 'steel_grey', 's'); SG = st('tile_white', 'tile_white', 'tile_red', 'steel_white', 's'); SO = st('steel_rw', 'steel_rw', 'deck', 'steel_white', 'o'); OAK = st('oak', 'oak', 'lino_tile', 'ceil_white', 'p'); MAH = st('mahogany', 'mahogany', 'lino_tile', 'ceil_white', 'p')
STY = dict(cab1=S1, suite=st('panel_white', 'oak', 'carpet_green', 'ceil_white', 'p'), cab2=S2, cab3=S3, corr=None, scotland_road=SC, lav=SG, bath=st('panel_white', 'tile_white', 'lino_tile', 'ceil_white', 'n'), crew=SC, crew_dorm=SC, crew_mess=SC, crew_galley=SG, engineer=S2, engineers_mess=S2,
    grand_stair=st('oak', 'oak', 'lino_tile', 'ceil_orn', 'p'), aft_grand_stair=st('oak', 'oak', 'lino_tile', 'ceil_orn', 'p'), hall2=st('oak', 'oak', 'lino_hall2', 'ceil_white', 'p'), hall3=S3, spiral_hall=SC, hall_baths=S2, lounge=st('oak', 'oak', 'axm_green', 'ceil_orn', 'p'), reading_room=st('panel_white', 'panel_white', 'axm_rose', 'ceil_orn', 'p'), smoking_room=st('mahogany', 'mahogany', 'lino_smoke', 'strapwork', 'p'), verandah=st('panel_white', 'trellis', 'tile_checker', 'ceil_white', 'n'),
    reception=st('panel_white', 'panel_white', 'axm_red', 'strapwork', 'p'), dining1=st('panel_white', 'panel_white', 'lino_tile', 'strapwork', 'p'), restaurant=st('walnut', 'walnut', 'axm_rose', 'ceil_orn', 'p'), restaurant_reception=S1, cafe_parisien=st('trellis', 'trellis', 'tile_checker', 'ceil_white', 'n'), dining2=st('oak', 'oak', 'lino_dining2', 'ceil_white', 'p'), library2=st('mahogany', 'mahogany', 'axm_green', 'ceil_white', 'p'), smoke2=st('oak', 'oak', 'lino_smoke', 'ceil_white', 'p'),
    dining3=st('steel_rw', 'steel_rw', 'lino_red', 'steel_white', 's'), general3=S3, smoke3=st('oak', 'oak', 'floor_pine', 'steel_white', 's'), open_space3=S3, berths3=S3, purser=S2, enquiry=S2, cloakroom=S2, maids_saloon=S2, surgery=SG, barber=S2, hospital=st('panel_white', 'tile_white', 'lino_buff', 'ceil_white', 'n'), chart_room=st('oak', 'oak', 'lino_red', 'ceil_white', 'n'), navigating_room=st('oak', 'oak', 'lino_red', 'ceil_white', 'n'), gymnasium=st('oak', 'panel_white', 'lino_tile', 'ceil_white', 'p'), officers_smoke=S2, officer=S2, captain=st('panel_white', 'oak', 'carpet_blue', 'ceil_white', 'p'), marconi=S2, office=S2, wheelhouse=st('panel_white', 'oak', 'floor_pine', 'ceil_white', 'n'),
    pantry=SG, pantry2=SG, galley=SG, galley3=SG, swimming_bath=st('tile_white', 'tile_blue', 'tile_checker', 'steel_white', 's'), turkish_bath=st('tile_turk', 'tile_turk', 'tile_turk', 'ceil_white', 'n'), turkish_cooling=st('tile_turk', 'tile_blue', 'tile_turk', 'gilt', 'p'), turkish_shampoo=SG, squash_court=st('panel_white', 'panel_white', 'floor_pine', 'steel_white', 'n'), squash_gallery=S2, linen=S2, store=SC, mail_room=SC, post_office={**S2, 'f': 'floor_pine'}, baggage=SC, cargo=st('steel_rg', 'steel_rg', 'pine', 'steel_grey', 's'), cold_store=st('panel_white', 'panel_white', 'floor_steel', 'panel_white', 'n'), cold_cargo=SC,
    windlass=SC, steering_gear=SW, engine_stores=SW, workshop=SW, firemens_tunnel=SW, shaft_tunnel=SW, reciprocating_engine_room=SW, turbine_room=SW, electric_engine_room=SW, machinery_void=SW, private_promenade=st('ceil_white', 'ceil_white', 'deck', 'ceil_white', 't'), promenade2=SO, deck=SO, well_deck=SO, bridge=st('steel_rw', 'oak', 'deck', 'ceil_white', 'o'))
for i in range(1, 7): STY[f'boiler_room_{i}'] = st('steel_dark', 'steel_dark', 'floor_steel', 'steel_dark', 's')
CORR = dict(BOAT=S2, A=S1, B=S1, C=S1, D=S1, E=S2, F=S3, G=S3)
OUT = {'deck', 'well_deck', 'bridge'}; SOLID = {'casing', 'roof', 'hatch'}; VOID = {'machinery_void'}
T = .04; CEIL = .28                                                     # half wall thickness, deck depth above the ceiling lining
R = D['rooms']; BY = collections.defaultdict(list)
# first-class rooms differ: painted panels or papered walls; the B-deck suites in silk, oak or white and gold
CAB1 = [S1, S1, S1]+[st(f'paper_{n}', 'panel_white', f, 'ceil_white', 'p') for n, f in (('rose', 'axm_rose'), ('green', 'carpet_green'), ('blue', 'carpet_blue'), ('gold', 'axm_red'))]
SUITE = [st('damask_red', 'mahogany', 'axm_red', 'ceil_orn', 'p'), st('damask_green', 'oak', 'axm_green', 'strapwork', 'p'), st('damask_gold', 'panel_white', 'axm_rose', 'ceil_orn', 'p'), st('oak', 'oak', 'axm_green', 'strapwork', 'p'), st('panel_white', 'panel_white', 'axm_rose', 'ceil_orn', 'p'), st('paper_blue', 'panel_white', 'carpet_blue', 'ceil_white', 'p'), st('walnut', 'walnut', 'axm_red', 'ceil_white', 'p')]
for r in R: BY[r['deck']].append(r); r['s'] = CAB1[r['id']*5 % len(CAB1)] if r['type'] == 'cab1' else {**S2, 'f': ('lino_red', 'lino_green', 'lino_red', 'lino_blue')[r['id']*7 % 4]} if r['type'] == 'cab2' else SUITE[r['id']*3 % len(SUITE)] if r['type'] == 'suite' else STY.get(r['type']) or CORR.get(r['deck'], SC)
for r in R:
    if (r['type'], r['deck']) == ('aft_grand_stair', 'B'): r['s'] = st('panel_white', 'panel_white', 'lino_tile', 'ceil_orn', 'p')      # waiting room of the restaurant: Georgian, painted white
    if r['type'] == 'corr':
        near = [q for q in BY[r['deck']] if q['type'] not in ('corr',) and q['type'] not in SOLID and abs((q['x0']+q['x1'])/2-(r['x0']+r['x1'])/2) < (q['x1']-q['x0']+r['x1']-r['x0'])/2 and min(abs(q['y0']-r['y1']), abs(q['y1']-r['y0'])) < .1]
        c = collections.Counter(q['type'] for q in near).most_common(1); r['s'] = {'cab1': S1, 'suite': S1, 'cab2': S2, 'engineer': S2, 'officer': S2, 'cab3': S3, 'crew': SC}.get(c[0][0] if c else '', r['s'])
        if r['s'] is S1: r['s'] = st('panel_white', 'panel_white', 'lino_corr' if r['deck'] != 'B' else 'carpet_red', 'ceil_white', 'p')
def rect(r): return (r['x0'], -99. if r['hullP'] else r['y0'], r['x1'], 99. if r['hullS'] else r['y1'])
def inter(a, b): x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3]); return (x0, y0, x1, y1) if x1-x0 > .01 and y1-y0 > .01 else None
HOUSE = dict(roof=1.0, casing=2.62)
def is_void(s, tall_to): return s['type'] in VOID or (s['type'] == 'casing' and tall_to is not None and IDX[s['deck']] < tall_to)
def column(r):                                                         # -> [(rect, deck above or None)], next covering deck
    pend, out, first = [rect(r)], [], None; tall = IDX[r['ceil']] if (r['type'] in VOID or r['type'].endswith(('engine_room', 'turbine_room', 'squash_court'))) and r['ceil'] else None
    for e in ORDER[IDX[r['deck']]+1:]:
        touched = False
        for s in BY[e]:
            for p in pend:
                o = inter(p, rect(s))
                if o:
                    touched = True
                    if not is_void(s, tall): out.append((o, e))
        if touched:
            first = first or e; pend = [q for p in pend for q in rect_minus(p, [rect(s) for s in BY[e] if s['x0'] < p[2] and s['x1'] > p[0]])]
            if not pend: break
            if r['type'] not in OUT and IDX[e]-IDX[r['deck']] >= 1 and any(True for _ in out): out += [(p, e) for p in pend if p[2]-p[0] < 3 or p[3]-p[1] < 3]; pend = [p for p in pend if not (p[2]-p[0] < 3 or p[3]-p[1] < 3)]
        if not pend: break
    return out, pend, first
def front(s):                                                          # straight flights need the opening to begin before the first step, for the head
    if s['kind'] not in ('stair', 'stair_out') or (s['kind'] == 'stair' and s['y1']-s['y0'] > 1.7): return 0.
    return .12 if any(t['name'] == s['name'] and t['lo'] == s['hi'] for t in D['stairs']) else max(0, min(.6, s['x0']-R[s['b']]['x0']-.1))
EDGES = []; CUT = collections.defaultdict(list)                                     # deck -> stair openings in its floor
for s in D['stairs']:
    if s['kind'] == 'lift' or s['kind'].startswith('edge'): continue
    for d in ORDER[IDX[s['lo']]+1:IDX[s['hi']]+1]: CUT[d].append((s['x0']-front(s), s['y0'], s['x1'], s['y1'])); EDGES.append((d, s, CUT[d][-1]))
DOMES = dict(dome=('BOAT', 31.0, 0., 9.0, 8.0, 1.9, 2.62), dome_aft=('A', -39.6, 0., 6.2, 6.5, 1.5, None))     # deck of the room below, centre x y, length, width, height, roof above that deck (None: 1 m house on the deck above)
def vault(m, q, zfun, mat, up, d, inset=0., lo='x'):                    # slab with the round openings of the stair domes left out
    H = [v for v in DOMES.values() if lo == v[0] and q[0] < v[1] < q[2] and q[1] < v[2] < q[3]]
    if not H: slab(m, q, zfun, mat, up, d, inset); return
    _, x, y, l, w = H[0][:5]; B = (x-l/2-.1, y-w/2-.1, x+l/2+.1, y+w/2+.1); [slab(m, p, zfun, mat, up, d, inset) for p in rect_minus(q, [B])]
    a = np.linspace(0, 2*np.pi, 65); sq = lambda t: np.sign(t)*abs(t)**.55; u, v = sq(np.cos(a)), sq(np.sin(a)); k = 1/np.maximum(abs(u), abs(v)); P = lambda X, Y: np.stack([X, Y, zfun(X)], 1); I, O = P(x+l/2*u, y+w/2*v), P(x+(l/2+.1)*u*k, y+(w/2+.1)*v*k); Q = np.stack([I[:-1], O[:-1], O[1:], I[1:]], 1); m.quads(Q if up else Q[:, ::-1], mat)
WHWIN = (-3.75, -.95, 0., .95, 3.75)                                      # windows in the front of the wheelhouse
CH = {}
def ch(r_or_x, deck, extra=''):
    x = r_or_x; k = f"{deck}_{int((x+140)//24):02d}{extra}"; return CH.setdefault(k, Mesh())
def xs(a, b, step=2.4):                                                 # stations; close together at the round stern
    if b > 98 or a < -108: step = min(step, .7)                         # hollow waterlines near the ends
    n = max(1, int(np.ceil((b-a)/step-1e-6))); x = np.linspace(a, b, n+1); return x if a > -128 else np.unique(np.concatenate([x[(x > -128) | (x == a) | (x == b)], hx[(hx > a+.02) & (hx < b-.02) & (hx < -127)]]))
def slab(m, rc, zfun, mat, up, d, inset=.0):                           # horizontal patch following the sheer, clipped to the hull
    x0, y0, x1, y1 = rc; x = xs(x0, x1); z = zfun(x); w = np.maximum(hin(x, z)-inset, .02) if d not in ('A', 'BOAT') else bw(d, x)-inset*0
    a, b = np.clip(np.full_like(x, y0), -w, w), np.clip(np.full_like(x, y1), -w, w); L, H = np.stack([x, a, z], 1), np.stack([x, b, z], 1)
    Q = np.stack([L[:-1], L[1:], H[1:], H[:-1]], 1); keep = (b-a)[:-1]+(b-a)[1:] > (.02 if x0 > -126 else .1); Q = Q[keep]; m.quads(Q if up else Q[:, ::-1], mat)
# ---- wall runs -------------------------------------------------------------------------------------------------------
DOORS = collections.defaultdict(list)
for i, e in enumerate(D['doors']): e['id'] = i; DOORS[e['a']].append(e); DOORS[e['b']].append(e)
def dh(e): return 1.9 if e['kind'] == 'wtd' else 2.05
def side_line(r, side):                                                # axis, coordinate, span, inward normal
    y0, y1 = r['y0'], r['y1']; return dict(x0=('x', r['x0'], y0, y1, 1), x1=('x', r['x1'], y0, y1, -1), y0=('y', r['y0'], r['x0'], r['x1'], 1), y1=('y', r['y1'], r['x0'], r['x1'], -1))[side]
def neigh(r, side):
    ax, at, lo, hi, _ = side_line(r, side); res = []
    for q in BY[r['deck']]:
        if q is r: continue
        o = {'x0': 'x1', 'x1': 'x0', 'y0': 'y1', 'y1': 'y0'}[side]
        if abs(q[o]-at) > .02: continue
        k = ('y0', 'y1') if ax == 'x' else ('x0', 'x1'); a, b = max(lo, q[k[0]]), min(hi, q[k[1]])
        if ax == 'x':                                                  # hull rooms reach the shell
            if r['hullP'] and q['hullP']: a = -99
            if r['hullS'] and q['hullS']: b = 99
        if b-a > .02: res.append((a, b, q))
    return sorted(res, key=lambda t: t[0])
def wallq(m, ax, at, n, a, b, z0, z1, mat, off):                       # one vertical face a..b at offset, bottoms follow z0(x)
    c = at+n*off
    if ax == 'x': m.quads([[(c, a, z0), (c, b, z0), (c, b, z1), (c, a, z1)][::1 if n > 0 else -1]], mat)
    else:
        x = xs(a, b); L = np.stack([x, np.full_like(x, c), z0(x)], 1); H = np.stack([x, np.full_like(x, c), z1(x)], 1); Q = np.stack([L[:-1], H[:-1], H[1:], L[1:]], 1); m.quads(Q if n > 0 else Q[:, ::-1], mat)
def strip(m, ax, at, n, a, b, zb, h, t, mat):                          # horizontal moulding, height h, proud by t; zb(x) lower edge
    if b-a < .02: return
    x = xs(a, b) if ax == 'y' else A([a, b]); f0, f1 = (at, at+n*t)
    def pt(u, off, dz): z = zb(u if ax == 'y' else np.full_like(u, at))+dz; o = np.full_like(u, off); return np.stack([u, o, z], 1) if ax == 'y' else np.stack([o, u, z], 1)
    s = 1 if (ax == 'y') == (n > 0) else -1
    for (o0, d0), (o1, d1) in (((f1, 0), (f1, h)), ((f1, h), (f0, h)), ((f0, 0), (f1, 0))):
        L, H = pt(x, o0, d0), pt(x, o1, d1); Q = np.stack([L[:-1], H[:-1], H[1:], L[1:]], 1); m.quads(Q if s > 0 else Q[:, ::-1], mat)
def room_uv(m, r): m.U[-1][...] = [(r['id'] % 64+.5)/64, (r['id']//64+.5)/32]      # lit glass seen from outside carries the number of its room: the game darkens it with the room
def vbox(m, ax, at, n, u, w, z0, z1, t, mat):                          # vertical batten centred on u
    lo, hi = sorted((at, at+n*t)); m.box((lo, u-w/2, z0), (hi, u+w/2, z1), mat) if ax == 'x' else m.box((u-w/2, lo, z0), (u+w/2, hi, z1), mat)
def dress(m, r, ax, at, n, a, b, zb, ht):                              # panels, dado, skirting, frames on a free stretch of wall
    s = r['s']; k = s['k']; at = at+n*T; L = b-a
    if L < .12: return
    z = lambda u: float(zb(u) if ax == 'y' else zb(at))
    trim = 'trim_white' if s['w'].startswith(('panel', 'steel', 'tile')) or (s['w'].startswith(('paper', 'damask')) and s['d'] == 'panel_white') else s['d'] if s['w'].startswith('damask') else s['w']
    if k in 'pn':
        strip(m, ax, at, n, a, b, zb, .14, .018, trim); strip(m, ax, at, n, a, b, lambda x: zb(x)+.92, .06, .025, trim); strip(m, ax, at, n, a, b, lambda x: zb(x)+ht-.12, .12, .05, trim)
    if k == 'p' and L > .5:
        c = max(1, round(L/.85)); w = L/c
        for i in range(c):
            u = a+(i+.5)*w; pw = w-.16; z0 = z(u)
            for lo, hi in ((.22, .84), (1.06, ht-.22)):
                for v in (lo, hi-.03): vbox(m, ax, at, n, u, pw, z0+v, z0+v+.03, .014, trim)
                for e in (-1, 1): vbox(m, ax, at, n, u+e*(pw/2-.015), .03, z0+lo, z0+hi, .014, trim)
    if k == 't':                                                       # half-timbering of the private promenades: posts, rails, curved braces on plaster
        for v, h in ((0, .16), (.98, .10), (ht-.16, .16)): strip(m, ax, at, n, a, b, lambda x, v=v: zb(x)+v, h, .030, 'timber')
        c = max(1, round(L/1.05)); w = L/c; P = lambda u, v, o: (at+n*o, u, z(u)+v) if ax == 'x' else (u, at+n*o, z(u)+v)
        for i in range(c+1): u = min(max(a+i*w, a+.06), b-.06); vbox(m, ax, at, n, u, .12, z(u), z(u)+ht, .034, 'timber')
        for i in range(c):
            u = a+(i+.5)*w; vbox(m, ax, at, n, u, .09, z(u)+.16, z(u)+.98, .028, 'timber'); e = 1 if i % 2 else -1
            if w > .6:                                                  # curved brace: flat band standing proud of the plaster
                t = np.linspace(0, 1, 9); U = u-e*(w/2-.06)+e*(w*.72-.06)*t**1.7; V = 1.08+(ht-1.24)*(1-(1-t)**1.25); d = norm(np.stack([np.gradient(U), np.gradient(V)], 1)); O = np.stack([-d[:, 1], d[:, 0]], 1)*.050; C = np.stack([U, V], 1); f = lambda q, o: A([P(float(a_), float(np.clip(b_, 1.06, ht-.15)), o) for a_, b_ in q])
                for a_, b_ in ((f(C-O, .026), f(C+O, .026)), (f(C-O, 0), f(C-O, .026)), (f(C+O, .026), f(C+O, 0))): Q = np.stack([a_[:-1], a_[1:], b_[1:], b_[:-1]], 1); m.quads(np.concatenate([Q, Q[:, ::-1]]), 'timber')
    if k == 's' and L > .6:
        keep = SLIDES.get((r['id'], round(at-n*T, 2)), ()) if ax == 'x' else ()
        for u in np.arange(np.ceil((a+.08)/.9)*.9, b-.05, .9):
            if any(p < u < q for p, q in keep): continue               # a bulkhead door runs here
            z0 = z(u); vbox(m, ax, at, n, u, .012, z0, z0+ht, .09, s['w']); vbox(m, ax, at+n*.08, n, u, .07, z0, z0+ht, .012, s['w'])
GLAZED = (68.58-2.53-198*FT, 68.58-2.53)                                # 198 ft abreast windows each side (registration certificate), from one bay behind the front of the house
SLIDES = {}                                                             # (room, bulkhead) -> stretches of wall before which a bulkhead door runs
WINS = []                                                               # inside of the deckhouse windows: room, wall axis, wall position, side the room lies on, place along the wall, height
PORTS = []                                                              # (x, v above floor, rx, rz, round, deck, side)
def ports(r):
    d, t, L = r['deck'], r['type'], r['x1']-r['x0']
    if d not in 'BCDEF' or t in OUT or t in SOLID or t in VOID or (d == 'F' and (r['x0'] > 105 or t == 'swimming_bath')): return []
    if d == 'B' or t == 'promenade2': c = max(1, round(L/1.9)); s = (.36, .55, 0) if t != 'private_promenade' else (.55, .6, 0); v = 1.45
    else: c = max(1, round(L/(2.6 if t not in ('store', 'windlass', 'steering_gear', 'crew_dorm') else 4))); s = (.17, .17, 1) if d in 'EF' else (.2, .2, 1); v = 1.55
    if t in ('store',): return []
    X = [r['x0']+(i+.5)*L/c for i in range(c)]; ok = lambda x: abs(half(x+.35, zf(d, x)+v)-half(x-.35, zf(d, x)+v)) < .42 and abs(half(x, zf(d, x)+v+.3)-half(x, zf(d, x)+v-.3)) < .5   # none where the plating turns away sharply
    return [(x, v, *s) for x in X if ok(x)]
def lining(m, r, sgn, top):                                            # inner face of the shell plating
    d = r['deck']; s = r['s']; P = ports(r); zb = lambda x: zf(d, x); y_in = (r['y1'] if sgn > 0 else -r['y0'])
    P = [p for p in P if half(p[0], zb(p[0])+p[1]) > 1.2]; ins = .24
    base = [q for x in P for q in (x[0]-x[2]*1.3, x[0]+x[2]*1.3)]; us = [u for u in np.linspace(r['x0'], r['x1'], max(2, int((r['x1']-r['x0'])/1.2)+2)) if all(abs(u-p[0]) > p[2]*1.32 for p in P)]+base+[r['x0'], r['x1']]
    zt = top; vs = [0, 1, .92]+([P[0][1]-P[0][3]*1.3, P[0][1]+P[0][3]*1.3] if P else []); 
    if zt < 90: vs = sorted({0., .92, *[P[0][1]+k*P[0][3]*1.3 for k in (-1, 1)]} if P else {0., .92})+[zt]
    vs = [v for v in vs if v <= zt+1e-6]
    if zt > 3.6: vs += list(np.arange(2.6, zt, 1.2))
    f = lambda u, v: (u, sgn*np.maximum(hin(u, zb(u)+v)-ins, .03 if r['x0'] > -126 else 0), zb(u)+v)
    if r['x0'] < -126:                                                 # round stern: finer grid, nothing on the centre line, a bulkhead where the room ends
        vs = sorted({*vs, *[v for v in np.linspace(0, zt, 9) if not P or abs(v-P[0][1]) > P[0][3]*1.32]}); us = us+[u for u in xs(r['x0'], r['x1']) if all(abs(u-p[0]) > p[2]*1.32 for p in P)]; g = Mesh(); holes_grid(us, sorted(vs), [(p[0], p[1], *p[2:]) for p in P], f, g, s['w'], flip=sgn < 0); p_, n_, u_, m_ = g.arrays(); k = np.abs(p_[..., 1]).max(1) > .05; m.tris(p_[k], s['w'], n_[k], u_[k])
        if sgn > 0 and not any(q['x1'] > r['x0']-.3 and q['x0'] < r['x0']-.3 and q['deck'] == d for q in R):
            v = A(vs); w = np.maximum(hin(r['x0']+.02, zb(r['x0'])+v)-ins, 0); q = [np.stack([np.full(len(v), r['x0']+.02), e*w, float(zb(r['x0']))+v], 1) for e in (-1, 1)]; Q = np.stack([q[0][:-1], q[1][:-1], q[1][1:], q[0][1:]], 1); w.max() > .1 and m.quads(Q, s['w'])
    else: holes_grid(us, vs, [(p[0], p[1], *p[2:]) for p in P], f, m, s['w'], flip=sgn < 0)
    for p in P:
        PORTS.append((p[0], p[1], p[2], p[3], p[4], d, sgn)); y = float(half(p[0], zb(p[0])+p[1])); zc = float(zb(p[0]))+p[1]; e = .05
        yaw = float(half(p[0]+e, zc)-half(p[0]-e, zc))/(2*e); fl = float(half(p[0], zc+e)-half(p[0], zc-e))/(2*e); nrm = norm([-yaw, 1, -fl]); tx = norm([1, yaw, 0]); tz = np.cross(tx, nrm); C = A([p[0], y, zc]); n = 20 if p[4] else 4; an = np.linspace(0, 2*np.pi, n+1)+(0 if p[4] else np.pi/4)
        cir = lambda rx, rz, dep: (C+nrm*dep+(rx*np.cos(an)*(1 if p[4] else 2**.5))[:, None]*tx+(rz*np.sin(an)*(1 if p[4] else 2**.5))[:, None]*tz)*A([1, sgn, 1])
        hole = lambda k, dep: cir(p[2]*k, p[3]*k, dep)-A([0, sgn*ins, 0])        # the opening in the lining lies level with the port, also where the plating flares
        rings = [cir(p[2], p[3], .012), cir(p[2]*1.18, p[3]*1.18, .012), cir(p[2]*1.18, p[3]*1.18, -.01)]; band = lambda a, b, mt, fp: m.quads(np.stack([a[:-1], a[1:], b[1:], b[:-1]], 1)[:, ::-1 if (sgn < 0) == fp else 1], mt)
        band(cir(p[2], p[3], .012), hole(1, -.02 if not p[4] else .004), 'trim_white', False); band(cir(p[2], p[3], .012), cir(p[2]*1.15, p[3]*1.15, .0), 'steel_white' if d in 'BC' else 'hull_black', True); p[4] or band(hole(1, -.03), hole(1.22, -.01), 'oak', False)      # round ports: scuttles.py
        if not p[4]:
            q3 = lambda u, v, dep: (C+nrm*dep+u*p[2]*tx+v*p[3]*tz)*A([1, sgn, 1]); [m.tube([q3(*u, -.085), q3(*v, -.085)], .014, 'oak', 6, caps=False) for u, v in (((0, -1), (0, 1)), ((-1, .38), (1, .38)))]
        for dep, mt, fp in ((-.06, 'port_room', 1), (-.075, 'port_in', 0)): g = cir(p[2], p[3], dep); c = g[:-1].mean(0); m.tris([[c, g[k], g[k+1]][::1 if (sgn < 0) == bool(fp) else -1] for k in range(n)], mt); fp and room_uv(m, r)
    if s['k'] == 's':
        for u in np.arange(r['x0']+.45, r['x1'], .9):
            if any(abs(u-p[0]) < p[2]+.12 for p in P): continue
            v = np.linspace(0, zt, max(3, int(zt/1.2)+2) if u > -110 else 11); yy = np.maximum(hin(u, zb(u)+v)-ins, .05); z = float(zb(u))+v; q = lambda x, o: np.stack([np.full_like(v, x), sgn*(yy-o), z], 1)
            for a, b in ((q(u, 0), q(u, .16)), (q(u-.05, .16), q(u+.05, .16))): Q = np.stack([a[:-1], a[1:], b[1:], b[:-1]], 1)[yy[:-1] > .3]; m.quads(np.concatenate([Q, Q[:, ::-1]]), s['w'])
    elif s['k'] == 't' and y_in > 1:
        for u in np.arange(r['x0']+.10, r['x1'], 1.05):
            if any(abs(u-p[0]) < p[2]+.12 for p in P): continue
            v = np.linspace(0, zt, 6); yy = np.maximum(hin(u, zb(u)+v)-ins, .05); z = float(zb(u))+v; q = lambda x, o: np.stack([np.full_like(v, x), sgn*(yy-o), z], 1)
            for a, b in ((q(u-.06, .034), q(u+.06, .034)), (q(u-.06, 0), q(u-.06, .034)), (q(u+.06, .034), q(u+.06, 0))): Q = np.stack([a[:-1], a[1:], b[1:], b[:-1]], 1); m.quads(np.concatenate([Q, Q[:, ::-1]]), 'timber')
        for v, h in ((0, .16), (zt-.16, .16)):
            x = xs(r['x0'], r['x1'], 1.2); q = lambda o, dv: np.stack([x, sgn*np.maximum(half(x, zb(x)+v)-ins-o, .03), zb(x)+v+dv], 1)
            for a, b in ((q(.03, 0), q(.03, h)), (q(.03, h), q(0, h))): Q = np.stack([a[:-1], a[1:], b[1:], b[:-1]], 1); m.quads(np.concatenate([Q, Q[:, ::-1]]), 'timber')
    elif s['k'] in 'pn' and y_in > 1:
        for v, h, t in ((0, .14, .02), (.92, .06, .03)): 
            x = xs(r['x0'], r['x1'], 1.2); q = lambda o, dv: np.stack([x, sgn*np.maximum(half(x, zb(x)+v)-ins-o, .03), zb(x)+v+dv], 1)
            for a, b in ((q(t, 0), q(t, h)), (q(t, h), q(0, h))): Q = np.stack([a[:-1], a[1:], b[1:], b[:-1]], 1); m.quads(Q if sgn < 0 else Q[:, ::-1], 'trim_white')
def rail(m, P, h=1.07, solid=False, teak=True):                        # P: polyline on deck level
    P = A(P, float); seg = np.linalg.norm(np.diff(P, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(seg)])
    if s[-1] < .2: return
    at = lambda t: np.stack([np.interp(t, s, P[:, k]) for k in range(3)], -1); up = A([0, 0, 1.]); n = max(1, round(s[-1]/1.5))
    for t in np.linspace(0, s[-1], n+1): p = at(t); m.cyl(p, p+up*h, .019, 'paint_white', 8)
    for k in ([] if solid else (.28, .55, .82)): m.tube(P+up*k, .011, 'paint_white', 6)
    m.tube(P+up*h, .034 if teak else .02, 'teak' if teak else 'paint_white', 8)
    if solid:
        d = norm(np.gradient(P, axis=0)) if len(P) > 2 else np.repeat(norm(P[1]-P[0])[None], 2, 0); nn = np.stack([-d[:, 1], d[:, 0], d[:, 2]*0], 1)*.02
        for o, f in ((nn, 1), (-nn, -1)): a, b = P+o, P+o+up*(h-.03); Q = np.stack([a[:-1], a[1:], b[1:], b[:-1]], 1); m.quads(Q[:, ::-f], 'steel_white')
def hull_line(d, x0, x1, sgn, off=.06): x = xs(x0, x1, 1.5); return np.stack([x, sgn*(bw(d, x)-off), zf(d, x)], 1)
WTD_OUT = .103                                                          # a bulkhead door stands this far from the middle of its bulkhead
def sliding():                                                         # bulkhead doors: where there is room the leaf runs on rails before the bulkhead (face: on which side, slide: which way), else into a recess; those on the tank top drop
    Z_ = collections.defaultdict(list)
    for e in D['doors']:
        if e['kind'] != 'wtd': continue
        A_, B_ = R[e['a']], R[e['b']]; S = {-1: A_, 1: B_} if A_['x0']+A_['x1'] < B_['x0']+B_['x1'] else {-1: B_, 1: A_}; w = e['w']; e['face'], e['slide'] = 0, 1; z = float(zf(e['deck'], e['x'])); hb = min(float(half(e['x'], z)), float(half(e['x'], z+1.9)))-.3
        if e['deck'] == 'TT': e['slide'] = 0; e['face'] = next((f for f in (-1, 1) if S[f]['y1']-S[f]['y0'] > 3 and S[f]['type'] not in ('firemens_tunnel', 'shaft_tunnel')), 0); Z_[S[-1 if e['face'] < 0 else 1]['id'], round(e['x'], 2)].append((e['y']-w/2-.12, e['y']+w/2+.12)) if e['face'] else None; continue
        for f, dr in ((-1, 1), (-1, -1), (1, 1), (1, -1)):
            r = S[f]; a, b = sorted((e['y']+dr*(w/2+.02), e['y']+dr*(1.5*w+.14)))
            if a < (-hb if r['hullP'] else r['y0']+.05) or b > (hb if r['hullS'] else r['y1']-.05) or any(o is not e and o['axis'] == 'x' and abs(o['x']-e['x']) < .1 and o['y']-o['w']/2-.1 < b and o['y']+o['w']/2+.1 > a for o in DOORS[r['id']]): continue
            if any(s['x0'] < e['x']+f*.1 < s['x1'] and s['y0'] < b and s['y1'] > a and e['deck'] in (s['lo'], s['hi']) for s in D['stairs']): continue
            e['face'], e['slide'] = f, dr; Z_[r['id'], round(e['x'], 2)].append((min(a, e['y']-w/2-.12), max(b, e['y']+w/2+.12))); break
    return Z_
def structure():
    for r in R:
        t, d, s = r['type'], r['deck'], r['s']; cx = (r['x0']+r['x1'])/2; m = ch(cx, d); fl = lambda x, d=d: zf(d, x)
        if t in SOLID:
            if d in ('BOAT',) or t == 'hatch':
                h = HOUSE.get(t, .9); top = column(r)[2] if t == 'hatch' else None
                if t == 'hatch' and top and d != 'C': continue
                x0, y0, x1, y1 = rect(r); e = T+.015; vault(m, (x0-e, y0-e, x1+e, y1+e), lambda x: fl(x)+h, 'canvas' if t == 'hatch' else 'roof', True, d, lo='A' if t == 'roof' else 'x')
                for side in ('x0', 'x1', 'y0', 'y1') if t == 'roof' else ():      # the taller house next to it shows its wall above this roof
                    ax, at, lo, hi, n = side_line(r, side)
                    for a, b, q in neigh(r, side):
                        if q['type'] in OUT or (H := HOUSE.get(q['type'], 2.62)) <= h: continue
                        wallq(m, ax, at, n, max(a, lo)-T-.02, min(b, hi)+T+.02, *((float(fl(at))+h-.05, float(fl(at))+H) if ax == 'x' else (lambda x: fl(x)+h-.05, lambda x, H=H: fl(x)+H)), 'steel_rw', .0)
            continue
        cover, bare, first = column(r); outdoor = t in OUT
        # floor and ceiling
        if t not in VOID:
            for q in rect_minus(rect(r), CUT[d] if t != 'x' else []): slab(m, q, fl, s['f'], True, d, .02)
        hsm = 99
        for q, e in cover:
            hh = float(zf(e, cx)-zf(d, cx))-CEIL
            hsm = min(hsm, hh)
            for p in rect_minus(q, CUT[e] if IDX[e] == IDX[d]+1 or t in VOID or r['ceil'] == e else []): vault(m, p, lambda x: zf(e, x)-CEIL, s['c'], False, d, .1, d if e == 'BOAT' else 'x')
        house = 2.42 if d == 'BOAT' else float(ZD[ORDER[min(IDX[d]+1, 9)]]-ZD[d])-CEIL
        if not outdoor:
            for q in bare: vault(m, q, lambda x: fl(x)+house, s['c'], False, d, .1, d); vault(m, (q[0]-T-.015, q[1]-T-.015, q[2]+T+.015, q[3]+T+.015), lambda x: fl(x)+house+.2, 'roof', True, d, 0., d)
        ht = hsm if hsm < 90 else house; top = ht+.05
        if t in VOID or t.endswith(('engine_room', 'turbine_room')): top = ht = float(ZD[first]-ZD[d]) if first else ht
        r['ht'] = ht; ar = lambda Q: sum((q[2]-q[0])*(min(q[3], 14)-max(q[1], -14)) for q in Q); r['open'] = ar(bare) > ar([q for q, _ in cover])
        # exposed beams
        if s['k'] in 'so' and cover and t not in VOID and ht < 9:
            for x in np.arange(r['x0']+.45, r['x1']-.1, .9):
                if outdoor and not any(q[0] < x < q[2] for q, _ in cover): continue
                z = float(fl(x))+ht; w = float(min(half(x+e, z-k) for e in (-.05, .05) for k in (0, .18)))-.1 if d not in ('A', 'BOAT') else 14.0; a, b = max(r['y0'] if not r['hullP'] else -99, -w), min(r['y1'] if not r['hullS'] else 99, w)
                for a, b in [(p[1], p[3]) for p in rect_minus((x-.05, a, x+.05, b), CUT[ORDER[min(9, IDX[d]+1)]])]:
                    if b-a > .3: m.box((x-.006, a, z-.16), (x+.006, b, z), s['c'], '+z'); m.box((x-.045, a, z-.17), (x+.045, b, z-.158), s['c'])
        if s['k'] == 'p' and t not in ('corr',) and (r['x1']-r['x0']) > 5 and ht < 5:
            for x in np.linspace(r['x0'], r['x1'], round((r['x1']-r['x0'])/2.6)+1)[1:-1]:
                z = float(fl(x))+ht; V = [(v[1]-v[3]/2-.1, v[2]-v[4]/2-.1, v[1]+v[3]/2+.1, v[2]+v[4]/2+.1) for v in DOMES.values() if v[0] == d]
                for p in rect_minus((x-.1, max(r['y0'], -float(bw(d, x))+.25), x+.1, min(r['y1'], float(bw(d, x))-.25)), CUT[ORDER[min(9, IDX[d]+1)]]+V):
                    if p[2]-p[0] > .19: m.box((p[0], p[1], z-.12), (p[2], p[3], z), 'oak' if t in ('grand_stair', 'aft_grand_stair') and s['w'] == 'oak' else s['c'], '+z')
        # walls
        for side in ('x0', 'x1', 'y0', 'y1'):
            ax, at, lo, hi, n = side_line(r, side); N = neigh(r, side); hullside = (side == 'y0' and r['hullP']) or (side == 'y1' and r['hullS'])
            if hullside:
                sg = -1 if side == 'y0' else 1
                if outdoor:
                    if t == 'well_deck': continue
                    solid = d == 'A' or (t == 'bridge'); gaps = [(e['x0'], e['x1']) for e in D['stairs'] if e['kind'] == 'stair_out' and e['y0']*sg > 0 and e['hi'] == d and 0]
                    if d == 'A' and r['x0'] > 0 and not solid: pass
                    rail(m, hull_line(d, r['x0'], r['x1']-(2.6 if t == 'bridge' else 0), sg), solid=solid)      # the wing cabs bring their own breast
                    if d == 'A':
                        for x in np.linspace(r['x0'], r['x1'], max(1, round((r['x1']-r['x0'])/2.8))+1)[:-1]:
                            if GLAZED[0]-.2 < x < GLAZED[1]+.2: continue      # the frames of the glazed part carry the deck there
                            y = sg*(float(bw(d, x))-.1); m.cyl((x, y, float(fl(x))), (x, y, float(fl(x))+2.8), .055, 'paint_white', 10)
                else: lining(m, r, sg, top if ht < 90 else 3)
                continue
            if ax == 'x':
                w = float(half(at, fl(at)+.02)) if d not in ('A', 'BOAT') else float(bw(d, at)); lo = -w+.02 if r['hullP'] else lo; hi = w-.02 if r['hullS'] else hi
                wt = float(half(at, fl(at)+top)) if d not in ('A', 'BOAT') else w
            if hi-lo < .05: continue
            spans = []; cur = lo
            for a, b, q in N:
                a, b = max(a, lo), min(b, hi)
                if a-cur > .02: spans.append((cur, a, None))
                if b-a > .02: spans.append((a, b, q))
                cur = max(cur, b)
            if hi-cur > .02: spans.append((cur, hi, None))
            zb = (lambda x: fl(x)) if ax == 'y' else (lambda x: fl(np.full_like(A(x, float), at)))
            for a, b, q in spans:
                if outdoor and (q is None or (q['type'] in OUT)):
                    if q is None and d in ('BOAT', 'A', 'B', 'C') and t != 'well_deck':
                        p = [(at, a, float(fl(at))), (at, b, float(fl(at)))] if ax == 'x' else [(a, at, float(fl(a))), (b, at, float(fl(b)))]
                        cuts = sorted((e['y0'], e['y1']) for e in D['stairs'] if ax == 'x' and e['kind'].startswith('edge') and e['hi'] == d and abs((e['x1'] if e['kind'] == 'edge_f' else e['x0'])-at) < .05); c0 = a   # gaps where outside steps arrive
                        for u, v in cuts+[(b, b)]:
                            if ax == 'x' and u > c0: rail(m, [(at, c0, p[0][2]), (at, min(u, b), p[0][2])], solid=d == 'A' or t == 'bridge')
                            c0 = max(c0, v)
                        if ax == 'y': rail(m, p, solid=d == 'A' or t == 'bridge')
                    if q is None: wallq(m, ax, at, -n, a, b, *((float(fl(at))-CEIL-.05, float(fl(at))+.02) if ax == 'x' else (lambda x: fl(x)-CEIL-.05, lambda x: fl(x)+.02)), 'steel_white', .02)
                    continue
                if q is not None and q['type'] in VOID and t in VOID: continue
                if t == 'squash_gallery' and side == 'x0': rail(m, [(at+.08, a, float(fl(at))), (at+.08, b, float(fl(at)))]); continue      # looks down into the court
                H = top if (t, side) != ('squash_court', 'x1') else float(zf('F', at)-zf('G', at))
                if outdoor: h_ = HOUSE.get(q['type'], .9 if q['type'] == 'hatch' else 2.62); H = h_ if d == 'BOAT' else min(top, h_) if q['type'] == 'hatch' else top      # on the boat deck right up to the roof
                if outdoor and d not in ('BOAT', 'A') and q['type'] not in SOLID and column(r)[1] and column(q)[1]: H = house+.215      # up to the roof of a house that stands in the open
                if outdoor and d not in ('BOAT', 'A') and (up := column(q)[2]) and IDX[up] == IDX[d]+1: H = min(H, float(zf(up, at if ax == 'x' else a)-zf(d, at if ax == 'x' else a))-.01)      # no higher than the house itself
                if t == 'bridge': H = 2.75                               # up to the roof of the bridge
                mats = s['w'] if not outdoor else ('coaming' if q['type'] == 'hatch' else 'steel_rw')
                ops = [(e['y' if ax == 'x' else 'x']-e['w']/2, e['y' if ax == 'x' else 'x']+e['w']/2, 99 if e['kind'] == 'open' else dh(e), e) for e in DOORS[r['id']] if e['axis'] == ax and abs((e['x'] if ax == 'x' else e['y'])-at) < .03 and q is not None and q['id'] in (e['a'], e['b'])]
                if q is not None and {t, q['type']} == {'wheelhouse', 'bridge'}: ops += [(y-.42, y+.42, -1, None) for y in WHWIN]
                ops = sorted(((max(o[0], a), min(o[1], b), o[2], o[3]) for o in ops if min(o[1], b)-max(o[0], a) > .05), key=lambda o: o[0]); cur = a
                full = any(o[2] > 90 and o[1]-o[0] > (b-a)-.3 for o in ops)
                if full: continue
                def face(u0, u1, z0, z1, dado=True):
                    if u1-u0 < 1e-3: return
                    lay = [(z0, min(z1, .92), s['d'] if not outdoor and s['k'] in 'pn' else mats), (max(z0, .92), z1, mats)] if z0 < .92 < z1 else [(z0, z1, mats)]
                    for za, zc, mt in lay:
                        if ax == 'x':
                            zz = float(fl(at)); c = at+n*T; y0b, y1b, y0t, y1t = u0, u1, u0, u1
                            if r['hullP'] and u0 <= lo+.03: y0b, y0t = -float(half(at, zz+za))+.01, -float(half(at, zz+zc))+.01
                            if r['hullS'] and u1 >= hi-.03: y1b, y1t = float(half(at, zz+za))-.01, float(half(at, zz+zc))-.01
                            fine = (r['hullP'] or r['hullS']) and (zc-za > 3 or (at < -80 or at > 80) and zc-za > .3); steps = np.linspace(za, zc, 1+max(1, int((zc-za)/(1.5 if -80 < at < 80 else .22)))) if fine else [za, zc]; hw = lambda z: float(half(at, z))-(.025 if at > -110 else .05)
                            for k0, k1 in zip(steps, steps[1:]):
                                f = lambda v, a_, b_: a_+(b_-a_)*(v-za)/(zc-za)
                                if fine: w0, w1 = max(0, hw(zz+k0)), max(0, hw(zz+k1)); Y = (-w0 if r['hullP'] and u0 <= lo+.03 else u0, w0 if r['hullS'] and u1 >= hi-.03 else u1, w1 if r['hullS'] and u1 >= hi-.03 else u1, -w1 if r['hullP'] and u0 <= lo+.03 else u0)
                                else: Y = (f(k0, y0b, y0t), f(k0, y1b, y1t), f(k1, y1b, y1t), f(k1, y0b, y0t))
                                Q = [(c, Y[0], zz+k0), (c, Y[1], zz+k0), (c, Y[2], zz+k1), (c, Y[3], zz+k1)]; m.quads([Q if n > 0 else Q[::-1]], mt)
                        else: wallq(m, ax, at, n, u0, u1, lambda x: fl(x)+za, lambda x: fl(x)+zc, mt, T)
                win = []
                if outdoor and q is not None and q['type'] not in SOLID and q['type'] not in ('cargo',) and d in ('A', 'BOAT') : win = None
                for o in ops+[(b, b, 0, None)]:
                    face(cur, o[0], 0, H)
                    if o[0]-cur > .12 and not outdoor: dress(m, r, ax, at, n, cur, o[0], zb, min(H, ht))
                    if o[0]-cur > 1.4 and outdoor and q is not None and q['type'] not in SOLID and H > 2 and d != 'C':      # deckhouse windows
                        k = int((o[0]-cur)/1.7)
                        for i in range(k):
                            u = cur+(i+.5)*(o[0]-cur)/k; z0 = float(zb(u))+1.0; c = at+n*T
                            for dz0, dz1, du, th, mt in ((0, 1.0, .42, .03, 'teak'), (.06, .94, .36, .034, 'port_room')): vbox(m, ax, c, n, u, 2*du, z0+dz0, z0+dz1, th, mt)
                            room_uv(m, q)
                            for w_, a_, b_, th in ((.030, .06, .94, .045), (.72, .635, .66, .045), (.98, -.05, .0, .075), (.92, 1.0, 1.05, .05)): vbox(m, ax, c, n, u, w_, z0+a_, z0+b_, th, 'teak')
                            for e_ in (-.19, .19): vbox(m, ax, c, n, u+e_, .018, z0+.66, z0+.94, .042, 'teak')
                            if q['type'] in OUT or q['s']['k'] == 's' and q['type'] in ('casing', 'machinery_void'): continue
                            ci, fr = at-n*T, 'mahogany' if q['s']['w'] in ('mahogany', 'walnut') else 'oak' if q['s']['w'] == 'oak' else 'trim_white'; WINS.append((q['id'], ax, round(at, 3), -n, round(u, 3), round(z0, 3)))
                            for w_, a_, b_, th, mt in ((.94, -.05, 1.05, .032, fr), (.72, .06, .94, .036, 'port_in'), (.030, .06, .94, .048, fr), (.72, .635, .66, .048, fr), (1.02, -.08, -.04, .085, fr), (.98, 1.03, 1.08, .06, fr)): vbox(m, ax, ci, -n, u, w_, z0+a_, z0+b_, th, mt)
                            for e_ in (-.40, .40): vbox(m, ax, ci, -n, u+e_, .08, z0-.04, z0+1.03, .05, fr)
                    if o[2] < 90 and o[1]-o[0] > .1 and not outdoor and s['k'] in 'pn': strip(m, ax, at+n*T, n, o[0], o[1], lambda x: zb(x)+min(H, ht)-.12, .12, .05, 'trim_white' if s['w'].startswith(('panel', 'steel', 'tile')) or (s['w'].startswith(('paper', 'damask')) and s['d'] == 'panel_white') else s['d'] if s['w'].startswith('damask') else s['w'])   # cornice runs on over doors
                    if o[2] == -1: face(o[0], o[1], 0, 1.0); face(o[0], o[1], 1.95, H)      # window between wheelhouse and bridge
                    if o[3] is not None and o[2] < 90: face(o[0], o[1], o[2], H)
                    cur = max(cur, o[1])
                if q is None and not outdoor:                          # outer skin of a deckhouse without a deck beside it
                    zt = H+.25; wallq(m, ax, at, -n, a, b, *((float(fl(at))-CEIL, float(fl(at))+zt) if ax == 'x' else (lambda x: fl(x)-CEIL, lambda x: fl(x)+zt)), 'steel_white', .02)
def glazing():                                                         # forward half of the promenade on A deck shut in by a screen with drop windows
    x0, x1 = GLAZED; n = round((x1-x0)/(9*FT)); w = (x1-x0)/n; S = 'steel_white'; K = 'teak'; c_ = (w*.25, w*.75); hw, v0, v1 = .50, 1.125, 2.165; low = 0
    for sg in (-1, 1):
        for i in range(n+1):
            a, b = x0+i*w, x0+min(i+1, n)*w; E = [A([x, sg*(float(bw('A', x))-.06), float(zf('A', x))]) for x in (a, b if b > a else a+.1)]; d = (E[1]-E[0])/(E[1][0]-E[0][0]); nn = norm(A([-d[1], 1, 0])*(1 if sg > 0 else -1)); top = float(zf('BOAT', a)-zf('A', a)); ht = top-CEIL+.02; m = ch(a+.01, 'A'); gl = ch(a+.01, 'A', '_glass')
            P = lambda u, o, v: E[0]+d*u+nn*o+A([0, 0, v])             # along the side, outwards, up
            def B(u0, u1, o0, o1, v0_, v1_, mt, m=m):
                p = [[[P(u, o, v) for v in (v0_, v1_)] for o in (o0, o1)] for u in (u0, u1)]; q = lambda *k: [p[a_][b_][c] for a_, b_, c in k]; f = 1 if sg > 0 else -1
                m.quads([X[::f] for X in (q((0,0,0),(0,1,0),(1,1,0),(1,0,0)), q((0,0,1),(1,0,1),(1,1,1),(0,1,1)), q((0,0,0),(1,0,0),(1,0,1),(0,0,1)), q((0,1,0),(0,1,1),(1,1,1),(1,1,0)), q((0,0,0),(0,0,1),(0,1,1),(0,1,0)), q((1,0,0),(1,1,0),(1,1,1),(1,0,1)))], mt)
            B(-.007, .007, -.150, -.02, 0, ht, S); B(-.045, .045, -.162, -.150, 0, ht, S); B(-.05, .05, .018, .030, 1.06, top, S)      # web frame, cover strip outside
            if i == n: continue
            U = [0, c_[0]-hw, c_[0]+hw, c_[1]-hw, c_[1]+hw, w]; V = [1.03, v0, v1, top]
            for j in range(5):
                for k in range(3):
                    if j in (1, 3) and k == 1: continue
                    B(U[j], U[j+1], -.02, .02, V[k], V[k+1], S)
            B(w/2-.005, w/2+.005, -.085, -.02, 0, ht, S); B(w/2-.03, w/2+.03, -.094, -.085, 0, ht, S); B(0, w, -.10, -.02, ht-.09, ht, S); B(0, w, .02, .045, top-.10, top+.01, S)
            for j, c in enumerate(c_):
                down = (i*7+j*3+(sg > 0)*5) % 11 == 0; low += down; dz = -(v1-v0)+.055 if down else 0.
                for lo, hi, z0, z1 in ((c-hw-.065, c-hw+.008, v0-.03, v1+.065), (c+hw-.008, c+hw+.065, v0-.03, v1+.065), (c-hw-.085, c+hw+.085, v1-.008, v1+.075)): B(lo, hi, -.044, -.02, z0, z1, K)
                B(c-hw-.095, c+hw+.095, -.105, -.02, v0-.050, v0-.012, K); B(c-hw-.05, c+hw+.05, -.05, -.02, v0-.115, v0-.050, K)
                for lo, hi, z0, z1 in ((c-hw-.035, c-hw, v0-.035, v1+.035), (c+hw, c+hw+.035, v0-.035, v1+.035), (c-hw, c+hw, v1, v1+.035)): B(lo, hi, .02, .032, z0, z1, S)
                B(c-hw-.05, c+hw+.05, .02, .055, v0-.045, v0-.010, S)
                for lo, hi, z0, z1 in ((c-hw, c-hw+.055, v0, v1), (c+hw-.055, c+hw, v0, v1), (c-hw+.055, c+hw-.055, v0, v0+.07), (c-hw+.055, c+hw-.055, v1-.055, v1)):
                    if z1+dz > v0: B(lo, hi, -.014, .014, max(z0+dz, v0-.01), z1+dz, K)
                if not down: B(c-hw+.05, c+hw-.05, -.003, .003, v0+.065, v1-.05, 'crystal', gl)
                g = P(c+.0, -.022, .93); m.lathe if 0 else m.cyl(g, g-nn*.014, .038, 'brass', 20); m.cyl(g, g-nn*.040, .009, 'brass', 10); q = g-nn*.036; r_ = A([d[0], d[1], 0])*(.085 if not down else -.085); m.tube([q, q+r_], .007, 'brass', 8); m.cyl(q+r_, q+r_-nn*.050, .011, K, 10)      # winder
    print('promenade screen:', 2*n, 'bays,', 4*n, 'windows,', low, 'let down')
def corners():                                                          # posts that close the hollow of the walls at outward corners
    n_ = 0
    for r in R:
        d = r['deck']; t = r['type']
        if t in OUT: continue
        for cx, sx in ((r['x0'], -1), (r['x1'], 1)):
            for cy, sy in ((r['y0'], -1), (r['y1'], 1)):
                if (sy < 0 and r['hullP']) or (sy > 0 and r['hullS']): continue
                at = lambda x, y: next((q for q in BY[d] if q['x0'] < x < q['x1'] and (q['y0'] < y or q['hullP']) and (y < q['y1'] or q['hullS'])), None); e = .03
                a, b, c = at(cx+sx*e, cy-sy*e), at(cx-sx*e, cy+sy*e), at(cx+sx*e, cy+sy*e)     # beside in x, beside in y, diagonal
                if a is None or b is None or c is None or a is r or b is r: continue
                def joined(p, q):
                    if p is q or (p['type'] in OUT and q['type'] in OUT): return True
                    return any(o['kind'] == 'open' and q['id'] in (o['a'], o['b']) and (abs(o['y']-cy) < o['w']/2+.06 and abs(o['x']-cx) < .06 if o['axis'] == 'x' else abs(o['x']-cx) < o['w']/2+.06 and abs(o['y']-cy) < .06) for o in DOORS[p['id']])
                if not (joined(a, c) and joined(c, b)): continue
                out = c['type'] in OUT; s = c['s']
                if not out: continue                                     # passages: jambs below
                H = (HOUSE.get(t, .9 if t == 'hatch' else 2.62) if d == 'BOAT' or t == 'hatch' else c.get('ht', 2.4)+.05) if out else c.get('ht', 2.4)+.05; z = float(zf(d, cx)); m = ch(cx, d); P = lambda z0, z1, mt, f=0.: m.box((cx-T-f, cy-T-f, z+z0), (cx+T+f, cy+T+f, z+z1), mt)
                if out: P(-.02, H, 'coaming' if t == 'hatch' else 'steel_white')
                else: P(-.02, .92, s['d'] if s['k'] in 'pn' else s['w']); P(.92, H, s['w']); s['k'] in 'pn' and P(-.02, .14, 'trim_white', .012)
                n_ += 1
    for e in D['doors']:                                                  # reveals of the open passages
        if e['kind'] != 'open': continue
        a, b = R[e['a']], R[e['b']]; x_ = e['axis'] == 'x'; at, mid, w = (e['x'], e['y'], e['w']) if x_ else (e['y'], e['x'], e['w']); k = ('y0', 'y1', 'hullP', 'hullS') if x_ else ('x0', 'x1', None, None); m = ch((a['x0']+a['x1'])/2, e['deck']); s = a['s'] if a['type'] not in OUT else b['s']; H = min(q.get('ht', 2.4) for q in (a, b))+.05
        if a['type'] in OUT and b['type'] in OUT: continue
        for u, sg, kk, hl in ((mid-w/2, -1, k[0], k[2]), (mid+w/2, 1, k[1], k[3])):
            if hl and (a[hl] or b[hl]) and abs(u) > float(half(at if x_ else mid, float(zf(e['deck'], at if x_ else mid))+1.))-.4: continue
            near = [q[kk] for q in (a, b) if abs(q[kk]-u) < .1]; lo, hi = (near[0]-T, near[0]+T) if near else sorted((u, u+sg*.012)); z = float(zf(e['deck'], at if x_ else u))
            for z0, z1, mt in ((-.02, .92, s['d'] if s['k'] in 'pn' else s['w']), (.92, H, s['w'])): m.box(*(((at-T, lo, z+z0), (at+T, hi, z+z1)) if x_ else ((lo, at-T, z+z0), (hi, at+T, z+z1))), mt)
            n_ += 1
    return n_
def guides(m, e, z, ht):                                               # rails, stops and the gear of a bulkhead door
    f, x, y, w, h = e['face'], e['x'], e['y'], e['w'], dh(e); G = 'steel_grey'
    def bx(d0, d1, y0, y1, z0, z1, mt=G, c=0): a, b = sorted((x+f*d0, x+f*d1)); m.box((a, min(y0, y1), z+z0), (b, max(y0, y1), z+z1), mt)
    def rod(d, yy, z0, z1, r, mt=G): m.cyl((x+f*d, yy, z+z0), (x+f*d, yy, z+z1), r, mt, 14)
    bolts = lambda P, d: [m.add(studs(f), None, (x+f*d, yy, z+zz)) for yy, zz in P]
    if e['slide'] == 0:                                                # dropping door: channel guides, cataract cylinder and piston rod over it, hand lever
        H = min(2*h+.10, ht-.05)
        for s in (-1, 1): c = y+s*(w/2+.012); bx(T, .150, c, c+s*.05, 0, H); bx(.143, .162, c-s*.045, c+s*.055, 0, H); bx(T, .052, c, c+s*.13, 0, H); bolts([(c+s*.095, v) for v in np.arange(.15, H, .30)], .052)
        if ht > 2*h+.9: bx(T, .16, y-w/2-.06, y+w/2+.06, H-.02, H+.10); rod(.103, y, H+.10, H+.62, .085); [rod(.103, y, v, v+.035, .105, 'brass') for v in (H+.10, H+.585)]; rod(.103, y+.13, H+.16, ht-.02, .016, 'copper'); bx(T, .06, y-.16, y+.16, H+.06, H+.66)
        return
    s = e['slide']; a, b = y-s*(w/2+.06), y+s*(1.5*w+.12); bx(T, .150, a, b, h+.006, h+.040); bx(.145, .160, a, b, h-.045, h+.040); bx(T, .052, a, b, h+.040, h+.130); bolts([(v, h+.088) for v in np.arange(min(a, b)+.08, max(a, b)-.04, .16)], .052)
    bx(T, .150, y+s*(w/2+.02), b, -.004, .014); bx(.145, .160, y+s*(w/2+.02), b, -.004, .050); bx(T, .150, b, b+s*.035, 0, h+.040); c = y+s*(w/2+.10)      # stop; gear case with its shaft up to the deck above
    bx(.055, .200, c-.085, c+.085, h+.045, h+.215); bx(.200, .212, c-.060, c+.060, h+.070, h+.190); m.cyl((x+f*.20, c, z+h+.13), (x+f*.235, c, z+h+.13), .030, 'brass', 16); rod(.128, c, h+.20, ht, .017, 'steel'); rod(.128, c, ht-.05, ht, .045)
def studs(f): g = Mesh(); c = np.linspace(0, 2*np.pi, 7); P = [(f*.011, .013*np.cos(t), .013*np.sin(t)) for t in c]; Q = [(0, .014*np.cos(t), .014*np.sin(t)) for t in c]; k = 1 if f > 0 else -1; g.quads([[Q[i], Q[i+1], P[i+1], P[i]][::k] for i in range(6)], 'steel_grey'); g.tris([[(f*.011, 0, 0), P[i], P[i+1]][::k] for i in range(6)], 'steel_grey'); return g
def doors():
    res = []
    for e in D['doors']:
        if e['kind'] == 'open': continue
        a, b = R[e['a']], R[e['b']]; h, w, x, y = dh(e), e['w'], e['x'], e['y']; z = float(zf(e['deck'], x)); m = ch((a['x0']+a['x1'])/2, e['deck'], '_door'); st1 = [q['s'] for q in (a, b)]
        mat = 'steel_grey' if e['kind'] == 'wtd' else 'oak' if any(s['w'] in ('oak', 'mahogany', 'walnut') for s in st1) else 'trim_white'; B = []
        lay = 2*T+.0; f = .09; p = .022
        for lo, hi in (((-T, -w/2-.0, 0), (T, -w/2+.012, h)), ((-T, w/2-.012, 0), (T, w/2, h)), ((-T, -w/2, h-.012), (T, w/2, h)), *[((s0, -w/2-f, 0), (s1, -w/2+.012, h+f)) for s0, s1 in ((-T-p, -T), (T, T+p))], *[((s0, w/2-.012, 0), (s1, w/2+f, h+f)) for s0, s1 in ((-T-p, -T), (T, T+p))], *[((s0, -w/2, h-.012), (s1, w/2, h+f)) for s0, s1 in ((-T-p, -T), (T, T+p))]):
            lo, hi = list(lo), list(hi)
            if e['axis'] == 'y': lo, hi = [lo[1], lo[0], lo[2]], [hi[1], hi[0], hi[2]]
            B.append([x+lo[0], y+lo[1], z+lo[2], x+hi[0], y+hi[1], z+hi[2]])
        B.append([x-T, y-w/2, z-.02, x+T, y+w/2, z+.012] if e['axis'] == 'x' else [x-w/2, y-T, z-.02, x+w/2, y+T, z+.012]); m.boxes(B, mat)
        if e['kind'] == 'wtd' and e['face']: guides(m, e, z, max(a['ht'], b['ht']) if e['deck'] == 'TT' else (a if (a['x0']+a['x1'] < b['x0']+b['x1']) == (e['face'] < 0) else b)['ht'])
        cls = 'wtd' if e['kind'] == 'wtd' else 'oak' if mat == 'oak' else 'steel' if all(s['k'] in 'so' for s in st1) else 'white'
        res.append(dict(id=e['id'], a=e['a'], b=e['b'], x=x, y=y, z=round(z, 3), axis=e['axis'], w=w, h=h, cls=cls, **(dict(face=e['face'], slide=e['slide']) if cls == 'wtd' else {}), deck=e['deck'], bulkhead=e['bulkhead']))
    return res
import stern
def stem(z): return np.minimum(850*FT/2-.35+(z-32.25*FT)*.085-4*np.clip(1-z/2.2, 0, 1)**2, hx[-1])      # raked stem with its forefoot, as in fit_hull.ends; stern.tip gives the counter
# ---- shell --------------------------------------------------------------------------------------------------------------
def shell():
    m = Mesh(); bl = lambda v: np.clip((v-2)/(ZD['G']-2), 0, 1); a_ = lambda ft: (425-ft)*FT
    ends = (hx[0], hx[-1]); BU = np.unique(np.round(np.concatenate([np.arange(np.ceil(hx[0]), hx[-1], 1.), hx]), 5))      # fixed stations with straight plates between them: strakes with different divisions meet without cracks
    VG = np.arange(0, float(ZD['BOAT'])+3, .05)
    def station(u):                                                     # form at one station: towards the ends the stations close up so that the last one lies on the profile at every height
        h = lambda s: max(0, s)**1.5; s0, s1 = h((-115-u)/(-115-hx[0])), h((u-112)/(hx[-1]-112)); xt = (425-stern.tip(VG))*FT if s0 else stem(VG+3.96*bl(VG)) if s1 else VG*0; x = u+(xt-hx[0])*s0 if s0 else u+(xt-hx[-1])*s1 if s1 else VG*0+u; z = VG+sheer(x)*bl(VG); y = half(x, z)
        if s0 or s1:
            for i, v in enumerate(VG):
                if s0 and v > 8.4: zz = A([6, 7.2, 8.4, v])+sheer(x[i]); y[i] = stern.column(x[i], zz, half(x[i], zz))[3]; continue
                k = (hx > xt[i]+.05) if s0 else (hx < xt[i]-.05); X_, Y_ = hx[k], half(hx[k], z[i]); y[i] = np.interp(x[i], *((np.r_[xt[i], X_], np.r_[0, Y_]) if s0 else (np.r_[X_, xt[i]], np.r_[Y_, 0])))
        return np.stack([x, y, z], 1)
    TAB = np.stack([station(u) for u in BU]); q = TAB[:, int(19/.05)]; SL = np.r_[0, np.cumsum(np.hypot(np.diff(q[:, 0]), np.diff(q[:, 1])))]; SL -= np.interp(0, BU, SL)      # girth along the plates, so that rivets and butts keep their spacing round the ends
    def f(u, v): u, v = np.broadcast_arrays(A(u, float), A(v, float)); i = np.clip(np.searchsorted(BU, u, 'right')-1, 0, len(BU)-2); j = np.clip((v/.05).astype(int), 0, len(VG)-2); t = ((u-BU[i])/(BU[i+1]-BU[i]))[..., None]; w = (v/.05-j)[..., None]; g = (TAB[i, j]*(1-w)+TAB[i, j+1]*w)*(1-t)+(TAB[i+1, j]*(1-w)+TAB[i+1, j+1]*w)*t; return g[..., 0], g[..., 1], g[..., 2]
    def at(x, v): j = int(v/.05); return float(np.interp(x, TAB[:, j, 0], BU))      # station parameter of a point on the side
    segs = [(ends[0], ends[1], [0, .15, .35, .6, .9, 1.3, 1.8, 2.5, 3.2, 4, 5, 6, 7.2, ZD['G']])]; Z = ZD
    for lo, hi in (('G', 'F'), ('F', 'E'), ('E', 'D'), ('D', 'C')):
        ps = [p for p in PORTS if p[5] == lo]; v = [Z[lo], Z[hi]]
        segs.append((ends[0], ends[1], v+([Z[lo]+ps[0][1]+k*max(p[3] for p in ps)*1.3 for k in (-1, 1)] if ps else [])+([Z['C']-.42, Z['C']-.24] if hi == 'C' else []), lo))
    cp = max(p[3] for p in PORTS if p[5] == 'C'); C = Z['C']
    cv = [C+1.45-.55*1.3, C+1.45+.55*1.3]
    for a, b, tz in ((a_(127), ends[1], Z['B']), (a_(735), a_(178), Z['B']), (ends[0], a_(774), Z['B'])): segs.append((a, b, [C, tz, *cv], 'C'))
    for a, b in ((a_(178), a_(127)), (a_(774), a_(735))): segs.append((a, b, [C, C+1.15]))
    segs.append((a_(645), a_(188), [Z['B'], Z['A'], Z['B']+1.45-.55*1.3-.05, Z['B']+1.45+.6*1.3+.05], 'B'))
    segs = [(s_[0], s_[1], [*s_[2], *[v for v in np.arange(5.4, ZD['C'], .4) if min(s_[2]) < v < max(s_[2]) and min(abs(v-q) for q in s_[2]) > .12 and not (len(s_[2]) > 3 and len(s_) > 3 and sorted(s_[2])[1] < v < sorted(s_[2])[2])]], *s_[3:]) for s_ in segs]      # lines close enough for the flare
    for sg in segs:
        x0, x1, vs = sg[:3]; vs = sorted(set(vs))
        for i, (v0, v1) in enumerate(zip(vs, vs[1:])):
            for sgn in (-1, 1):
                ps = [(at(p[0], Z[sg[3]]+p[1]), *p[1:]) for p in PORTS if len(sg) > 3 and p[5] == sg[3] and p[6] == sgn and x0 < p[0] < x1 and v0 < Z[sg[3]]+p[1] < v1]; hw = lambda p: p[2]*1.3
                us = [u for u in np.unique(np.concatenate([[x0, x1], BU[(BU > x0) & (BU < x1)]])) if all(abs(u-p[0]) > hw(p)*1.02 for p in ps)]+[p[0]+k*hw(p) for p in ps for k in (-1, 1)]
                mat = 'hull_side' if v1 <= C-.42+1e-6 else 'gold' if v1 <= C-.24+1e-6 else 'hull_side' if v1 <= C+1e-6 else 'hull_white'; g = Mesh()
                holes_grid(us, [v0, v1], [(p[0], Z[sg[3]]+p[1], p[2], p[3], p[4]) for p in ps], lambda u, v: (f(u, v)[0], sgn*f(u, v)[1], f(u, v)[2]), g, mat, flip=sgn > 0, uv=lambda u, v: np.stack([np.interp(u, BU, SL)*sgn, -v], -1))
                P, N, U, M = g.arrays(); k = np.abs(P[..., 1]).max(1) > 2e-3; q = (np.abs(P[..., 1]) < 1e-4) & (P[..., 0] < -100) & (P[..., 2] > 12); N[q, 1] = 0; N[q] = norm(N[q]); m.tris(P[k], mat, N[k], U[k])
    x = np.arange(hx[0], hx[-1], 1.5); w = half(x, 0); L, H = np.stack([x, -w, w*0], 1), np.stack([x, w, w*0], 1); k = w[:-1]+w[1:] > .02; m.quads(np.stack([L[:-1], L[1:], H[1:], H[:-1]], 1)[k][:, ::-1], 'hull_side')
    for xe, e, lo, hi in ((a_(188), 1, 'B', 'A'), (a_(645), -1, 'B', 'A'), (a_(178), 1, 'C', 'B'), (a_(127), -1, 'C', 'B'), (a_(735), -1, 'C', 'B'), (a_(774), 1, 'C', 'B')):      # bars that close the corners between the sides and the ends of the houses
        z = np.linspace(float(zf(lo, xe))-.02, float(zf(hi, xe))+.02, 9); y = half(xe, z)
        for sgn in (-1, 1):
            C_ = [(xe-e*.05, y+.012), (xe+e*.052, y+.012), (xe+e*.066, y-.002), (xe+e*.066, y-.10), (xe-e*.05, y-.10)]; L = [np.stack([np.full(9, px), sgn*py, z], 1) for px, py in C_]
            for p0, p1 in zip(L, L[1:]+L[:1]): Q = np.stack([p0[:-1], p1[:-1], p1[1:], p0[1:]], 1); m.quads(Q if sgn*e < 0 else Q[:, ::-1], 'hull_white')
    for a, b in ((a_(178), a_(127)), (a_(774), a_(735))):             # inside of the well-deck bulwarks
        for sgn in (-1, 1):
            x = xs(a, b, 1.); z = zf('C', x); y = half(x, z+.6); q = lambda o, h: np.stack([x, sgn*(y-o), z+h], 1)
            for p0, p1 in ((q(.1, 0), q(.1, 1.15)), (q(.1, 1.15), q(-.02, 1.17))): Q = np.stack([p0[:-1], p0[1:], p1[1:], p1[:-1]], 1); m.quads(Q if sgn > 0 else Q[:, ::-1], 'hull_white')
            m.tube(q(.04, 1.19), .05, 'teak', 8)
            for i in range(0, len(x), 2): stay(m, (x[i], sgn*(y[i]-.1), z[i]), -sgn)
    return aperture(m)
def plating(P, NX=2801, NZ=561):                                       # half breadth of the finished shell as seen from the side, from its triangles -> function of points
    X, Z, Y = np.linspace(-140, 140, NX), np.linspace(0, 28, NZ), np.zeros((NX, NZ)); P = P.reshape(-1, 3, 3)
    for t in P[(P[..., 1].mean(1) > 0) & (np.ptp(P[..., 2], 1) > .01)]:
        a, b = t.min(0), t.max(0); i0, i1 = np.searchsorted(X, [a[0], b[0]+1e-6]); j0, j1 = np.searchsorted(Z, [a[2], b[2]+1e-6]); e, f = t[1]-t[0], t[2]-t[0]; d = e[0]*f[2]-f[0]*e[2]
        if abs(d) < 1e-7 or i1 <= i0 or j1 <= j0: continue
        x, z = np.meshgrid(X[i0:i1]-t[0, 0], Z[j0:j1]-t[0, 2], indexing='ij'); u = (x*f[2]-f[0]*z)/d; v = (e[0]*z-x*e[2])/d; Y[i0:i1, j0:j1] = np.where((u >= -1e-3) & (v >= -1e-3) & (u+v <= 1.001), np.maximum(Y[i0:i1, j0:j1], t[0, 1]+u*e[1]+v*f[1]), Y[i0:i1, j0:j1])
    def breadth(p):
        i, j = (np.clip(A(p)[..., 0], -139.9, 139.9)+140)/280*(NX-1), np.clip(A(p)[..., 2], 0, 27.9)/28*(NZ-1); a, b = i.astype(int), j.astype(int); s, t = i-a, j-b; q = np.stack([Y[a, b], Y[a+1, b], Y[a, b+1], Y[a+1, b+1]]); g = (q[0]*(1-s)+q[1]*s)*(1-t)+(q[2]*(1-s)+q[3]*s)*t; return np.where((q > 0).all(0), g, 0)      # 0: port, edge or beyond the ends
    return breadth
def pull_in(breadth):                                                   # whatever belongs inside stays behind the plating
    n = 0
    for k, m in CH.items():
        if 'shell' in k or k.endswith('_glass'): continue
        skip = [m.mats.index(x) for x in ('hull_black', 'trim_white') if x in m.mats]      # sleeves of the side scuttles end flush with the plating
        for P, K in zip(m.P, m.M):
            low = P[..., 2] < ZD['C']+sheer(P[..., 0])-.05; a, c = (425-stern.tip(P[..., 2]-sheer(P[..., 0])))*FT+.12, stem(P[..., 2])-.12; q = low & ((P[..., 0] < a) | (P[..., 0] > c)) & ~np.isin(K, skip)[:, None]
            if q.any(): P[..., 0][q] = np.clip(P[..., 0], a, c)[q]; P[..., 1][q] = np.clip(P[..., 1][q], -.01, .01); n += int(q.sum())
            b = breadth(P); q = (b > 0) & (P[..., 2] < ZD['C']+sheer(P[..., 0])-.05) & (np.abs(P[..., 1]) > b-.02) & (np.abs(P[..., 1]) < b+.4) & ~np.isin(K, skip)[:, None]
            if q.any(): P[..., 1][q] = np.sign(P[..., 1][q])*np.maximum(b[q]-.02, 0); n += int(q.sum())
    return n
def aperture(m, xc=-127.1, zc=3.65, a=1.45, b=2.72, n=2.8):            # stern frame: opening for the centre screw between propeller post and rudder post, boss of the shaft before it
    P, N, U, M = m.arrays(); wide = plating(P); box = ((P[..., 0] > -129.2) & (P[..., 0] < -124.) & (P[..., 2] > .2) & (P[..., 2] < 7.5)).any(1); T = [P[box], N[box], U[box]]; K = M[box]
    for _ in range(4):                                                  # finer plates on the same flats, so that the edge comes out round
        T = [np.concatenate([np.stack([t[:, 0], (t[:, 0]+t[:, 1])/2, (t[:, 0]+t[:, 2])/2], 1), np.stack([t[:, 1], (t[:, 1]+t[:, 2])/2, (t[:, 0]+t[:, 1])/2], 1), np.stack([t[:, 2], (t[:, 0]+t[:, 2])/2, (t[:, 1]+t[:, 2])/2], 1), np.stack([(t[:, 0]+t[:, 1])/2, (t[:, 1]+t[:, 2])/2, (t[:, 0]+t[:, 2])/2], 1)]) for t in T]; K = np.tile(K, 4)
    fine = Mesh.of(m.mats, *T, K).clip(lambda p: (np.abs(p[:, 0]-xc)/a)**n+(np.abs(p[:, 2]-zc)/b)**n-1); o = Mesh.of(m.mats, P[~box], N[~box], U[~box], M[~box]); o.add(fine)
    t = np.linspace(0, 2*np.pi, 97); c, s = np.cos(t), np.sin(t); x, z = xc+a*np.sign(c)*np.abs(c)**(2/n), zc+b*np.sign(s)*np.abs(s)**(2/n); y = wide(np.stack([xc+(x-xc)*1.02, t*0, zc+(z-zc)*1.02], 1)); y = np.maximum(y, .03); u = np.linspace(-1, 1, 7)
    G = np.stack([np.stack([x, y*k, z], 1) for k in u]); o.grid(G, 'hull_side', closed=True)
    r = [(-126.22, .44), (-126.16, .55), (-126.0, .62), (-125.5, .68), (-124.4, .73), (-123.2, .74), (-122., .6), (-121., .3)]; w = np.linspace(0, 2*np.pi, 41); o.grid([[(px, q*np.cos(k), 3.6+q*np.sin(k)) for k in w] for px, q in r], 'hull_side', closed=True); return o
def stay(m, p, s, mat='hull_white'):                                    # bulwark stay: bent bar with a foot and a palm, bolted to deck and plate; s: side on which the deck lies
    x, y, z = p; P = A([(x, y+s*.02, z+1.08), (x, y+s*.06, z+.96), (x, y+s*.44, z+.10), (x, y+s*.50, z+.03)]); m.tube(P, .024, mat, 10)
    a, b = sorted((y+s*.42, y+s*.62)); m.box((x-.06, a, z), (x+.06, b, z+.018), mat); a, b = sorted((y, y+s*.02)); m.box((x-.05, a, z+.92), (x+.05, b, z+1.14), mat)
    m.tube([(x, y, z+.52), (x, y+s*.25, z+.52)], .014, mat, 8); [m.cyl((x+e, y+s*.58, z+.016), (x+e, y+s*.58, z+.036), .014, 'steel_grey', 6) for e in (-.035, .035)]
def tread(m, x0, x1, y0, y1, z, rise, mt, ms):                         # one step: tread board, riser down
    m.box((min(x0, x1)-.02, y0, z-.035), (max(x0, x1)+.02, y1, z), mt); m.box((min(x0, x1), y0, z-rise-.02), (max(x0, x1), y1, z-.03), ms)
def prism(m, top, bot):                                                 # convex slab between two quads, faces turned outwards
    t, b = A(top, float), A(bot, float); c = (t.mean(0)+b.mean(0))/2
    for q in [t, b]+[A([t[i], t[(i+1) % 4], b[(i+1) % 4], b[i]]) for i in range(4)]:
        m.quad(*(q if np.dot(np.cross(q[2]-q[0], q[3]-q[1]), q.mean(0)-c) > 0 else q[::-1]), 'steel_grey')
def ramp(x, deck, xa, xb, ya, yb, za, zb, n, th=.2):                    # invisible walking surface along the nosings; the steps themselves carry no collision
    st = (xb-xa)/n; m = ch(x, deck, '_ramp'); P = lambda dz: [(xa-st, ya, za+dz), (xb-st, ya, zb+dz), (xb-st, yb, zb+dz), (xa-st, yb, za+dz)]; prism(m, P(0), P(-th))
    P = lambda dz: [(xb-st, ya, zb+dz), (xb, ya, zb+dz), (xb, yb, zb+dz), (xb-st, yb, zb+dz)]; prism(m, P(0), P(-th))
def trunk(s):                                                          # plated shaft where stairs or ladders only pass a deck
    for d in ORDER[IDX[s['lo']]+1:IDX[s['hi']]]:
        x0, x1, y0, y1 = s['x0'], s['x1'], s['y0'], s['y1']; cx = (x0+x1)/2; z0 = float(zf(d, cx))-.05; z1 = float(zf(ORDER[IDX[d]+1], cx))+.02; m = ch(cx, d, '_stair'); t = .04
        for lo, hi in (((x0-t, y0-t), (x1+t, y0)), ((x0-t, y1), (x1+t, y1+t)), ((x0-t, y0), (x0, y1)), ((x1, y0), (x1+t, y1))): m.box((*lo, z0), (*hi, z1), 'steel_white')
def edges():                                                            # the thickness of the deck shows round every stair opening
    for d, s, (x0, y0, x1, y1) in EDGES:
        b = next((r for r in BY[ORDER[IDX[d]-1]] if r['x0']-.01 <= (x0+x1)/2 <= r['x1']+.01 and r['y0']-.01 <= (y0+y1)/2 <= r['y1']+.01), None); mat = 'oak' if s['kind'] == 'grand' else b['s']['c'] if b and b['type'] not in VOID else 'steel_white'
        mat = 'ceil_white' if mat == 'ceil_orn' else mat; m = ch((x0+x1)/2, d, '_tread'); lo, hi = lambda x: zf(d, x)-CEIL-.004, lambda x: zf(d, x)-.002
        for ax, at, n, a, e in (('x', x0, 1, y0, y1), ('x', x1, -1, y0, y1), ('y', y0, 1, x0, x1), ('y', y1, -1, x0, x1)): wallq(m, ax, at, n, a, e, *((float(lo(at)), float(hi(at))) if ax == 'x' else (lo, hi)), mat, .003)
def stairs():
    clim = []
    for s in D['stairs']:
        x0, x1, y0, y1, k = s['x0'], s['x1'], s['y0'], s['y1'], s['kind']; cx = (x0+x1)/2; zl, zh = float(zf(s['lo'], cx)), float(zf(s['hi'], cx)); m = ch(cx, s['lo'], '_stair'); W = y1-y0; H = zh-zl
        if k != 'lift': trunk(s)
        cls = R[s['a']]['s']; wood = 'oak' if cls['k'] in 'pn' else 'steel_grey'; tr = 'lino_red' if cls['k'] in 'pn' else 'floor_steel'
        if k == 'lift':
            m.box((x0, y0, zl), (x1, y1, zh), 'oak', '-z'); q = {**R[s['a']], 's': {**cls, 'w': 'oak', 'd': 'oak', 'k': 'p'}}; ht = min(H, R[s['a']]['ht']); zb = lambda u: zf(s['lo'], u)      # closed shafts in oak panelling; the gates (furnish.py) stand in the forward face, towards the lobby
            for ax, at, n, a, b in (('y', y0, -1, x0, x1), ('y', y1, 1, x0, x1), ('x', x0, -1, y0, y1)): dress(m, q, ax, at-n*T, n, a, b, zb, ht)
            for y, sg in ((y0, -1), (y1, 1)): [m.box((min(x, x+e*.035), min(y, y+sg*.035), zl), (max(x, x+e*.035), max(y, y+sg*.035), zl+ht), 'oak') for x, e in ((x0, -1), (x1, 1))]      # corner beads
            continue
        if k in ('ladder', 'ladder_out', 'spiral'):
            if k == 'spiral':
                n = int(np.ceil(H/.21)); rad = min(W, x1-x0)/2-.02; yc = (y0+y1)/2; m.cyl((cx, yc, zl), (cx, yc, zh+1), .06, 'steel_grey', 12); tm = ch(cx, s['lo'], '_tread'); turns = max(1, round(H/2.6))
                gap = lambda t: .17/turns < t < 1-.17/turns                # open at the foot and the head
                for i in range(n):
                    a0, a1 = np.pi*2*turns*i/n+np.pi, np.pi*2*turns*(i+1.15)/n+np.pi; z = zl+H*(i+1)/n; p = lambda a, r, dz: (cx+r*np.cos(a), yc+r*np.sin(a), z+dz)
                    for dz, f in ((0, 1), (-.04, -1)): tm.quads([[p(a0, .06, dz), p(a0, rad, dz), p(a1, rad, dz), p(a1, .06, dz)][::f]], 'floor_steel')
                    tm.quads([[p(a0, .06, -.04), p(a0, rad, -.04), p(a0, rad, 0), p(a0, .06, 0)][::1], [p(a0, rad, -.04), p(a1, rad, -.04), p(a1, rad, 0), p(a0, rad, 0)]], 'floor_steel')
                    if gap(i/n): m.cyl(p(a0, rad-.03, 0), p(a0, rad-.03, .95), .012, 'steel_grey', 6, caps=False)
                rm = ch(cx, s['lo'], '_ramp'); u = np.linspace(0, turns, 20*turns+1); f = lambda v, r, dz: (cx+r*np.cos(np.pi*(1+2*v)), yc+r*np.sin(np.pi*(1+2*v)), zl+H*min(1, v/turns+1/n)+dz-(H/n if v == 0 else 0))
                for v0, v1 in zip(u, u[1:]): prism(rm, *[[f(v0, .06, dz), f(v0, rad, dz), f(v1, rad, dz), f(v1, .06, dz)] for dz in (0, -.1)])
                z0 = zh; mh = ch(cx, s['hi'], '_stair'); A_ = np.linspace(0, 2*np.pi, 41); q = lambda a: np.minimum(1/np.maximum(abs(np.cos(a)), 1e-9)*(x1-x0)/2, 1/np.maximum(abs(np.sin(a)), 1e-9)*W/2)
                for a0, a1 in zip(A_, A_[1:]):                             # floor between the round stairwell and its square opening
                    P = lambda a, r, dz: (cx+r*np.cos(a), yc+r*np.sin(a), z0+dz); ri = rad+.02
                    mh.quads([[P(a0, ri, 0), P(a0, q(a0), 0), P(a1, q(a1), 0), P(a1, ri, 0)], [P(a0, ri, -.1), P(a1, ri, -.1), P(a1, q(a1), -.1), P(a0, q(a0), -.1)], [P(a0, ri, -.1), P(a0, ri, 0), P(a1, ri, 0), P(a1, ri, -.1)]], 'floor_steel')
                top = not any(t['name'] == s['name'] and t['lo'] == s['hi'] for t in D['stairs']); g = np.linspace(-np.pi+(.0 if top else .85), np.pi-.85, 28); rail(mh, np.stack([cx+(rad+.05)*np.cos(g), yc+(rad+.05)*np.sin(g), np.full(28, z0)], 1), 1.0, teak=False)
                a = np.linspace(.17/turns, 1-.17/turns, 34*turns); m.tube(np.stack([cx+(rad-.03)*np.cos(np.pi*2*turns*a+np.pi), yc+(rad-.03)*np.sin(np.pi*2*turns*a+np.pi), zl+H*a+1.05], 1), .02, 'steel_grey', 8); continue
            xm = x1-.25; w = min(.55, W-.2); yc = (y0+y1)/2
            for y in (yc-w/2, yc+w/2): m.cyl((xm, y, zl), (xm, y, zh+1.0), .022, 'steel_grey', 8)
            for z in np.arange(zl+.3, zh+.05, .3): m.cyl((xm, yc-w/2, z), (xm, yc+w/2, z), .013, 'steel_grey', 8, caps=False)
            ramp_ = ch(cx, s['hi'], '_ramp'); prism(ramp_, *[[(x0-.05, y0-.05, zh+dz), (x1+.05, y0-.05, zh+dz), (x1+.05, y1+.05, zh+dz), (x0-.05, y1+.05, zh+dz)] for dz in (0, -.08)])   # nobody falls down the hatch by walking; climbing passes through
            clim.append(dict(x=round(xm, 3), y=round(yc, 3), z0=round(zl, 3), z1=round(zh, 3))); continue
        if k == 'grand': grand(m, s, zl, zh); continue
        dog = W > 1.7 and k != 'stair_out'; rise = .19 if not dog else .18
        def flight(xa, xb, ya, yb, za, zb):                            # rises from xa to xb
            n = max(2, int(np.ceil((zb-za)/.2))); rr = (zb-za)/n; st = (xb-xa)/n
            tm = ch(cx, s['lo'], '_tread'); ramp(cx, s['lo'], xa, xb, ya, yb, za, zb, n)
            for i in range(n): tread(tm, xa+st*i, xa+st*(i+1), ya, yb, za+rr*(i+1), rr, tr, wood)
            for y in (ya+.03, yb-.03):
                P = A([(xa, y, za), (xb, y, zb)]); up = A([0, 0, .95]); m.tube(P+up, .028, 'oak' if wood == 'oak' else 'steel_grey', 8)
                for i in range(0, n+1, 2 if wood != 'oak' else 1): p = P[0]+(P[1]-P[0])*i/n; m.cyl(p, p+up, .012, 'brass' if wood == 'oak' else 'steel_grey', 6, caps=False)
                if y == ya+.03 or 1:
                    d = A([0, 0, .3]); a0, b0 = P[0]-d*.9, P[1]-d*.9; q = [a0-[0, .03, 0], b0-[0, .03, 0], b0-[0, .03, 0]+d, a0-[0, .03, 0]+d]; q2 = [v+[0, .06, 0] for v in q]; f = 1 if xb > xa else -1; m.quads([q[::f], q2[::-f], [q[0], q2[0], q2[1], q[1]][::f]], wood)
        if k.startswith('edge'):                                       # outside steps up to the edge of the next deck
            a, b = (x0, x1) if k == 'edge_f' else (x1, x0); flight(a, b, y0, y1, float(zf(s['lo'], a)), float(zf(s['hi'], b))); continue
        zb0, zb1 = float(zf(s['lo'], x0)), float(zf(s['hi'], x0))
        if dog:
            ld = min(1.0, W/2); zm = (zl+zh)/2; xm = x1-ld; ym = (y0+y1)/2; flight(x0+.02, xm, y0, ym-.04, zb0, zm); flight(xm, x0+.02, ym+.04, y1, zm, zb1); m.box((xm, y0, zm-.12), (x1, y1, zm), tr, '-z'); m.quads([[(xm, y0, zm-.12), (xm, y1, zm-.12), (x1, y1, zm-.12), (x1, y0, zm-.12)]], 'ceil_white' if wood == 'oak' else 'steel_white'); last = not any(t['name'] == s['name'] and t['lo'] == s['hi'] for t in D['stairs'])
            for (xa, ya), (xb, yb) in (((xm, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (xm, y1))): a_, b_ = sorted((xa, xb)), sorted((ya, yb)); e = .012; m.box((a_[0]-(e if xa == xb else 0), b_[0]-e, zm-.150), (a_[1]+e, b_[1]+e, zm-.0), 'oak' if wood == 'oak' else 'steel_grey')      # string round the landing
            (oakrail(m, [(xm+.06, y0+.05, zm), (x1-.05, y0+.05, zm), (x1-.05, y1-.05, zm), (xm+.06, y1-.05, zm)], .95, False) if wood == 'oak' else rail(m, [(xm+.06, y0+.05, zm), (x1-.05, y0+.05, zm), (x1-.05, y1-.05, zm), (xm+.06, y1-.05, zm)], .95, teak=False))
            for y in (y0+.05, y1-.05): post(m, x1-.05, y, zl, zm+1.01 if last else zh, last) if wood == 'oak' else m.cyl((x1-.05, y, zl), (x1-.05, y, zm+1. if last else zh), .045, 'paint_white', 14)      # they carry the landing, deck upon deck
            if wood == 'oak': [post(m, x0+.02, y, zl, zl+1.06) for y in (ym-.07,)]; post(m, xm+.03, ym, zm-.15, zm+1.06)
        else: flight(x0+.02, x1-.02, y0, y1, zb0, float(zf(s['hi'], x1)))
        if k != 'stair_out' or 1:                                      # guard rail round the opening, entry side(s) free
            z = lambda x: float(zf(s['hi'], x)); mm = ch(cx, s['hi'], '_stair'); o = .05; guard = (lambda m, P, h, teak: oakrail(m, P, h)) if wood == 'oak' and k == 'stair' else rail
            xf = x0-front(s)
            for y in (y0-o, y1+o): guard(mm, [(xf, y, z(xf)), (x1, y, z(x1))], .95, teak=wood == 'oak')
            if front(s) > .2: guard(mm, [(xf-o, y0-o, z(xf)), (xf-o, y1+o, z(xf))], .95, teak=wood == 'oak')
            if dog: guard(mm, [(x1+o, y0-o, z(x1)), (x1+o, y1+o, z(x1))], .95, teak=wood == 'oak')
            if dog and not any(t['name'] == s['name'] and t['lo'] == s['hi'] for t in D['stairs']): guard(mm, [(x0-o, y0-o, z(x0)), (x0-o, (y0+y1)/2, z(x0))], .95, teak=wood == 'oak')   # top deck: nothing but air over the lower flight
    return clim
def grand(m, s, zl, zh):                                               # central flight up to the clock landing, two flights back up along the sides
    x0, x1, y0, y1 = s['x0'], s['x1'], s['y0'], s['y1']; H = zh-zl; zm = zl+H*.5; ld = 1.5; xm = x1-ld; cw = 1.35; sw = (y1-y0)/2-cw-.12
    n = int(round((zm-zl)/.17)); rr = (zm-zl)/n; st_ = (xm-x0)/n; md = (x0+x1)/2; ramp(md, s['lo'], x0, xm, -cw, cw, zl, zm, n); full = m; m = ch(md, s['lo'], '_tread'); low = not any(t['name'] == s['name'] and t['hi'] == s['lo'] for t in D['stairs'])
    for i in range(n):
        x = x0+st_*i; fl = max(0, .5-i*.17); m.box((x, -cw-fl, zl if low else max(zl-.02, zl+rr*i-.18)), (x+st_+.02, cw+fl, zl+rr*(i+1)-.02), 'oak'); m.box((x-.025, -cw-fl, zl+rr*(i+1)-.03), (x+st_, cw+fl, zl+rr*(i+1)), 'lino_tile')
    m = full; m.box((xm, y0, zm-.2), (x1, y1, zm), 'oak'); m.box((xm+.01, y0+.02, zm), (x1-.02, y1-.02, zm+.01), 'lino_tile')
    up_ = next((t for t in D['stairs'] if t['name'] == s['name'] and t['lo'] == s['hi']), None); clockwall = (s['name'], s['lo']) == ('grand_fwd', 'A')
    if not clockwall:                                                  # below it the landings stand against a panelled bulkhead with an oil painting; the lifts are behind
        zt = (zh+float(zf(up_['hi'], (x0+x1)/2)))/2-.2 if up_ else zh+.98; ya, yb = y0-.06, y1+.06; m.box((x1-.03, ya, zl), (x1+.04, yb, zt), 'oak')
        for a, b in ((ya, -1.02), (1.02, yb)): wainscot(m, 'x', x1-.03, -1, a, b, zm, zt)
        V = lambda u, w_, lo, hi, t: vbox(m, 'x', x1-.03, -1, u, w_, lo, hi, t, 'oak'); V(0, 2.04, zm, zm+.15, .030); V(0, 2.04, zm+.15, zm+.17, .022); V(0, 2.04, zt-.11, zt, .030); V(0, 2.04, zt-.03, zt, .055)
        for e in (-1, 1): V(e*.96, .12, zm+.17, zt-.11, .034); V(e*.96, .15, zt-.19, zt-.11, .045); V(e*.96, .15, zm+.17, zm+.25, .045)      # pilasters beside the canvas
        wainscot(m, 'x', x1+.04, 1, ya, yb, zl, zh-.30); (not up_ or (s['name'], s['hi']) == ('grand_fwd', 'A')) and wainscot(m, 'x', x1+.04, 1, ya, yb, zh, zt); up_ or m.box((x1-.07, ya, zt), (x1+.08, yb, zt+.04), 'oak')
    for sg in (-1, 1):                                                 # the landing is railed in; on A deck the clock panel stands in the middle of its back
        c = 1.50; clockwall and balustrade(m, (x1-.06, sg*c, zm), (x1-.06, sg*(y1-.05), zm)); balustrade(m, (xm, sg*(y1-.05), zm), (x1-.06, sg*(y1-.05), zm)); newel(m, (x1-.09, sg*(y1-.09), zm), 1.0)
    if low:                                                            # the space under the landing is panelled in on the lowest deck
        for ax, at, n, a, b in (('x', xm+.05, -1, y0+.05, -cw-.02), ('x', xm+.05, -1, cw+.02, y1-.05), ('x', x1-.05, 1, y0+.05, y1-.05), ('y', y0+.05, -1, xm+.05, x1-.05), ('y', y1-.05, 1, xm+.05, x1-.05)): wainscot(m, ax, at, n, a, b, zl, zm-.2)
    n2 = int(round((zh-zm)/.17)); r2 = (zh-zm)/n2; s2 = (xm-x0)/n2
    for sg in (-1, 1):
        a, b = sorted((sg*(cw+.12), sg*(y1-.0)))
        ramp(md, s['lo'], xm, x0, a, b, zm, zh, n2); m = ch(md, s['lo'], '_tread')
        for i in range(n2): x = xm-s2*(i+1); m.box((x, a, zm+r2*i-.18), (x+s2+.02, b, zm+r2*(i+1)-.02), 'oak'); m.box((x-.0, a, zm+r2*(i+1)-.03), (x+s2+.025, b, zm+r2*(i+1)), 'lino_tile')
        m = full
        for y, za, zb, xa, xb in ((sg*(cw+.06), zl, zm, x0, xm), (sg*(cw+.12), zm, zh, xm, x0), (sg*(y1-.05), zm, zh, xm, x0)): balustrade(m, (xa, y, za), (xb, y, zb))
        yo = sg*(y1+.06); z = zh; balustrade(ch((x0+x1)/2, s['hi'], '_stair'), (x0, yo, z), (x1, yo, z), 1.0)
    mm = ch((x0+x1)/2, s['hi'], '_stair'); clockwall and balustrade(mm, (x1+.06, y0-.06, zh), (x1+.06, y1+.06, zh), 1.0); (None if any(t['name'] == s['name'] and t['lo'] == s['hi'] for t in D['stairs']) else balustrade(mm, (x0-.02, -cw-.05, zh), (x0-.02, cw+.05, zh), 1.0)); newel(m, (x0+.2, -cw-.4, zl)); newel(m, (x0+.2, cw+.4, zl))
def wainscot(m, ax, at, n, a, b, z0, z1, mat='oak'):                    # low wall of framed panels with skirting and cornice
    wallq(m, ax, at, n, a, b, *((z0, z1) if ax == 'x' else (lambda x: np.full_like(x, z0), lambda x: np.full_like(x, z1))), mat, 0); c = max(1, round((b-a)/.62)); w = (b-a)/c; V = lambda u, w_, lo, hi, t: vbox(m, ax, at, n, u, w_, lo, hi, t, mat)
    V((a+b)/2, b-a+.04, z0, z0+.15, .030); V((a+b)/2, b-a+.02, z0+.15, z0+.17, .022); V((a+b)/2, b-a+.04, z1-.11, z1, .030); V((a+b)/2, b-a+.08, z1-.03, z1, .055)
    for i in range(c+1): V(min(max(a+i*w, a+.04), b-.04), .08, z0+.17, z1-.11, .020)
    for i in range(c):
        u = a+(i+.5)*w; lo, hi = z0+.21, z1-.15; p = w-.16; V(u, p-.10, lo+.05, hi-.05, .014)
        for v in (lo, hi-.02): V(u, p, v, v+.02, .017)
        for e in (-1, 1): V(u+e*(p/2-.01), .02, lo, hi, .017)
def post(m, x, y, z0, z1, cap=True):                                   # square oak post with a turned head
    m.box((x-.045, y-.045, z0), (x+.045, y+.045, z1), 'oak'); m.box((x-.058, y-.058, z1-.055), (x+.058, y+.058, z1-.030), 'oak'); cap and m.lathe([(0, 0), (.050, 0), (.052, .010), (.030, .020), (.026, .032), (.044, .055), (.047, .075), (.036, .098), (.014, .110), (0, .112)], 'oak', (x, y, z1), 16)
def oakrail(m, P, h=.95, posts=True):                                  # handrail on turned balusters, posts at the corners
    P = A(P, float); up = A([0, 0, 1.]); m.tube(P+up*h, .034, 'oak', 10)
    for a, b in zip(P, P[1:]):
        L = np.linalg.norm(b-a); n = max(1, round(L/.135)); m.tube([a+up*.09, b+up*.09], .019, 'oak', 6)
        for i in range(n): p = a+(b-a)*(i+.5)/n; m.lathe([(.011, .09), (.011, .16), (.017, .19), (.011, .22), (.018, .40), (.010, .58), (.011, .72), (.017, .745), (.011, .77), (.011, h-.02)], 'oak', tuple(p), 9)
    for p in P if posts else (): post(m, p[0], p[1], p[2], p[2]+h+.06)
def newel(m, p, h=1.25): x, y, z = p; m.box((x-.09, y-.09, z), (x+.09, y+.09, z+h), 'oak'); m.box((x-.12, y-.12, z), (x+.12, y+.12, z+.16), 'oak'); m.box((x-.12, y-.12, z+h-.1), (x+.12, y+.12, z+h), 'oak'); m.lathe([(0, 0), (.06, .02), (.03, .06), (.085, .16), (.06, .25), (.02, .3), (0, .31)], 'oak', (x, y, z+h), 14)
def balustrade(m, a, b, h=.98):                                        # oak rail, wrought-iron scrolls with gilt centres
    a, b = A(a, float), A(b, float); L = np.linalg.norm((b-a)[:2]); up = A([0, 0, 1.]); d = (b-a)/L; n = max(1, round(L/.42)); m.tube([a+up*h, b+up*h], .045, 'oak', 10); m.tube([a+up*.1, b+up*.1], .025, 'oak', 6); m.tube([a+up*(h-.14), b+up*(h-.14)], .012, 'iron', 6)
    t = np.linspace(0, 2.6*np.pi, 22); sp = np.stack([.095*np.exp(-.16*t)*np.cos(t), .095*np.exp(-.16*t)*np.sin(t)], 1)
    for i in range(n):
        c = a+d*L*(i+.5)/n; e = a+d*L*i/n; m.cyl(e+up*.1, e+up*h, .011, 'iron', 6, caps=False)
        for zc, sg in ((.33, 1), (.63, -1)): m.tube(c+sp[:, :1]*d*sg+up*(zc+sp[:, 1:]*sg), .008, 'iron', 5)
        m.lathe([(0, -.03), (.03, 0), (0, .03)], 'gilt', tuple(c+up*.48), 8)
if __name__ == '__main__':
    OUTD.mkdir(parents=True, exist_ok=True); [f.unlink() for f in OUTD.glob('st_*.tmesh')]
    SLIDES.update(sliding()); structure(); glazing(); print(corners(), 'corner posts'); DR = doors(); CL = stairs(); edges(); import pipes; print(pipes.build(globals()), 'runs of pipes and trunks'); CH['shell'] = shell(); print(pull_in(plating(CH['shell'].arrays()[0])), 'corners drawn in behind the plating'); import marks; print(marks.build(globals()), 'painted faces on the shell'); tot = 0; names = []
    rng = np.random.default_rng(1912); ph = rng.uniform(0, 6.28, (6, 2)); fr = rng.uniform(.5, 5, (6, 2))
    jag = lambda P: P[:, 0]-XB+sum(.55/(1+i*.6)*np.sin(fr[i, 0]*P[:, 1]+ph[i, 0])*np.cos(fr[i, 1]*P[:, 2]+ph[i, 1]) for i in range(6))
    for k, m in sorted(CH.items()):
        if not m.ntri(): continue
        X = np.concatenate(m.P)[..., 0]
        for part, sgn in (('bow', 1), ('stern', -1)):
            if (sgn > 0 and X.max() < XB-2) or (sgn < 0 and X.min() > XB+2): continue
            c = m if (X.min() > XB+2 or X.max() < XB-2) else m.clip(lambda P: sgn*jag(P))
            if c.ntri(): n = f'st_{part}_{k}'; tot += c.write(OUTD/f'{n}.tmesh', nanite=not k.endswith(('_ramp', '_glass')), nocoll=k.endswith(('_tread', '_pipe'))); names.append(n)
    import tear
    for n, c in tear.build(globals(), jag).items(): tot += c.write(OUTD/f'{n}.tmesh', nanite=True, nocoll=True); names.append(n)
    rooms = [dict(id=r['id'], h=round(r.get('ht', 0), 3), out=r['type'] in OUT or r['type'] == 'promenade2', open=bool(r.get('open')), sty=r['s']['k'], wall=r['s']['w']) for r in R]
    (ROOT/'build/struct.json').write_text(json.dumps(dict(meshes=names, doors=DR, ladders=CL, rooms=rooms, xb=XB, wins=WINS)))
    print(len(names), 'meshes', tot, 'triangles', len(PORTS), 'ports', len(WINS), 'windows', len(DR), 'doors', len(CL), 'ladders', sorted({x for m in CH.values() for x in m.mats}))
