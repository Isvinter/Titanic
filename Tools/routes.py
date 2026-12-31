#!/usr/bin/env python3
"""Can every role reach its goals on foot in time? Time-dependent shortest paths over doors, openings, stairs and ladders.
routes.py <water.txt> [m/s] ; water.txt comes from the game: Tools/shots.sh build/none.txt -waterdump=$PWD/build/water.txt
Doors under more than 0.35 m of head stay shut, rooms deeper than 1.9 m count as closed, wading slows down as in the game."""
import collections, heapq, json, re, sys
from pathlib import Path
D = Path(__file__).resolve().parent.parent/'Data'; L = json.load(open(D/'level.json')); RUN = json.load(open(D/'runs.json'))['roles']; V = float(sys.argv[2]) if len(sys.argv) > 2 else 2.6
W = {int(l.split()[0]): list(map(float, l.split()[1:])) for l in open(sys.argv[1])}; R = L['rooms']; N = len(R)
depth = lambda r, t: W[max(0, min(150, int(t/60)//2*2))][r]; cx = lambda r: ((r['x0']+r['x1'])/2, (max(r['y0'], -12)+min(r['y1'], 12))/2)
def room_at(x, y, z):
    c = [r for r in R if r['x0']-.05 <= x <= r['x1']+.05 and r['y0']-.05 <= y <= r['y1']+.05 and abs(r['z']-z) < 1.3]; return min(c, key=lambda r: abs(r['z']-z))['id'] if c else None
P = []                                            # portals: (room a, point a, room b, point b, length, is door)
wl = D.parent/'build/walk.log'; BLOCK = {int(m) for m in re.findall(r'TITANIC door (\d+) .*blocked', wl.read_text(errors='ignore'))} if wl.exists() else set()   # doors the walk test found impassable
for i, d in enumerate(L['doors']):
    if i not in BLOCK: P.append((d['a'], (d['x'], d['y']), d['b'], (d['x'], d['y']), 1, True))
for o in (o for o in L['openings'] if R[o['a']]['deck'] == R[o['b']]['deck']): P.append((o['a'], (o['x'], o['y']), o['b'], (o['x'], o['y']), 0, False))
for s in L['stairs']:
    w = s['way']; n = sum(((a[0]-b[0])**2+(a[1]-b[1])**2)**.5 for a, b in zip(w, w[1:])); P.append((s['a'], tuple(w[0]), s['b'], tuple(w[-1]), 1.6*n, False))
lost = 0
for l in L['ladders']:
    a, b = room_at(l['fx'], l['fy'], l['z0']), room_at(l['ex'], l['ey'], l['z1'])
    if a is None or b is None: lost += 1; continue
    P.append((a, (l['fx'], l['fy']), b, (l['ex'], l['ey']), 3*(l['z1']-l['z0']), False))
at = collections.defaultdict(list)
for i, p in enumerate(P): at[p[0]].append((i, 0)); at[p[2]].append((i, 1))
def route(r0, p0, t0, goal):
    """earliest arrival (s) in a room satisfying goal, with the room"""
    seen = set(); q = [(t0, r0, p0)]
    while q:
        t, r, p = heapq.heappop(q)
        if (r, p) in seen: continue
        seen.add((r, p))
        if goal(R[r]): return t, r, p
        for i, side in at[r]:
            a, pa, b, pb, ln, door = P[i]
            if side: a, pa, b, pb = b, pb, a, pa
            d = depth(r, t); v = V if d < .05 else max(.9, V*(1-d/1.6)); u = t+(abs(p[0]-pa[0])+abs(p[1]-pa[1])+ln)/v
            if depth(b, u) > 1.9 or (door and abs(depth(r, u)-depth(b, u)) > .35): continue
            heapq.heappush(q, (u, b, pb))
    return None
bad = 0
for role in RUN:
    for st in role['start']:
        dk, ty = st.split(':')
        for t0 in role['t']:
            S = [r for r in R if r['deck'] == dk and r['type'] == ty and depth(r['id'], t0*60) < .6]; ok = 0; slack = 1e9; why = collections.Counter()
            for r in S:
                cur = (t0*60, r['id'], cx(r)); good = True
                for s in role['steps']:
                    t = cur[0]; do = s['do']
                    if do in ('reach', 'stay', 'take', 'wake', 'helm'):
                        ry = 'wheelhouse' if do == 'helm' else s['room']; g = lambda q: (q['type'] == ry or (q['type'] == s.get('alt'))) and s.get('deck', q['deck']) == q['deck'] and cx(q)[0] < s.get('xmax', 1e9)
                        n = s.get('count', 1); used = set()
                        for _ in range(n):
                            c = route(*[cur[1], cur[2], cur[0]], lambda q: g(q) and q['id'] not in used)
                            if c is None: break
                            used.add(c[1]); cur = c
                        if c is None: good = False; why['kein Weg: '+do+' '+ry] += 1; break
                        if do == 'stay': cur = (cur[0]+s['minutes']*60, cur[1], cur[2]); 
                        if do == 'stay' and depth(cur[1], cur[0]) > 1.9: good = False; why['überflutet: '+ry] += 1; break
                        if do == 'helm' and cur[0] > -25: good = False; why['zu spät am Ruder'] += 1; break
                    elif do in ('boat', 'leave'):
                        c = route(cur[1], cur[2], cur[0], lambda q: q['deck'] == 'BOAT' and q['type'] == 'deck')
                        if c is None or c[0] > 125*60: good = False; why['kein Boot'] += 1; break
                        cur = c
                    if 'by' in s: slack = min(slack, s['by']-cur[0]/60)
                    if 'by' in s and cur[0] > s['by']*60: good = False; why['zu spät: '+do+' '+s.get('room', '')] += 1; break
                ok += good
            print(f"{role['id']:10s} {st:24s} t={t0:6.1f}  {ok:3d}/{len(S):3d} Startplätze lösbar  knappste Reserve {slack if slack < 1e8 else 0:6.1f} min  {dict(why)}"); bad += ok < len(S) or not S
print('Leitern ohne Raum:', lost, '| gesperrte Türen:', sorted(BLOCK), '| Zeilen mit unlösbaren Starts:', bad)
