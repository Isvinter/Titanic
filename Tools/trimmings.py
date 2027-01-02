"""Fifth set of fittings (passages, service, topgear, pipework): what makes the plain parts of the ship look lived in and worked in. Called by furnish.py once a room holds its furniture.
trim(s): one room; doors(R): numbers, louvres, switches and mats at the doors; decks(f, cz, ...): the open decks."""
import numpy as np
import furnish as f
from passages import RAILS, RUN
CAB = {'cab1', 'cab2', 'cab3', 'suite', 'captain', 'officer', 'engineer', 'bath'}; PASS = {'corr', 'scotland_road'}; BULKY = {'hamper', 'bedroll', 'bedroll2', 'bedroll3', 'bedroll4', 'kitbag', 'kitbag2', 'singer', 'hand_truck', 'hand_truck2', 'bottle_crate', 'bottle_crate2', 'veg_tub', 'veg_tub2', 'hall_chair', 'torchere', 'sweeper'}      # stand in the way even in big rooms
f.VAR.update(bedroll=('bedroll', 'bedroll2', 'bedroll3', 'bedroll4'), kitbag=('kitbag', 'kitbag2'), bottle_crate=('bottle_crate', 'bottle_crate2'), falls_coil=('falls_coil', 'falls_coil2')); f.BASE.update({v: k for k in ('bedroll', 'kitbag', 'bottle_crate') for v in f.VAR[k]})
slope = lambda x: float(f.G_sheer(x+.5)-f.G_sheer(x-.5))
def lie(n, x, y, z, yaw):                                              # put something long so that it follows the sheer
    k, a = slope(x), np.radians(yaw); return f.put(n, x, y, z, yaw, float(np.degrees(np.arctan(k*np.cos(a)))) if abs(k) > .0015 else 0, float(np.degrees(np.arctan(k*np.sin(a)))) if abs(k) > .0015 else 0)
def lamps_x(s):                                                        # where gen_level.lamps hangs the lamps along a passage
    L = s.r['x1']-s.r['x0']; n = max(1, round(L/(3.2 if s.r['sty'] == 'p' else 4.2))); return [s.r['x0']+(i+.5)*L/n for i in range(n)]
def rails(s, kind='rail', z=.90, walls='PS', least=.5):                # handrails on all free stretches of the long walls
    for k in walls:
        if s.r['hull'+k] or k in s.r.get('glass', ''): continue
        at, lo, hi = s.side(k); at += -.02 if k == 'P' else .02; cut = [(x-hw+.02, x+hw-.02) for ax, x, y, hw, kd in s.dw if ax == 'y' and abs(y-at) < .35]
        near = lambda b: b[1] < at+.16 and b[3] > at-.16
        cut += [(b[0]-.04, b[2]+.04) for b in s.hung if near(b) and b[4] < z+.16 and b[5] > z-.14]+[(b[0]-.03, b[2]+.03) for n, _, b, _ in s.log if near(b) and f.shape(n)[2] > z-.1]+[(b[0]-.04, b[2]+.04) for b in s.solid if near(b)]+[(x-.15, x+.15) for x in s.arches]
        c = lo+.10
        for a, b in sorted(cut)+[(hi-.10, hi)]:
            L = a-.05-c
            if L >= least:
                n = int(np.ceil(L/RAILS[-1]-1e-6)); l = max((q for q in RAILS if q <= (L-(n-1)*.05)/n+1e-6), default=None)
                if l:
                    for i in range(n): x = (c+a-.05)/2+(i-(n-1)/2)*(l+.05); lie(f'{kind}_{round(l*10):02d}', x, at, s.z(x)+z, 90 if k == 'P' else 270); s.hung.append((x-l/2, min(at, at+(.12 if k == 'P' else -.12)), x+l/2, max(at, at+(.12 if k == 'P' else -.12)), z-.12, z+.05))
            c = max(c, b+.05)
def passage(s):
    r, q = s.r, s.q; L, W = r['x1']-r['x0'], r['y1']-r['y0']; h = r['h']; white = r['sty'] in 'pn'; p = (r['id']*.618034) % 1
    if L < W: return
    if white and W > 1.1:
        w_, h_ = round((W-.08)*100), round(h*100); X = lamps_x(s); mid = [(a+b)/2 for a, b in zip(X, X[1:])]; clear = lambda x, e: all(abs(x-dx) > hw+e for ax, dx, dy, hw, kd in s.dw if ax == 'y') and not any(b[0]-.12 < x < b[2]+.12 for b in s.hung) and not any(b[0]-.1 < x < b[2]+.1 for b in s.solid)
        for i, m in enumerate(mid):
            big = (i+r['id']) % 3 == 1 and f'arch_{w_}_{h_}' in f.LIB; x = next((m+d for d in (0, .15, -.15, .3, -.3, .45, -.45, .6, -.6, .75, -.75) if clear(m+d, .02 if big else -.05)), None)
            if x is None: big = False; x = next((m+d for d in (0, .2, -.2, .4, -.4, .6, -.6) if h > 2.4 and clear(m+d, -.05)), None)
            if x is None or (not big and (h < 2.4 or f'beam_{w_}' not in f.LIB)): continue
            if big: f.put(f'arch_{w_}_{h_}', x, (r['y0']+r['y1'])/2, s.z(x)); s.arches.append(x); [s.hung.append((x-.12, y-.13, x+.12, y+.13, 0, h)) for y in (r['y0'], r['y1'])]
            else: f.put(f'beam_{w_}', x, (r['y0']+r['y1'])/2, s.z(x)+h)
        if r['deck'] != 'B' or r['sty'] == 'n':                        # carpet runner, its lengths joined; shut in by brass bars at the ends
            n = int((L-.5)/RUN); k = {'A': 'green', 'C': 'red', 'D': 'blue', 'E': 'red', 'F': 'green', 'G': 'blue', 'BOAT': 'blue'}.get(r['deck'], 'red'); k = 'green' if r['sty'] == 'n' and r['deck'] == 'E' else k; y = (r['y0']+r['y1'])/2; cx = (r['x0']+r['x1'])/2
            if n: [lie('runner_'+k, cx+(i-(n-1)/2)*RUN, y, s.z(cx+(i-(n-1)/2)*RUN)+.002, 0) for i in range(n)]; [lie('runner_end', cx+e*n*RUN/2, y, s.z(cx+e*n*RUN/2)+.002, 0) for e in (-1, 1)]
        long = 'PS' if r['id'] % 2 else 'SP'; L > 9 and h > 2.4 and s.hang('call_board', long, 1.36, 'any'); [s.hang('fire_alarm', long[i % 2], 1.42, s.x0+(i+.5)*s.L/max(1, int(L/14))) for i in range(max(1, int(L/14)))]
        # what stands outside the doors at night: boots to be cleaned, cans of hot water, trays, a sweeper forgotten
        D_ = [(x, y, hw) for ax, x, y, hw, kd in s.dw if ax == 'y' and kd != 'open']; q.shuffle(D_)
        for i, (x, y, hw) in enumerate(D_):
            n = (('boots', 'water_can', 'boots', 'tea_tray', 'newspaper', 'boots', 'hatbox', 'boots') if r['sty'] == 'p' else ('boots', 'water_can', 'boots', 'boots', 'suitcase'))[i % (8 if r['sty'] == 'p' else 5)]
            if q.random() < .42: k = 'P' if y < s.cy else 'S'; e = 1 if q.random() < .5 else -1; s.near(n, x+e*(hw+.22), y, k, gap=.03)
        L > 10 and p < .45 and s.near('sweeper', s.x0+s.L*q.uniform(.2, .8), s.y0, 'P' if p < .2 else 'S'); W > 1.3 and L > 7 and [s.near('hall_chair', s.x0+s.L*u, s.cy, k) for u, k in ((.25, 'P'), (.75, 'S'))]
        (W > 1.3 or p > .6) and L > 7 and r['sty'] == 'p' and s.near('torchere', s.x0+.5, s.cy, 'PS') and s.on('flowers'); rails(s)
    else:
        H = round(h*100); n = max(1, int(L/5)); wide = W > 1.8; K = ['junction', 'valve_wall', f'drop1_{H}', 'notice_board' if wide else 'rope_hank', 'junction2', f'trunk_{H}' if wide else 'gong', 'valve_wall2', 'rope_hank2', f'drop2_{H}', 'cleaning_rack', 'tally_board' if wide else 'junction', 'gong']; q.shuffle(K)
        Zh = dict(junction=h-.97, junction2=h-.97, notice_board=1.05, rope_hank=1.72, rope_hank2=1.72, gong=min(1.70, h-.60), cleaning_rack=1.55, tally_board=1.15)
        for i in range(n*(2 if wide else 1)): k = K[i % len(K)]; k in f.LIB and s.hang(k, 'PS'[(i+r['id']) % 2], Zh.get(k, 0), s.x0+(i+.5)*s.L/(n*(2 if wide else 1)))
        if wide and L > 6:
            G = ['hand_truck', 'bottle_crate', 'laundry', 'veg_tub', 'hand_truck2', 'bottle_crate2', 'veg_tub2', 'kitbag', 'sack', 'crate', 'milk_churn', 'hamper', 'tea_chest', 'mailbag']; q.shuffle(G)
            for i in range(int(L/2.6)): s.near(G[i % len(G)], s.x0+q.uniform(.06, .94)*s.L, s.cy, 'PS'[i % 2], gap=.05)
            rails(s, 'pipe_rail', 1.0, 'PS', .9)
def ceiling_duct(s, k=1):                                              # sheet-iron ducts under the beams, near the walls
    h = s.r['h']
    if h < 2.3 or s.r.get('open'): return
    for w, sg in (('P', 1), ('S', -1))[:k]:
        at, lo, hi = s.side(w); y = at+sg*(.42 if not s.r['hull'+w] else .75); n = int((hi-lo-.6)/2); c = (lo+hi)/2
        if n < 1: continue
        X = [c+(i-(n-1)/2)*2 for i in range(n)]; X = [x for x in X if not any(b[0]-1 < x < b[2]+1 and b[1]-.3 < y < b[3]+.3 for b in s.solid) and not any(abs(x-l['x']) < 1.4 and abs(y-l['y']) < 1 for l in s.lad)]
        for x in X: lie('duct', x, y, s.z(x)+h-.13, 90)
        for x in X: [f.put('duct_end', x+e, y, s.z(x+e)+h-.13, 270 if e > 0 else 90) for e in (-1., 1.) if x+2*np.sign(e) not in X and not any(abs(x+2*np.sign(e)-o) < .1 for o in X)]
def trim(s):
    t, h, A_, L, W = s.r['type'], s.r['h'], s.L*s.W, s.L, s.W; s.arches = []; s.q = q = np.random.default_rng(s.r['id']*17+11); P = q.random; H = round(h*100); drop = lambda i: f'drop{i}_{H}' if f'drop{i}_{H}' in f.LIB else None; some = lambda n, k: [f.near_wall(s, m) for m in n for _ in range(k)]
    if s.r['out']: return
    if t in PASS: return passage(s)
    any_ = lambda n, z, walls='AFPS', p=1.: P() < p and n and s.hang(n, q.permutation(list(walls)), z, 'any')
    if t in ('cab1', 'suite', 'captain'):
        bed = next((e for e in s.log if e[0].startswith(('bed_', 'berth_box'))), None)
        if bed: x, y = bed[1][:2]; any(s.hang('reading_lamp', k, 1.36, u, tol=.9) for k, u in sorted((('P', x), ('S', x), ('A', y), ('F', y)), key=lambda k: abs(s.side(k[0])[0]-(y if k[0] in 'PS' else x)))[:2])
        any_('bell_push', 1.15); any_('register', .17); A_ > 7 and f.put('vent_rose', s.cx+min(.9, L*.28), s.cy, s.z(s.cx+min(.9, L*.28))+h-.002); A_ > 13 and P() < .35 and s.near('torchere', s.cx, s.cy, far=True, spread=2) and s.on('fern' if P() < .3 else 'flowers'); any_('wall_shelf', 1.30, p=.35)
    elif t in ('cab2', 'engineer', 'officer'): any_('bell_push', 1.15, p=.8 if t == 'cab2' else 1); any_('wall_shelf', 1.30, p=.75); any_('luggage_net', 1.86, p=.55); any_('wall_pocket', 1.62, p=.4); f.put('vent_rose', s.cx+min(.8, L*.28), s.cy, s.z(s.cx+min(.8, L*.28))+h-.002); any_('reading_lamp', 1.36, p=.3)
    elif t in ('cab3', 'berths3'): any_('sprig', 1.45, p=.4); any_('wall_pocket', 1.60, p=.45); any_('wall_shelf2', 1.28, p=.35); any_(drop(1 if P() < .5 else 2), 0, p=.45); any_('junction', h-.97, p=.3); [s.near(n, s.cx, s.cy, spread=3) for n, p in (('bedroll', .22), ('hamper', .14), ('kitbag', .2), ('birdcage', .05), ('singer', .05)) if P() < p*(1 if t == 'cab3' else 4)]
    elif t in ('crew', 'crew_dorm', 'crew_mess', 'engineers_mess'): any_('mug_row', 1.30, p=.5 if t[:5] != 'crew_' or t == 'crew_dorm' else 1); any_('tally_board', 1.2, p=.4); any_(drop(1), 0); any_(drop(2), 0, p=.6); any_('junction2', h-.97); any_('wall_pocket', 1.6, p=.6); any_('gong', min(1.7, h-.6), p=.5); any_('rope_hank', 1.72, p=.4); any_(f'trunk_{H}', 0, p=.6) if f'trunk_{H}' in f.LIB else 0; some(('kitbag',), 1+int(A_ > 25)*2); P() < .6 and s.wall('shoe_rack', 'PSAF', 'any'); A_ > 30 and ceiling_duct(s)
    elif t in ('hall3', 'open_space3', 'general3', 'smoke3', 'dining3', 'spiral_hall'):
        big = A_ > 90; [any_('notice_board', 1.05) for _ in range(1+big)]; any_('belt_rack', h-1.0) if h > 2.4 and A_ > 40 else 0; ceiling_duct(s, 2 if big else 1); [any_(n, z) for n, z in ((drop(1), 0), ('valve_wall', 0), ('junction2', h-.97), ('gong', min(1.7, h-.6)), ('fire_alarm', 1.42), (drop(2), 0), (f'trunk_{H}' if f'trunk_{H}' in f.LIB else None, 0), ('register', .17))[:8 if A_ > 40 else 4]]
        if t in ('hall3', 'open_space3', 'spiral_hall') and A_ > 30:    # emigrants waiting with all they own
            for i in range(int(min(9, A_/22))): s.near(('hamper', 'bedroll', 'kitbag', 'hamper', 'trunk', 'bedroll', 'sack', 'kitbag', 'singer')[i], s.x0+P()*L, s.y0+P()*W, spread=1.5, pad=.35)
            for _ in range(6+big*12):                                    # a family's heap of luggage out in the room, by a bench or a pillar
                x, y = s.x0+1+P()*(L-2), s.y0+1+P()*(W-2); s.free((x-1.1, y-1.2, x+1.1, y+1.2)) and [s.at(n, x+a, y+b, 90*q.integers(4), jitter=16) for n, a, b in (('hamper', 0, 0), ('bedroll', .62, .1), ('suitcase', -.55, .25), ('kitbag', .2, .72), ('carpetbag', -.3, -.6), ('birdcage', .55, -.55))[:3+q.integers(4)]]
            [s.near(n, s.x0+P()*L, s.y0+P()*W, spread=1.5, pad=.2) for n in ('birdcage', 'singer') if P() < .6]
        t == 'dining3' and some(('bottle_crate', 'hall_chair'), 1)
    elif t in ('lav', 'bath', 'hall_baths', 'swimming_bath', 'turkish_shampoo', 'linen'): [any_(n, z, p=p) for n, z, p in ((drop(1), 0, .9), (drop(2), 0, .6), ('valve_wall2', 0, .5 if t != 'linen' else 0))]; t != 'linen' and [f.put('floor_drain', x, y, s.z(x)+.002) for x, y in ((s.cx+L*.2, s.cy),) if A_ > 5]; t == 'bath' and (any_('bell_push', 1.15), any_('wall_shelf', 1.3, p=.6)); t == 'lav' and any_('cleaning_rack', 1.55, p=.35)
    elif t in ('galley', 'galley3', 'crew_galley', 'pantry', 'pantry2'): [any_(n, z) for n, z in ((drop(1), 0), ('valve_wall', 0), ('junction', h-.97), ('cleaning_rack', 1.55), ('notice_board2' if A_ > 200 else None, 1.05), ('call_board' if 'pantry' in t else None, 1.36))]; A_ > 100 and ceiling_duct(s, 2); some(('bottle_crate', 'veg_tub', 'veg_tub2') if 'galley' in t else ('bottle_crate', 'bottle_crate2', 'hamper'), 1+int(A_ > 150)*2); [f.put('floor_drain', x, s.cy+(1.2 if i % 2 else -1.2), s.z(x)+.002) for i, x in enumerate(np.arange(s.x0+2, s.x1-1, 4.5)) if s.free((x-.1, s.cy-1.3, x+.1, s.cy+1.3))]
    elif t in ('store', 'cold_store', 'baggage', 'cargo', 'cold_cargo', 'mail_room', 'post_office', 'windlass', 'engine_stores', 'workshop', 'steering_gear'):
        [any_(n, z, p=p) for n, z, p in ((drop(2), 0, .8), ('junction', h-.97, .9), ('valve_wall', 0, .5 if t != 'post_office' else 0), ('rope_hank', 1.72, .7), ('rope_hank2', 1.72, .5), ('tally_board', 1.15, .4), ('gong', min(1.7, h-.6), .5))]; G = dict(store=('bottle_crate', 'bottle_crate2', 'veg_tub', 'hand_truck2'), cold_store=('bottle_crate', 'bottle_crate2', 'veg_tub2'), baggage=('hamper', 'hand_truck', 'bedroll', 'kitbag', 'hamper'), mail_room=('hand_truck2',), post_office=('hand_truck2', 'hamper'), cargo=('hand_truck', 'hand_truck2', 'hamper')).get(t, ()); some(G, 1+int(A_ > 60)); t in ('baggage', 'cargo') and [f.loose(s, n, 2) for n in ('hamper', 'kitbag', 'bedroll')]
        t in ('cargo', 'cold_cargo', 'store') and A_ > 30 and s.at('manhole', s.cx, s.cy, 0)
    elif t in ('purser', 'enquiry', 'office', 'officers_smoke', 'surgery', 'hospital', 'barber', 'maids_saloon', 'marconi', 'chart_room', 'navigating_room', 'cloakroom', 'squash_gallery'): any_('bell_push', 1.15); any_('register', .17); f.put('vent_rose', s.cx+min(.9, L*.28), s.cy, s.z(s.cx+min(.9, L*.28))+h-.002); t in ('cloakroom', 'squash_gallery', 'maids_saloon') and any_('fire_alarm', 1.42)
    elif t in ('hall2', 'grand_stair', 'aft_grand_stair', 'restaurant_reception', 'smoke2', 'library2', 'dining2', 'reading_room', 'lounge', 'smoking_room', 'reception', 'restaurant', 'dining1'):
        [any_('register', .17) for _ in range(2 if A_ < 150 else 4)]; any_('bell_push', 1.15); t in ('hall2', 'grand_stair', 'aft_grand_stair') and (any_('fire_alarm', 1.42, p=.7), t == 'hall2' and (any_('call_board', 1.36, p=.6) if h > 2.4 else 0, [s.near(n, s.x0+P()*L, s.y0+P()*W, spread=2) for n in ('hall_chair', 'hall_chair', 'torchere', 'suitcase', 'hamper')[:2+2*(A_ > 60)]]))
        [s.wall('torchere', k, 'any', pad=.05) and s.on('fern' if P() < .4 else 'flowers') for k in q.permutation(list('PSAF'))[:2]] if t in ('restaurant_reception', 'library2', 'reading_room', 'reception', 'grand_stair', 'aft_grand_stair') else 0
    elif t.startswith('boiler_room'):
        for k in 'AF': [s.hang('wall_bank', k, 0, u, tol=2.5) for u in (s.cy-7, s.cy+7)]; s.hang('valve_wall', k, 0, 'any'); s.hang('junction2', k, 1.35, 'any')
        [f.loose(s, n, c) for n, c in (('hose_coil', 2), ('hose_coil2', 1), ('clinker', 3), ('clinker2', 2), ('firebricks', 1), ('plate_stack', 1), ('drip_tray', 1), ('bucket', 2))]
        for x in (s.x0+.95, s.x1-.95): [f.put('main_run', x, s.cy+y, s.z(x)+5.6, 0) for y in np.arange(-5, 5.1, 2)]; f.put('main_valve', x, s.cy+(4 if x < s.cx else -4), s.z(x)+5.6, 0)
    elif t in ('reciprocating_engine_room', 'turbine_room', 'electric_engine_room'):
        for k in 'AF': [s.hang('wall_bank', k, 0, u, tol=2) for u in np.arange((s.y0+s.y1)/2-8, 8.1, 4)]; s.hang('valve_wall2', k, 0, 'any'); s.hang('junction2', k, 1.35, 'any'); s.hang('notice_board2', k, 1.05, 'any')
        zc = min(h, 5.2)
        for k, x, yaw in (('A', s.x0, 0), ('F', s.x1, 180)):           # gallery along the bulkheads, steam mains beneath the deckhead
            e = 1 if yaw == 0 else -1; h > 4.5 and [f.put('grating_bay', x-.02*e, y, s.z(x)+2.75, yaw) for y in np.arange(-int(s.W/4)*2+1, int(s.W/4)*2, 2) if not any(abs(x-l['x']) < 1.6 and abs(y-l['y']) < 1.4 for l in s.lad) and not any(b[0]-.2 < x+e*.5 < b[2]+.2 and b[1]-1 < y < b[3]+1 for b in s.solid)]; [f.put('main_run', x+e*1.9, y, s.z(x)+zc, yaw) for y in np.arange(-int(s.W/4)*2+1, int(s.W/4)*2, 2)]; f.put('main_valve', x+e*1.9, 2*e, s.z(x)+zc, yaw)
        big = max((b for n, _, b, _ in s.log if n in ('turbine', 'engine')), key=lambda b: (b[2]-b[0])*(b[3]-b[1]), default=None)
        for n, _, b, _ in list(s.log):                                 # polished rails along the machines
            if n in ('turbine', 'engine', 'dynamo'):
                for y, e in ((b[1]-.22, -1), (b[3]+.22, 1)): m = int((b[2]-b[0]-.2)/2); [s.at('guard_rail', (b[0]+b[2])/2+(i-(m-1)/2)*2, y, 90) for i in range(m)]
        t == 'turbine_room' and [s.wall('heater_tank', k, 'any', pad=.05) for k in 'PSPS']; t == 'reciprocating_engine_room' and [s.wall('heater_tank', k, 'any', pad=.05) for k in 'PS']; [f.loose(s, n, c) for n, c in (('drip_tray', 3), ('hose_coil', 1), ('plate_stack', 1))]
def numbers(R):
    """Numbers of the cabins: by deck and class from forward aft, even ones to port, odd ones to starboard; the first class with the letter of its deck."""
    N = {}
    for d in {r['deck'] for r in R}:
        for cls, T in ((1, ('cab1', 'suite')), (2, ('cab2',)), (3, ('cab3',))):
            for sg, c in ((-1, 2), (1, 1)):
                for r in sorted((r for r in R if r['deck'] == d and r['type'] in T and ((r['y0']+r['y1'])/2 > 0) == (sg > 0)), key=lambda r: -(r['x0']+r['x1'])): N[r['id']] = (d if cls == 1 and d in 'ABCDE' else '')+str(c+(0 if cls < 3 else 100)); c += 2
    return N
def doors(R):
    by = {r['id']: r for r in R}; N = numbers(R); seen = set(); cnt = 0
    for e in f.D['doors']:
        if e['kind'] in ('open', 'wtd'): continue
        a, b = by[e['a']], by[e['b']]
        for r, q in ((a, b), (b, a)):                                  # room r, seen from q
            s_ = (1 if (q['x0']+q['x1'])/2 > e['x'] else -1) if e['axis'] == 'x' else (1 if (q['y0']+q['y1'])/2 > e['y'] else -1); yaw = {('x', 1): 0, ('x', -1): 180, ('y', 1): 90, ('y', -1): 270}[e['axis'], s_]; u = np.radians(yaw); z = q['z']-float(f.G_sheer((q['x0']+q['x1'])/2))+float(f.G_sheer(e['x']))
            def at(n, off, zz, side=0.): f.put(n, e['x']+off*np.cos(u)-side*np.sin(u), e['y']+off*np.sin(u)+side*np.cos(u), z+zz, yaw)
            if r['type'] in CAB and not q['out'] and (q['type'] in PASS or q['type'].startswith('hall') or 'stair' in q['type']):
                if r['id'] in N and r['id'] not in seen:
                    t = N[r['id']]; seen.add(r['id']); at('num_plate', .0625, 2.096); cnt += 1; w = .0205 if len(t) > 3 else .0225; [at('no_'+c, .0625, 2.096, -(i-(len(t)-1)/2)*w) for i, c in enumerate(t)]
                if q['sty'] in 'pn' and q['h'] > 2.41 and r['type'] in ('cab1', 'cab2', 'cab3', 'suite'): at('transom2' if r['type'] == 'suite' or r['type'] == 'cab1' and r['deck'] in 'BC' else 'transom', .041, 2.150)
            if q['out'] and not r['out'] and r['type'] in ('grand_stair', 'hall2', 'aft_grand_stair', 'smoke3', 'general3', 'hall3', 'gymnasium'):      # mat inside the doors to the open decks
                x, y = e['x']-np.cos(u)*.55, e['y']-np.sin(u)*.55; f.FLOOR.append(f.put(('door_mat', 'door_mat2', 'door_mat3')[cnt % 3], x, y, z+.003, yaw))
    print('numbered cabins:', cnt, 'of', len(N))
def switches(s):                                                       # by every door of a lighted room, on the side away from the hinge if there is room
    if s.r['out'] or s.r['type'] in ('firemens_tunnel', 'shaft_tunnel'): return
    for ax, x, y, hw, kd in s.dw[:2 if s.r['type'] not in PASS else 1]:
        if kd in ('open', 'wtd'): continue
        k = min(('AF' if ax == 'x' else 'PS'), key=lambda k: abs(s.side(k)[0]-(x if ax == 'x' else y))); u = y if ax == 'x' else x; any(s.hang('switch2' if s.L*s.W > 40 else 'switch', k, 1.32, u+e*(hw+.10), tol=.22) for e in (1, -1))
def decks(cz, edge, gear, busy, boats):
    """Gear of the open decks. gear() refuses what would stand in the way of doors, steps or other things."""
    ft = f.ft; tries = lambda n, d, x, y, yaw=0, X=(0, .8, -.8, 1.6, -1.6, 2.4, -2.4), Y=(0,), **k: any(gear(n, d, x+a, y+b, yaw, **k) for b in Y for a in X)
    def wall(x): return max((r['y0'] for r in f.D['rooms'] if r['deck'] == 'BOAT' and r['type'] == 'deck' and r['x0'] <= x <= r['x1'] and r['y0'] > 2), default=8.5)      # where the deckhouse stands
    def free(n, d, x, y, yaw=0, pad=.25): return gear(n, d, x, y, yaw, pad, room=False)
    for n, d, x, y, yaw in (('hatch_a', 'C', 82.0, 0, 0), ('hatch_b', 'C', 88.6, 0, 0), ('hatch_a', 'C', -100.4, 0, 0), ('hatch_c', 'B', 100.0, 0, 0), ('hatch_d', 'B', -111.2, 0, 0)):
        if not any(free(n, d, x+a, y, yaw, .1) for a in (0, .3, -.3, .6, -.6, .9, -.9, 1.3, -1.3, 1.8, -1.8)): print('no room for', n, d, x)
    for sg in (-1, 1):
        for x in (ft(262), ft(556)): tries('boat_winch', 'BOAT', x, sg*10.6, 0 if sg > 0 else 180, (0, 1, -1, 2, -2, 3, -3, 4, -4), (0, -.6, -1.2)) or print('no room for a boat winch', x, sg)
        for x in (18.0, -19.8, -71.0, -45.0): tries('sirocco', 'BOAT', x, sg*6.9, 0 if sg > 0 else 180, (0, 1, -1, 2, -2, 3, -3), (0, .7, -.7, 1.4), pad=.2)
        for i, x in enumerate((60.4, 55.0, 49.8, 44.6, 39.2, 34.0, -26.4, -31.7, -37.2, -42.5, -47.8, -53.2, -58.5, -63.8)): tries(('falls_coil', 'falls_coil2')[i % 2], 'BOAT', x, sg*10.95, 0, (0, .5, -.5, 1, -1, 1.5, -1.5), (0, -.5, -1.0), pad=.08)
        for i, x in enumerate((64.5, 42.0, 27.5, 13.5, 1.5, -9.0, -20.5, -28.5, -36.5, -49.5, -60.5, -72.0)): tries(('hydrant', 'bucket_rack', 'rugs', 'hydrant', 'bucket_rack', 'flemish', 'hydrant', 'ladder_roll', 'bucket_rack', 'rugs2', 'hydrant', 'bucket_rack')[i], 'BOAT', x, sg*(wall(x)+.30), 270 if sg < 0 else 90, (0, .6, -.6, 1.2, -1.2, 1.9, -1.9, 2.6), (0, sg*.25, sg*.5), pad=.05)
        for i, x in enumerate(np.arange(-77, 67, 4.3)): tries(('cleat', 'gooseneck', 'filler', 'prism', 'cleat', 'prism', 'flemish', 'gooseneck')[i % 8], 'BOAT', x, sg*(edge('BOAT', x)-(.55 if i % 8 in (0, 4) else .8)), 0, (0, .6, -.6, 1.2, -1.2), (0, -.5, -1.0), pad=.06)
        for i, x in enumerate(np.arange(-76, 64, 3.1)): gear('prism', 'BOAT', x, sg*(9.6+.5*(i % 2)), 0, pad=.05)
        for i, x in enumerate((62, 50, 38, 20, 6, -8, -22, -40, -55, -70)): tries(('rugs', 'deckchair_stack', 'bucket_rack', 'hydrant', 'rugs2')[i % 5], 'A', x, sg*9.1, 270 if sg < 0 else 90, (0, .7, -.7, 1.4, -1.4, 2.1), (0, sg*.3, sg*.6, sg*1.0, sg*1.6, -sg*.4), pad=.06)
        for i, x in enumerate(np.arange(-80, 70, 6.2)): tries(('filler', 'cleat', 'gooseneck')[i % 3], 'A', x, sg*13.55, 0, (0, .7, -.7), pad=.05)
        # forecastle, poop and the two wells
        for i, x in enumerate((125.5, 122.6, 116.4, 112.6, 105.6, 101.5, 96.6, 93.5, -108.6, -113.8, -117.6, -124.6, -131.2, -134.5)): tries(('gooseneck', 'cleat', 'flemish', 'gooseneck')[i % 4], 'B', x, sg*(edge('B', x)-1.0), 0, (0, .5, -.5, 1, -1), (0, -.5, -1), pad=.06)
        for n, x, y in (('fenders', 113.5, 4.6), ('hawser_reel', 114.5, 2.3), ('hydrant', 101.8, 7.6), ('bucket_rack', 97.3, 9.2), ('rope_coil', 93.3, 6.6), ('strongback', 102.0, 4.2), ('hawser_reel', -116.0, 6.2), ('fenders', -126.5, 6.4), ('hydrant', -113.6, 6.6), ('bucket_rack', -117.4, 10.0), ('ladder_roll', -109.0, 5.6), ('hawser_reel', -131.0, 3.2)): tries(n, 'B', x, sg*y, (180 if sg < 0 else 0) if n != 'bucket_rack' else 270 if sg > 0 else 90, (0, .7, -.7, 1.4, -1.4, 2.1, -2.1), (0, sg*.6, -sg*.6, sg*1.2), pad=.10)
        for n, x, y, yaw in (('winch', 83.6, 6.6, 180), ('winch', -100.5, 5.0, 0), ('spars', 82.3, 10.6, 0), ('cargo_net', 84.6, 6.4, 20), ('rope_coil', 86.0, 8.6, 0), ('gooseneck', 77.0, 11.0, 0), ('gooseneck', 86.9, 11.0, 0), ('bollard', 88.6, 10.8, 0), ('hydrant', 78.2, 10.2, 0), ('strongback', -101.9, 11.0, 0), ('gooseneck', -96.5, 11.4, 0), ('mushroom', -99.9, 10.2, 0), ('bollard', -104.8, 10.6, 0), ('rope_coil', -95.6, 9.9, 0), ('cargo_net', -100.9, 9.6, 10), ('hydrant', -99.4, 11.2, 0)): any(free(n, 'C', x+a, sg*(y+b), yaw, .10) for a in (0, .5, -.5, 1, -1, 1.5, -1.5, 2.2, -2.2) for b in (0, -.5, .5, 1, -1, 1.6, 2.4)) or print('no room on the well deck for', n, x, sg)
    for sg in (-1, 1): tries('sounding_machine', 'BOAT', 66.6, sg*12.6, 90 if sg > 0 else 270, (0, .5, -.5, 1, -1), (0, -sg*.5, -sg*1)); tries('cleat', 'B', -137, sg*2.5)
def roofs(cz, R):
    """Tanks, ducts and pipes on the roofs of the deckhouses."""
    B = []
    for n, v in f.AT.items():
        for a in v:
            if abs(a[2]-(cz('BOAT', a[0])+1.)) < 2.2: w = max(f.LIB[n][3]) if n in f.LIB else 1; B.append((a[0], a[1], w/2, a[2]-cz('BOAT', a[0])))
    def spot(n, x, y, z, yaw=0, pad=.15):
        l, w = f.LIB[n][3]; l, w = (w, l) if round(yaw/90) % 2 else (l, w)
        if any(abs(x-a) < l/2+r+pad and abs(y-b) < w/2+r+pad and q > z-.5 for a, b, r, q in B): return False
        f.put(n, x, y, cz('BOAT', x)+z, yaw); B.append((x, y, max(l, w)/2 if l < 2.5 else .8, z)); return True
    first = lambda n, X, Y, z, yaw=0: any(spot(n, x, y, z, yaw) for x in X for y in Y)
    # roof of the lounge (1 m over the deck), of the officers' house and the gymnasium (2.62 m)
    for r in (r for r in R if r['type'] == 'roof'):
        x0, x1, w = r['x0'], r['x1'], r['y1']; first('roof_tank', np.arange(x0+2, x1-1.6, .7), (w-1.6, -w+1.6), 1.0) if x1-x0 > 16 else None; first('roof_tank', np.arange(x1-2, x0+1.6, -.7), (-w+1.6, w-1.6), 1.0) if x1-x0 > 19 else None
        for sg in (-1, 1):
            for x in np.arange(x0+1.3, x1-1.1, 2.0): spot('roof_pipe', x, sg*(w-.6), 1.0, 0, .0)
            for x in np.arange(x0+1.6, x1-1.4, 2.0): spot('roof_duct', x, sg*(w*.46), 1.0, 0, -.05)
            for x in np.arange(x0+3, x1-2, 5.1): first('gooseneck', (x, x+.6, x-.6), (sg*(w-1.6), sg*(w-2.4)), 1.0)
    first('compass_tower', np.arange(2.0, -14, -.4), (0, 0), 1.0) and (lambda a: (f.put('binnacle', a[0]+.1, a[1], a[2]+2.385, 0)))(f.AT['compass_tower'][-1])
def voids(R, L):
    """Galleries round the shafts over the engines, with pipes on the bulkheads and lamps under the gratings. Lamps are added to L as light only, their fittings hang here."""
    for r in (r for r in R if r['type'] == 'machinery_void'):
        x0, x1, y0, y1 = r['x0']+.06, r['x1']-.06, r['y0']+.06, r['y1']-.06; cx, cy = (x0+x1)/2, (y0+y1)/2; z = lambda x: f.Z[r['deck']]+float(f.G_sheer(x)); nx, ny = int((x1-x0-2.1)/2), int((y1-y0)/2); lad = [l for l in LAD if x0-1 < l['x'] < x1+1 and y0-1 < l['y'] < y1+1]
        near = lambda x, y: any(abs(x-l['x']) < 1.7 and abs(y-l['y']) < 1.5 for l in lad); tall = r['deck'] == 'G' and cx > -50      # the cylinders of the engines stand up to the sides of the lowest shaft
        for yaw, W in ((0, [(x0, cy+(i-(ny-1)/2)*2) for i in range(ny)]), (180, [(x1, cy+(i-(ny-1)/2)*2) for i in range(ny)]), (90, [(cx+(i-(nx-1)/2)*2, y0) for i in range(nx)] if not tall else []), (270, [(cx+(i-(nx-1)/2)*2, y1) for i in range(nx)] if not tall else [])):
            for k, (x, y) in enumerate(W):
                if near(x, y): continue
                lie('grating_bay', x, y, z(x)+.02, yaw); u = np.radians(yaw)
                if k % 3 == 1: f.put(('wall_bank', 'valve_wall', 'junction2', 'wall_bank')[(k//3+yaw//90) % 4], x+.09*np.cos(u), y+.09*np.sin(u), z(x)+.02+(1.3 if (k//3+yaw//90) % 4 == 2 else 0), yaw)
                if k % 4 == 2: a, b = x+.55*np.cos(u), y+.55*np.sin(u); f.put('lamp_bulkhead', a, b, z(x)-.12); L.append([f.r3(a), f.r3(b), f.r3(z(x)-.45), 520, 10, 0])
