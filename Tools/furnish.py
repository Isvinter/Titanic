"""Rule-based furnishing of all rooms and placement of deck equipment. build(rooms, struct, lamps) -> props dict, extra lamps."""
import collections, json, pathlib
import numpy as np
import gen_ship as G, props, exterior
from gen_mesh import half, bw
ROOT = G.ROOT; LIB = {**props.LIB, **exterior.LIB}; FT = .3048; ft = lambda f: (425-f)*FT; r3 = lambda v: round(float(v), 3)
D = json.loads((ROOT/'Data/rooms.json').read_text()); Z = D['decks']; AT = collections.defaultdict(list)
def put(n, x, y, z, yaw=0, pitch=0, roll=0, s=1):
    t = [r3(x), r3(y), r3(z), r3(yaw % 360), r3(pitch), r3(roll), r3(s)]
    while len(t) > 4 and t[-1] == (1 if len(t) == 7 else 0): t.pop()
    AT[n].append(t)
class Room:
    def __init__(s, r, doors, stairs, ladders, ends=()):
        s.r = r; s.z0 = Z[r['deck']]; s.q = np.random.default_rng(r['id']+7); T = .06; s.x0, s.x1 = r['x0']+T, r['x1']-T; s.occ = []; s.log = []; s.solid = []; s.tg = []; top = min(r['h'], 1.9)
        def edge(sg):                                                  # usable half breadth: narrowest point of the lining over furniture height
            xs = np.linspace(s.x0, s.x1, 5); z = s.z0+G_sheer(xs); return min(float((bw(r['deck'], xs)-.1 if r['deck'] in ('A', 'BOAT') else np.minimum(half(xs, z), half(xs, z+top))-.42).min()), 99)
        s.y0 = -edge(-1) if r['hullP'] else r['y0']+T; s.y1 = edge(1) if r['hullS'] else r['y1']-T
        for d in doors:
            w = d['w']/2+.12; big = .75 if d['kind'] == 'open' else 1.0; s.occ.append((d['x']-big, d['y']-w, d['x']+big, d['y']+w) if d['axis'] == 'x' else (d['x']-w, d['y']-big, d['x']+w, d['y']+big)); s.tg.append((d['x'], d['y']))
        for t in stairs:                                               # landings before the first and behind the last step stay free
            st = t['kind'] in ('stair_out', 'edge_f', 'edge_a') or (t['kind'] == 'stair' and t['y1']-t['y0'] <= 1.7); s.solid.append((t['x0'], t['y0'], t['x1'], t['y1'])); s.occ.append((t['x0']-(1.4 if t['kind'] != 'grand' else 2.2), t['y0']-.5, t['x1']+(1.4 if st else .25), t['y1']+.5))
        for l in ladders: s.occ.append((l['x']-1.1, l['y']-.6, l['x']+.4, l['y']+.6))
        for x, y in ends: s.occ.append((x-.4, y-.4, x+.4, y+.4)); s.tg.append((x, y))
    L = property(lambda s: s.x1-s.x0); W = property(lambda s: s.y1-s.y0); cx = property(lambda s: (s.x0+s.x1)/2); cy = property(lambda s: (s.y0+s.y1)/2)
    def z(s, x): return s.z0+float(G_sheer(x))
    def free(s, b): return b[0] >= s.x0-.01 and b[1] >= s.y0-.01 and b[2] <= s.x1+.01 and b[3] <= s.y1+.01 and all(b[2] <= o[0]+.005 or b[0] >= o[2]-.005 or b[3] <= o[1]+.005 or b[1] >= o[3]-.005 for o in s.occ)
    def at(s, n, x, y, yaw=0, pad=.0, dz=0, jitter=0, force=False, fp=None):
        d, w = fp or LIB[n][3]; k = int(round(yaw/90)) % 2; a, b = (w, d) if k else (d, w); bx = (x-a/2-pad, y-b/2-pad, x+a/2+pad, y+b/2+pad)
        if pad: bx = (max(bx[0], min(s.x0, x-a/2)), max(bx[1], min(s.y0, y-b/2)), min(bx[2], max(s.x1, x+a/2)), min(bx[3], max(s.y1, y+b/2)))
        if not force and not s.free(bx): return False
        s.occ.append((x-a/2, y-b/2, x+a/2, y+b/2)); put(n, x, y, s.z(x)+dz, yaw+jitter*s.q.uniform(-1, 1)); s.log.append((n, AT[n][-1], (x-a/2, y-b/2, x+a/2, y+b/2), LIB[n][1] == 0 and dz < 1 and LIB[n][4])); return True
    def ensure_paths(s, targets, R=.30, c=.1):                         # every door, stair foot and ladder stays connected; blocking pieces go
        from scipy.ndimage import label
        nx, ny = max(1, int(s.L/c)+1), max(1, int(s.W/c)+1); X, Y = np.meshgrid(s.x0+np.arange(nx)*c, s.y0+np.arange(ny)*c, indexing='ij'); gone = 0
        idx = [(min(nx-1, max(0, int(round((x-s.x0)/c)))), min(ny-1, max(0, int(round((y-s.y0)/c))))) for x, y in targets]
        while True:
            f = (X >= s.x0+R-.12) & (X <= s.x1-R+.12) & (Y >= s.y0+R-.12) & (Y <= s.y1-R+.12); B = [e for e in s.log if e[3]]
            for b in [e[2] for e in B]+s.solid: f &= ~((X > b[0]-R) & (X < b[2]+R) & (Y > b[1]-R) & (Y < b[3]+R))
            lab, n = label(f); hit = []
            for i, j in idx: w = lab[max(0, i-6):i+7, max(0, j-6):j+7]; hit.append(set(np.unique(w[w > 0])))
            if not hit or set.intersection(*hit) or not B: return gone
            n, t, b, _ = B[-1]; AT[n].remove(t); s.log.remove(B[-1]); s.occ.remove(b); gone += 1
    def wall(s, n, walls='PSAF', order='any', gap=.02, dz=0, pad=0):    # P port, S starboard, A aft, F forward wall
        d, w = LIB[n][3]
        for k in walls:
            lo, hi = (s.x0, s.x1) if k in 'PS' else (s.y0, s.y1); c = np.arange(lo+w/2+.02, hi-w/2-.01, .1)
            if not len(c): continue
            if order == 'mid': c = c[np.argsort(abs(c-(lo+hi)/2))]
            elif order == 'end': c = c[::-1]
            for u in c:
                x, y, yaw = {'P': (u, s.y0+d/2+gap, 90), 'S': (u, s.y1-d/2-gap, 270), 'A': (s.x0+d/2+gap, u, 0), 'F': (s.x1-d/2-gap, u, 180)}[k]
                if s.at(n, x, y, yaw, pad, dz): return (x, y, yaw)
        return None
    def grid(s, n, dx, dy, fn=None, m=.5, yaw=0):                      # regular pattern over the free area
        d, w = LIB[n][3]; nx, ny = max(1, int((s.L-2*m+dx-d)/dx)), max(1, int((s.W-2*m+dy-w)/dy)); c = 0
        for i in range(nx):
            for j in range(ny):
                x, y = s.cx+(i-(nx-1)/2)*dx, s.cy+(j-(ny-1)/2)*dy
                if s.at(n, x, y, yaw): c += 1; fn and fn(x, y)
        return c
def G_sheer(x): x = np.asarray(x, float); return np.where(x > 10, 3.96*np.maximum(0, (x-10)/119.5)**2, 1.52*np.maximum(0, (-x-30)/99.5)**2)
def off(s, n, x, y, dx, dy, yaw, a): c, k = np.cos(np.radians(a)), np.sin(np.radians(a)); return s.at(n, x+dx*c-dy*k, y+dx*k+dy*c, yaw+a, jitter=4)
def seat_table(s, tab, ch, x, y, sides=2, long=1.9):                   # chairs along the long sides (table axis x)
    n = 3 if long > 1.8 else 2
    for i in range(n):
        for sg in (-1, 1): s.at(ch, x+(i-(n-1)/2)*(long-.7)/max(1, n-1), y+sg*.78, 270 if sg > 0 else 90, jitter=6)
def cabin(s, cls):
    p, w = s.q.random(), s.wall
    if cls == 1:
        a = w('bed_brass', 'PSAF' if s.r['hullP'] else 'SPAF') if 0 else None; bed = w('bed_single' if s.L*s.W < 9 else 'bed_brass', 'AF') if 0 else None
        # beds stand lengthwise along a wall: footprint depth is the length, so turn them by hand
        for y in ((s.y0+.55, s.y1-.55) if s.r['hullP'] else (s.y1-.55, s.y0+.55)):
            for x in (s.x0+1.05, s.x1-1.05):
                if s.at('bed_brass', x, y, 0 if x < s.cx else 180): bed = 1; break
            if bed: break
        if s.W*s.L > 14: any(s.at('bed_single', x, y, 0) for y in (s.y0+.5, s.y1-.5) for x in (s.x1-1.05, s.x0+1.05))
        w('washstand', 'AFPS', 'mid') or w('washstand1'); w('wardrobe', 'FAPS', 'end') or w('wardrobe1'); s.L*s.W > 11 and w('sofa', 'PSAF', 'mid'); s.L*s.W > 16 and w('desk', 'SPAF', 'mid')
        for _ in range(1+(s.L*s.W > 11)): loose(s, 'armchair_red' if p < .4 else 'armchair' if p < .7 else 'chair_mah')
        s.L*s.W > 13 and loose(s, 'table_tea'); p < .6 and loose(s, 'suitcase'); p > .5 and loose(s, 'trunk'); loose(s, 'vest'); w('painting', 'AFPS', 'mid', gap=-.04, dz=1.25)
    elif cls == 2:
        for y in (s.y0+.42, s.y1-.42): s.at('berth2', s.x0+1.0 if p < .5 else s.x1-1.0, y, 180 if y > s.cy else 0)
        w('washstand', 'AFPS', 'mid') or w('washstand1'); w('wardrobe1', 'AFPS', 'end'); s.L*s.W > 11 and w('sofa', 'AF'); loose(s, 'chair_mah'); loose(s, 'suitcase'); p < .5 and loose(s, 'suitcase'); loose(s, 'vest')
    else:
        for y in (s.y0+.40, s.y1-.40):
            for x in ((s.x0+.98, s.x1-.98) if s.L > 4.2 else (s.x0+.98,)): s.at('bunk', x, y, 180 if y > s.cy else 0)
        w('washstand1', 'FAPS', 'mid') or w('basin'); loose(s, 'suitcase'); loose(s, 'suitcase'); p < .5 and loose(s, 'sack'); loose(s, 'vest'); w('hooks', 'AF', gap=-.04, dz=1.6)
def loose(s, n, k=1):
    c = 0
    for _ in range(k*14):
        if s.at(n, s.q.uniform(s.x0+.3, s.x1-.3), s.q.uniform(s.y0+.3, s.y1-.3), 90*s.q.integers(4), .02, jitter=14): c += 1
        if c >= k: break
    return c
def coal_floor(s, x0, x1, y0, y1, n):
    for _ in range(n): x, y = s.q.uniform(x0, x1), s.q.uniform(y0, y1); put(f'coal{s.q.integers(1, 4)}', x, y, s.z(x)+.02, s.q.uniform(0, 360))
def seating(s, chair, table, dx=2.6, dy=2.6, sofa=None):
    if sofa: [s.wall(sofa, k, 'mid') for k in 'PSAF']
    def ring(x, y):
        for a in (0, 90, 180, 270)[:3+s.q.integers(2)]: r = np.radians(a); s.at(chair, x+.86*np.cos(r), y+.86*np.sin(r), a+180, jitter=12)
    s.grid(table, dx, dy, ring, .9)
def dining(s, tab, ch, dx, dy, lng):
    s.grid(tab, dx, dy, lambda x, y: seat_table(s, tab, ch, x, y, long=lng), .6)
def columns(s, n, h, dx=5.5, dy=5.0):
    nx, ny = max(1, int(s.L/dx)), max(2, int(s.W/dy)//2*2)
    for i in range(nx):
        for j in range(ny): x, y = s.cx+(i-(nx-1)/2)*dx, s.cy+(j-(ny-1)/2)*dy; bx = (x-.25, y-.25, x+.25, y+.25); s.free(bx) and (s.occ.append(bx), put(n, x, y, s.z(x), s=round((h+.02)/(2.6 if n != 'pillar' else 2.3), 3)))
def furnish(s):
    t, w, q = s.r['type'], s.wall, s.q; A_ = s.L*s.W; h = s.r['h']
    if t in ('cab1', 'suite', 'captain'): cabin(s, 1); t == 'captain' and w('bathtub')
    elif t in ('cab2', 'officer', 'engineer', 'maids_saloon' if A_ < 20 else '-'): cabin(s, 2)
    elif t == 'cab3': cabin(s, 3)
    elif t in ('crew', 'crew_dorm', 'berths3'):
        s.grid('bunk', 2.15, 1.75, m=.15) if t != 'crew' else cabin(s, 3); loose(s, 'chair_3rd', 1); loose(s, 'suitcase', min(6, int(A_/10))); loose(s, 'vest', min(5, int(A_/12)))
    elif t == 'bath': w('bathtub', 'PSAF'); w('basin'); w('toilet'); loose(s, 'chair_3rd')
    elif t == 'lav': [w('toilet', 'PSAF', pad=.12) for _ in range(int(A_/3)+1)]; [w('basin', 'SPFA', pad=.1) for _ in range(int(A_/4)+1)]; loose(s, 'bucket')
    elif t == 'reception':
        columns(s, 'column', h, 5.2, 5.2); [w('sofa', k, 'mid') for k in 'PSPS']; w('piano', 'FA', 'mid'); [w('palm', k) for k in 'PSAF']; seating(s, 'wicker', 'table_wicker', 3.1, 3.0)
    elif t == 'dining1': columns(s, 'column', h, 5.6, 5.4); [w('sideboard', k, 'mid') for k in 'AAFF']; dining(s, 'table_dining', 'chair_leather', 3.0, 2.75, 1.9); w('piano', 'AF')
    elif t == 'restaurant': columns(s, 'column_oak', h, 5, 6); [w('sideboard', k, 'mid') for k in 'AP']; dining(s, 'table_dining4', 'chair_mah', 2.4, 2.5, 1.3)
    elif t == 'cafe_parisien': s.grid('table_cafe', 2.4, 2.2, lambda x, y: [s.at('wicker', x+.85*c, y, 180 if c > 0 else 0, jitter=8) for c in (-1, 1)], .4); [w('palm', k) for k in 'AFP']
    elif t == 'dining2': columns(s, 'column_oak', h, 6, 6); dining(s, 'table_dining', 'chair_leather', 2.9, 2.6, 1.9); w('piano', 'AF', 'mid'); w('sideboard', 'AF')
    elif t == 'dining3': columns(s, 'pillar', h, 6, 5); s.grid('table_long', 1.9, 3.1, lambda x, y: [[s.at('chair_3rd', x+sg*.68, y+dy, 180 if sg > 0 else 0, jitter=6) for dy in (-.85, 0, .85)] for sg in (-1, 1)], .5)
    elif t == 'lounge': columns(s, 'column_oak', h, 7, 6.5); w('fireplace', 'AF', 'mid'); [w('bookcase', k) for k in 'FF']; w('piano', 'P'); seating(s, 'armchair', 'table_tea', 3.4, 3.2, 'sofa')
    elif t == 'reading_room': w('fireplace', 'AF', 'mid'); [w('desk', 'PSAF', 'mid', pad=.4) for _ in range(5)]; seating(s, 'armchair_red', 'table_tea', 3.4, 3.2, 'sofa')
    elif t == 'smoking_room': columns(s, 'column_oak', h, 7, 6); w('fireplace_dark', 'AF', 'mid'); seating(s, 'armchair_leather', 'table_card', 3.1, 3.1, 'sofa_leather')
    elif t in ('smoke2', 'library2', 'smoke3', 'general3', 'maids_saloon'):
        columns(s, 'column_oak' if t in ('smoke2', 'library2') else 'pillar', h, 6, 5.5); [w('bookcase', k) for k in ('AF' if t == 'library2' else '')]
        if t in ('smoke3', 'general3'): [w('bench_long', k) for k in 'PSPSAF']; s.grid('table_card', 3, 2.6, lambda x, y: [s.at('chair_3rd', x+.8*np.cos(a), y+.8*np.sin(a), np.degrees(a)+180, jitter=10) for a in (0, PI2, 2*PI2, 3*PI2)], .7); t == 'general3' and w('piano')
        else: seating(s, 'armchair_leather' if t == 'smoke2' else 'chair_mah', 'table_card', 3, 2.9, 'sofa_leather' if t == 'smoke2' else 'sofa')
    elif t == 'verandah': seating(s, 'wicker', 'table_wicker', 2.7, 2.6); [w('palm', k) for k in 'PSAF']
    elif t in ('restaurant_reception',): seating(s, 'armchair_red', 'table_tea', 3, 3, 'sofa'); [w('palm', k) for k in 'AF']
    elif t in ('grand_stair', 'aft_grand_stair'): [w('sofa', k, 'mid') for k in 'PSPS']; [w('palm', k) for k in 'PSAF']; s.r['deck'] in 'ABC' and [loose(s, 'armchair_red') for _ in range(3)]
    elif t in ('hall2', 'hall3', 'open_space3', 'hall_baths', 'spiral_hall'): A_ > 25 and [w('bench_long' if t != 'hall2' else 'sofa', k, 'mid') for k in ('PS' if t != 'open_space3' else 'PPPSSSAF')]; t == 'open_space3' and columns(s, 'pillar', h, 5, 5)
    elif t in ('pantry', 'pantry2', 'galley', 'galley3', 'crew_galley'):
        t in ('galley', 'galley3', 'crew_galley') and s.grid('range', 4.2, 3.4, m=1.2); columns(s, 'pillar', h, 6, 5); s.grid('counter', 2.6, 2.6, m=1.3); [w('shelf', k) for k in 'PSAFPSAF']; loose(s, 'bucket', 3); loose(s, 'sack', 3); loose(s, 'barrel', 3)
    elif t in ('crew_mess', 'engineers_mess'): s.grid('table_long', 2.2, 2.9, lambda x, y: [s.at('bench_long', x+sg*.62, y) for sg in (-1, 1)], .4); w('shelf')
    elif t == 'gymnasium': s.grid('gymbike', 2.4, 1.6, m=.9) if 0 else [s.at('gymbike', s.cx+dx, s.cy-1.5, 0) for dx in (-1, 1)]; s.at('gymhorse', s.cx-2.5, s.cy+1.2, 0) or loose(s, 'gymhorse'); s.at('rower', s.cx+1.5, s.cy+1.4, 0) or loose(s, 'rower'); w('hooks', 'AF', dz=1.6)
    elif t == 'squash_court': pass
    elif t in ('turkish_cooling', 'turkish_bath', 'turkish_shampoo'): columns(s, 'column', h, 3.5, 3) if t == 'turkish_cooling' else None; [w('sofa_leather', k) for k in ('PSAF' if t != 'turkish_shampoo' else '')]; t == 'turkish_shampoo' and [w('basin', k) for k in 'PSAF']; t == 'turkish_cooling' and seating(s, 'chair_mah', 'table_tea', 3, 3)
    elif t == 'swimming_bath': s.at('pool', s.cx, (s.y0+s.y1)/2, 0) or s.at('pool', s.cx, s.cy, 0, force=True); [w('bench_long', k) for k in 'AF']
    elif t in ('purser', 'enquiry', 'cloakroom', 'surgery', 'office', 'officers_smoke'): w('desk', 'PSAF', 'mid'); w('counter_oak', 'PSAF'); w('bookcase'); loose(s, 'chair_oak', 2); t == 'officers_smoke' and w('sofa_leather')
    elif t == 'hospital': [s.at('bunk', x, y) for x in np.arange(s.x0+1, s.x1-1, 2.3) for y in (s.y0+.4, s.y1-.4)]; w('basin'); w('shelf'); loose(s, 'chair_3rd')
    elif t == 'marconi': w('marconi', 'FAPS', 'mid'); w('berth_box', 'PSAF') if 0 else s.at('berth_box', s.x0+1, s.y0+.4, 0); loose(s, 'chair_oak')
    elif t == 'wheelhouse': s.at('wheel', s.x1-1.6, 0, 0, force=True); s.at('binnacle', s.x1-.55, 0, 0, force=True); [s.at('telegraph', s.x1-1.0, y, 90) for y in (-2, 2)]; w('counter_oak', 'A')
    elif t == 'bridge': [s.at('telegraph', s.x1-1.3, y, 90, force=True) for y in (-5, -2.4, 2.4, 5)]; s.at('binnacle', s.x1-1.3, 0, 0, force=True)
    elif t in ('store', 'linen', 'cold_store', 'engine_stores', 'workshop', 'baggage', 'mail_room', 'post_office', 'cargo', 'cold_cargo'):
        if t == 'post_office': [w('post_rack', k) for k in 'PSAFSF']; w('counter_oak'); loose(s, 'sack', 14); loose(s, 'chair_oak', 2)
        elif t == 'mail_room': loose(s, 'sack', 70); [w('post_rack', k) for k in 'SA']
        elif t == 'baggage': loose(s, 'trunk', 26); loose(s, 'suitcase', 34); loose(s, 'crate', 8)
        elif t == 'cargo': (s.r['deck'] == 'O' and s.x0 > 81 and s.x0 < 87 and s.at('renault', s.cx, s.cy+4, 0)); n = int(min(60, A_/3.2)); loose(s, 'crate_big', n//3); loose(s, 'crate', n); loose(s, 'barrel', n//2); loose(s, 'sack', n//3)
        elif t in ('cold_store', 'cold_cargo'): [w('coldpipes', k) for k in 'PSAF']; loose(s, 'crate', min(10, int(A_/4))); loose(s, 'barrel', min(6, int(A_/7))); [w('shelf', k) for k in 'AF']
        elif t == 'linen': [w('shelf', k) for k in 'PSAFPS']
        elif t == 'workshop': [w('counter', k) for k in 'SFA']; [w('shelf', k) for k in 'SF']; loose(s, 'crate', 3); loose(s, 'bucket', 2)
        else: [w('shelf', k) for k in 'PSAF']; loose(s, 'crate', min(8, int(A_/5))); loose(s, 'barrel', min(6, int(A_/7))); loose(s, 'sack', 2)
    elif t == 'windlass': [s.at('winch', x, y, 0) for x in (s.x0+3, s.x0+9) for y in (-3, 3)]; loose(s, 'barrel', 3)
    elif t.startswith('boiler_room'):
        n = int(t[-1]); ys = {6: (-8.4, -2.85, 2.85, 8.4)}.get(n, (-10.45, -5.6, 0, 5.6, 10.45)); b = 'boiler' if n > 1 else 'boiler1'; xb = s.cx if n > 1 else s.x0+3.2
        for y in ys: z = s.z(xb); wd = float(half(xb, z+1.2)); (abs(y)+2.5 < wd+.6) and (s.at(b, xb, y, 0, force=True, fp=(7.3 if n > 1 else 4.3, 4.85)), [put('uptake', xb+e, y, z+4.4) for e in ((-2.5, 2.5) if n > 1 else (2.0,))])
        for sg, xw in ((-1, s.x0), (1, s.x1)):                         # stokehold plates at each end: coal, tools, men's barrows
            xa, xc = sorted((xw, xb+sg*(3.9 if n > 1 else 2.6)))
            if xc-xa < 2: continue
            for y in ys: s.at('coalpile_s', xw-sg*1.0, y+(1.2 if y <= 0 else -1.2), 0 if sg < 0 else 180); [s.at('shovel', q.uniform(xa+.6, xc-.6), y+q.uniform(-1.6, 1.6), 90*q.integers(4), jitter=30) for _ in range(2)]
            coal_floor(s, xa+.3, xc-.3, s.y0+1.5, s.y1-1.5, 34); [s.at('barrow', q.uniform(xa+1, xc-1), q.uniform(-8, 8), 90, jitter=15) for _ in range(2)]; s.at('bucket', (xa+xc)/2, 6, 0)
    elif t == 'reciprocating_engine_room': [s.at('engine', s.cx, y, 0, force=True) for y in (-5.6, 5.6)]; [w('pump', k) for k in 'PSPS']; loose(s, 'bucket', 2)
    elif t == 'turbine_room': s.at('turbine', s.cx+.4, 0, 0, force=True); [w('pump', k) for k in 'PSPSAA']; [put('shaft', s.cx, y, s.z(s.cx)) for y in (-8.6, 8.6)] if 0 else None
    elif t == 'electric_engine_room': [s.at('dynamo', s.cx+dx, y, 0) for dx in (-5, 2.2) for y in (-2.9, 2.9)]; w('switchboard', 'FA', 'mid'); [w('pump', k) for k in 'PS']
    elif t == 'shaft_tunnel': [put('shaft', s.x0+5+10*i, y, s.z(s.cx)) for i in range(max(1, int(s.L/10))) for y in ((-5.2, 0, 5.2) if s.W > 13 else (0,))]
    elif t == 'steering_gear': s.at('winch', s.cx, 0, 0); s.at('winch', s.cx-3, 0, 0); loose(s, 'barrel', 2)
    elif t in ('scotland_road', 'corr'): (s.L > 6 and s.r['sty'] == 's') and [put('pipes', x, (s.y0+.2 if t == 'corr' else s.y1-.5), s.z(x)+h-.32) for x in np.arange(s.x0+1.6, s.x1-1.5, 3.0)]
    elif t == 'private_promenade': [s.wall(n, 'AF') for n in ('sofa',)]; s.grid('wicker', 3.5, 9, m=.5); s.grid('table_wicker', 3.9, 9, m=.5)
    elif t == 'promenade2' and s.W > 3: [w('bench', k, 'mid') for k in 'PSPS']
    elif t == 'deck' and s.r['deck'] == 'A' and s.L > 8: [s.at('deckchair', x, y, 270 if s.cy > 0 else 90, jitter=3) for x in np.arange(s.x0+.6, s.x1-.5, .85) for y in ((s.y0+1.1) if s.cy > 0 else (s.y1-1.1),) if abs(s.cy) > 5 and int(x*1.2) % 5]
    elif t == 'deck' and s.r['deck'] == 'BOAT' and s.L > 6: [w('bench', 'P' if s.cy > 0 else 'S', 'mid') for _ in range(2) if abs(s.cy) > 5]
PI2 = np.pi/2; GONE = collections.Counter()
BOATS = [(1, 212, 1, 'cutter'), (3, 243, 1, 'boat'), (5, 278, 1, 'boat'), (7, 313, 1, 'boat'), (9, 512, 1, 'boat'), (11, 547, 1, 'boat'), (13, 582, 1, 'boat'), (15, 617, 1, 'boat'), (2, 212, -1, 'cutter'), (4, 243, -1, 'boat'), (6, 278, -1, 'boat'), (8, 313, -1, 'boat'), (10, 512, -1, 'boat'), (12, 547, -1, 'boat'), (14, 582, -1, 'boat'), (16, 617, -1, 'boat')]
LAUNCH = {7: 60, 5: 63, 3: 75, 8: 80, 1: 85, 6: 90, 16: 100, 14: 105, 12: 110, 9: 110, 11: 115, 13: 120, 15: 121, 2: 125, 10: 130, 4: 130}   # minutes after the impact (Wormstedt, Fitch, Behe: approx. local time 0:40-1:50)
def outside(lamps):
    zb = lambda x: Z['BOAT']+float(G_sheer(x)); X = []; rf = 2.62; boats = []
    for f, h in ((245, rf), (366, rf), (490, rf), (611, 1.0)): put('funnel', ft(f), 0, zb(ft(f))+h)
    for no, f, sg, kind in BOATS:
        l = 7.7 if kind == 'cutter' else 9.14; x = ft(f); y = sg*12.45; boats.append(dict(no=no, x=r3(x), y=r3(y), z=r3(zb(x)+.35), side=sg, t=LAUNCH[no], mesh=kind)); [put('davit', x+s*(l/2-.6), sg*12.2, zb(x), 0 if sg > 0 else 180) for s in (-1, 1)]
    for sg in (-1, 1): put('collapsible', ft(228), sg*4.4, zb(ft(228))+rf+.05, 0)
    for a, b, h in ((232, 5.2, rf), (258, 5.2, rf), (352, 7.4, 0), (380, 7.4, 0), (478, 6.0, 0), (502, 6.0, 0), (395, 5, 1), (470, 5, 1), (420, 9, 1), (450, 9, 1), (530, 7, 1), (555, 7, 1), (590, 6, 1), (635, 6, 1), (655, 5, 0)):
        for sg in (-1, 1): put('cowl_big' if h == 0 else 'cowl', ft(a), sg*b, zb(ft(a))+h, 0 if (a//2) % 2 else 180)
    for f, l in ((405, 1), (432, 1), (458, 1), (535, 1), (590, 1), (628, 1)): put('skylight', ft(f), 0, zb(ft(f))+l)
    for f, y in ((372, 4), (350, -4), (500, 8.5), (508, -8.5)): put('ventbox', ft(f), y, zb(ft(f))+(rf if f < 400 else 0))
    put('dome', ft(318), 0, zb(ft(318))+rf+.02); put('dome_aft', ft(556.5), 0, zb(ft(556.5))+1.02); put('bridge', ft(185), 0, zb(ft(185)))
    # clock and cherub of the forward grand staircase, on the landing between A and boat deck
    x = ft(308); za, zq = Z['A']+float(G_sheer(x)), zb(x); zm = (za+zq)/2; put('clock', x-.12, 0, zm+.02, 180); put('cherub', 29.70-.1, 0, za)
    cz = lambda d, x: Z[d]+float(G_sheer(x)); fx = ft(120); put('foremast', fx, 0, cz('B', fx)); mx = ft(690); put('mainmast', mx, 0, zb(mx)-3)
    zf_, zm_ = cz('B', fx)+41, zb(mx)-3+38; mid = (fx-6+mx-6)/2; put('aerial', mid, 0, (zf_+zm_)/2, 0, float(np.degrees(np.arctan2(zf_-zm_, fx-mx))))
    for x, y in ((ft(16), 0),): put('anchor', x, y, cz('B', x)); put('crane', x-6, 0, cz('B', x-6), 0)
    for x, y in ((ft(44), -2.2), (ft(44), 2.2), (ft(56), -3.4), (ft(56), 3.4), (ft(850), -3), (ft(850), 3), (ft(835), -4), (ft(835), 4)): put('capstan', x, y, cz('B', x))
    for f in (30, 70, 100, 790, 820, 845):
        for sg in (-1, 1): x = ft(f); y = sg*max(1.2, float(half(x, cz('B', x)))-1.1); put('bollard', x, y, cz('B', x), 0)
    for sg in (-1, 1): put('chain', ft(32), sg*1.6, cz('B', ft(32)), sg*-6)
    put('breakwater', ft(66), 0, cz('B', ft(66)))
    for f, y in ((138, 3.2), (138, -3.2), (744, 7.6), (744, -7.6), (766, 7.6), (766, -7.6)): put('crane', ft(f), y, cz('C', ft(f)), 180 if f in (138, 766) else 0)
    for f, y in ((82, 3), (82, -3), (112, 3), (112, -3)): put('winch', ft(f), y, cz('B', ft(f)))
    for f, y in ((92, 5), (92, -5), (782, 7), (782, -7), (820, 6), (820, -6)): put('cowl', ft(f), y, cz('B', ft(f)), 0)
    for f, y in ((780, 3), (800, 3), (780, -3), (800, -3), (825, 0), (835, 1.5)): put('bench', ft(f), y, cz('B', ft(f)), 90)
    put('docking_bridge', ft(828), 0, cz('B', ft(828))); put('flagstaff', ft(878), 0, cz('B', ft(878))); put('flagstaff', ft(4), 0, cz('B', ft(4)))
    for sg, n in ((-1, 'prop_wing_p'), (1, 'prop_wing_s')): put('bossing', -119.5, sg*5.7, 3.9); put(n, -120.6, sg*5.7, 3.9)
    put('prop_center', -123.2, 0, 3.6); put('rudder', -126.2, 0, .5)
    X += [[r3(fx-24*.155+.9), 0, r3(cz('B', fx)+24.2), 900, 60]]
    return boats, X
def build(R, S, L, ends={}):
    AT.clear(); dd = collections.defaultdict(list); sd = collections.defaultdict(list)
    for e in D['doors']: dd[e['a']].append(e); dd[e['b']].append(e)
    od = list(Z); od.sort(key=lambda d: Z[d])
    for t in D['stairs']:
        for r in R:                                                    # shafts also take room on the decks they only pass
            if od.index(t['lo']) <= od.index(r['deck']) <= od.index(t['hi']) and r['x0'] < t['x1'] and r['x1'] > t['x0'] and r['y0'] < t['y1'] and r['y1'] > t['y0']: sd[r['id']].append(t)
    for r in R:
        if r['type'] in ('casing', 'roof', 'hatch', 'machinery_void', 'firemens_tunnel', 'well_deck'): continue
        lad = [l for l in S['ladders'] if r['x0']-.3 <= l['x'] <= r['x1']+.3 and r['y0']-.3 <= l['y'] <= r['y1']+.3 and l['z0']-.8 <= r['z'] <= l['z1']+.8]; s = Room(r, dd[r['id']], [t for t in sd[r['id']]], lad, ends.get(r['id'], ()))
        if s.L > .8 and s.W > .8: furnish(s); GONE[r['type']] += (s.ensure_paths(s.tg) if len(s.tg) > 0 and not r['type'].startswith(('boiler', 'recip', 'turb')) else 0)
    print('removed for free passage:', sum(GONE.values()), {k: v for k, v in GONE.most_common(8) if v}); boats, extra = outside(L)
    from bisect import bisect
    for l in L:                                                        # visible fitting for every lamp
        x, y, z, lum, rad = l[:5]; kind = 'lamp_bulkhead'; best = None
        for r in R:
            if r['x0'] <= x <= r['x1'] and r['y0'] <= y <= r['y1'] and r['z']+.5 < z < r['z']+max(r['h'], 2)+1 and (best is None or r['z'] > best['z']): best = r
        if best is None: continue
        big = best['type'] in ('dining1', 'lounge', 'grand_stair', 'aft_grand_stair', 'reception', 'restaurant', 'smoking_room', 'reading_room'); kind = 'lamp_crystal' if big else 'lamp_bowl' if best['sty'] in 'pn' else 'lamp_bulkhead'; ceil = best['z']-float(G_sheer((best['x0']+best['x1'])/2))+float(G_sheer(x))+best['h']; l[2] = r3((ceil if best['h'] < 6 else z)-.24); put(kind, x, y, ceil if best['h'] < 6 else z+.05)
    P = {n: dict(mass=LIB[n][1], vol=LIB[n][2], coll=bool(LIB[n][4]), at=a) for n, a in sorted(AT.items())}
    for i in range(1, 7):                                              # glow of the open ash pits
        r = next(r for r in R if r['type'] == f'boiler_room_{i}')
        for t in [a for a in AT['boiler' if i > 1 else 'boiler1'] if r['x0'] < a[0] < r['x1']]:
            for sg in ((-1, 1) if i > 1 else (1,)): extra.append([r3(t[0]+sg*(3.75 if i > 1 else 2.3)), t[1], r3(t[2]+1.5), 260, 6, 1])
    return P, extra, boats
