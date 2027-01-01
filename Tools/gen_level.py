"""Data/level.json: everything the game needs at run time (rooms, doors, ladders, mesh list, lamps, fittings)."""
import json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import gen_ship as G; from gen_mesh import half, DOMES
ROOT = G.ROOT; D = json.loads((ROOT/'Data/rooms.json').read_text()); S = json.loads((ROOT/'build/struct.json').read_text()); Z = D['decks']; r3 = lambda v: round(float(v), 3)
R = []
for r, q in zip(D['rooms'], S['rooms']):
    cx = (r['x0']+r['x1'])/2; R.append(dict(id=r['id'], deck=r['deck'], type=r['type'], node=r['node'], x0=r['x0'], x1=r['x1'], y0=r['y0'], y1=r['y1'], z=r3(Z[r['deck']]+G.sheer(cx)), h=q['h'], hullP=r['hullP'], hullS=r['hullS'], out=q['out'], open=q['open'], sty=q['sty']))
SOLID = {'casing', 'roof', 'hatch'}
def lamps():
    L = []
    for r in R:
        t = r['type']
        if t in SOLID or r['h'] <= .5 or t == 'machinery_void' or (r['out'] and r['open']): continue
        big = t.startswith('boiler') or 'engine_room' in t or t in ('turbine_room',); step = 7. if big or t in ('cargo', 'cold_cargo') else 5. if r['out'] else 3.2 if r['sty'] == 'p' or t in ('hospital', 'surgery') else 4.2; h = 5.2 if big else r['h']
        nx, ny = max(1, round((r['x1']-r['x0'])/step)), max(1, round((r['y1']-r['y0'])/step)); lum = 700 if big else 420 if r['sty'] == 'p' and nx*ny > 2 else 300; lum = 160 if t in ('cargo', 'store', 'cold_cargo') else 420 if t in ('hospital', 'surgery') else lum
        for i in range(nx):
            for j in range(ny):
                x = r['x0']+(i+.5)*(r['x1']-r['x0'])/nx; y = r['y0']+(j+.5)*(r['y1']-r['y0'])/ny; z = Z[r['deck']]+float(G.sheer(x))+h-(.13 if r['sty'] in 'pn' else .3); hw = 99 if r['deck'] in ('A', 'BOAT') else float(min(half(x, z), half(x, z-.5)))-.75
                if abs(y) > hw: y = float(np.sign(y)*max(hw, 0))          # inside the plating where the ship narrows
                if any(r['deck'] == v[0] and abs(x-v[1]) < v[3]/2+.3 and abs(y-v[2]) < v[4]/2+.3 for v in DOMES.values()): continue
                if any(abs(x-q[0]) < .3 and abs(y-q[1]) < .9 and abs(z-q[2]) < 1 for q in L[-ny-1:]): continue
                if r['type'] == 'grand_stair' and r['deck'] == 'A' and abs(y) < 2 and abs(x-32.5) < 4.5: continue        # nothing between the eye and the clock on the landing
                L.append([r3(x), r3(y), r3(z-.05), lum, 14 if big else 9 if r['sty'] == 'p' else 7])
    for d, x, y, l, w, h, up in DOMES.values(): z = Z[d]+float(G.sheer(x))+3.3; L += [[r3(x+a), r3(y+b), r3(z), 650, 12, 0] for a in (-l/4, l/4) for b in (-w/4, w/4)]
    return L
if __name__ == '__main__':
    NOFLOOR = SOLID | {'machinery_void'}; ends = {}
    def spot(deck, cands, what, pad=.3):                               # first candidate with a floor under it, clear of walls; reserved against furniture
        for m in (pad, .2):
            for x, y in cands:
                for r in R:
                    w = float(half(x, r['z']+.3))-.35 if deck not in ('A', 'BOAT') else 13.8
                    if r['deck'] == deck and r['type'] not in NOFLOOR and r['x0']+m <= x <= r['x1']-m and r['y0']+m <= y <= r['y1']-m and abs(y) < w and not any(x > t['x0']-.15 and x < t['x1']+.15 and y > t['y0']-.15 and y < t['y1']+.15 for t in D['stairs'] if Z[t['lo']] < Z[deck] <= Z[t['hi']]): ends.setdefault(r['id'], []).append((x, y)); return x, y
        print('no standing room:', what, deck, [(r3(x), r3(y)) for x, y in cands[:2]]); return cands[0]
    from gen_mesh import half
    ST = []; lad = iter(S['ladders'])
    for t in D['stairs']:
        x0, x1, y0, y1 = t['x0'], t['x1'], t['y0'], t['y1']; W, yc, cx = y1-y0, (y0+y1)/2, (x0+x1)/2; n = t['name']; lo, hi = t['lo'], t['hi']
        if t['kind'] == 'lift': continue
        if t['kind'] in ('ladder', 'ladder_out'):
            q = next(lad); g = .42; ring = [(x0-g, yc), (cx, y0-g), (cx, y1+g), (x1+g, yc), (x0-g, y0), (x0-g, y1)]; e = spot(hi, ring, n); f = spot(lo, [(q['x']-.5, q['y'])]+ring, n); q.update(fx=r3(f[0]), fy=r3(f[1]), ex=r3(e[0]), ey=r3(e[1])); continue
        near = lambda y: [(x0-d, y) for d in (.6, .5, .42, .35)]
        if t['kind'] == 'grand': a, b = spot(lo, near(.8), n), spot(hi, near(2.1), n); w = [a, (x1-.7, .8), (x1-.7, 2.1), b]
        elif t['kind'] == 'spiral': rad = min(W, x1-x0)/2-.02; k = max(1, round((Z[hi]-Z[lo])/2.6)); w = [spot(lo, near(yc), n)]+[(cx+.6*np.cos(u), yc+.6*np.sin(u)) for u in np.linspace(np.pi, np.pi*(1+2*k), 16*k+1)]+[spot(hi, near(yc), n)]
        elif t['kind'].startswith('edge'): f = 1 if t['kind'] == 'edge_f' else -1; p, q = (x0, x1)[::f]; w = [spot(lo, [(p-f*d, yc) for d in (.6, .5, .42)], n), spot(hi, [(q+f*d, yc) for d in (.6, .5, .42)], n)]
        elif W > 1.7 and t['kind'] != 'stair_out': a, b = spot(lo, near((y0+yc)/2), n), spot(hi, near((yc+y1)/2), n); w = [a, (x1-.5, a[1]), (x1-.5, b[1]), b]
        else: w = [spot(lo, near(yc), n), spot(hi, [(x1+d, yc) for d in (.6, .5, .42, .35)], n)]
        ST.append(dict(name=n, lo=lo, hi=hi, a=t['a'], b=t['b'], z0=r3(Z[lo]+G.sheer(w[0][0])), z1=r3(Z[hi]+G.sheer(w[-1][0])), way=[[r3(x), r3(y)] for x, y in w]))
    from topside import GAP; bx = (425-828)*.3048; bz = Z['B']+G.sheer(bx)-.03   # docking bridge: its two ladders, x as in furnish.py
    S['ladders'] += [dict(x=r3(bx-1.16), y=y, z0=r3(bz), z1=r3(bz+2.5), fx=r3(bx-1.80), fy=y, ex=r3(bx-.45), ey=y) for y in (-GAP, GAP)]
    import rigging as rg; fx = (425-120)*.3048; fz = Z['B']+G.sheer(fx); nx = fx+float(rg.nest_x())       # inside the foremast up to the crow's nest; rk = how far the ladder leans per metre
    S['ladders'].append(dict(x=r3(fx+.42), y=0, z0=r3(fz+.02), z1=r3(fz+rg.NZ+.02), fx=r3(fx-.95), fy=0, ex=r3(nx+.10), ey=0, rk=-rg.RAKE))
    L = lamps(); import furnish; P, X, B = furnish.build(R, S, L, ends); L += X
    (ROOT/'Data/level.json').write_text(json.dumps(dict(rooms=R, doors=S['doors'], ladders=S['ladders'], meshes=S['meshes'], lamps=L, props=P, boats=B, stairs=ST, openings=[dict(a=e['a'], b=e['b'], x=e['x'], y=e['y'], z=r3(Z[e['deck']]+G.sheer(e['x'])), w=e['w']) for e in D['doors'] if e['kind'] == 'open']), separators=(',', ':'))); print(len(R), 'rooms', len(L), 'lamps', sum(len(p['at']) for p in P.values()), 'fittings of', len(P), 'kinds')
