"""Data/level.json: everything the game needs at run time (rooms, doors, ladders, mesh list, lamps, fittings)."""
import json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import gen_ship as G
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
        big = t.startswith('boiler') or 'engine_room' in t or t in ('turbine_room',); step = 7. if big or t in ('cargo', 'cold_cargo') else 5. if r['out'] else 3.2 if r['sty'] == 'p' else 4.2; h = 5.2 if big else r['h']
        nx, ny = max(1, round((r['x1']-r['x0'])/step)), max(1, round((r['y1']-r['y0'])/step)); lum = 700 if big else 420 if r['sty'] == 'p' and nx*ny > 2 else 300; lum = 160 if t in ('cargo', 'store', 'cold_cargo') else lum
        for i in range(nx):
            for j in range(ny):
                x = r['x0']+(i+.5)*(r['x1']-r['x0'])/nx; y = r['y0']+(j+.5)*(r['y1']-r['y0'])/ny; z = Z[r['deck']]+float(G.sheer(x))+h-(.13 if r['sty'] in 'pn' else .3); L.append([r3(x), r3(y), r3(z-.05), lum, 14 if big else 9 if r['sty'] == 'p' else 7])
    return L
if __name__ == '__main__':
    L = lamps(); P = {}
    try: import furnish; P, X = furnish.build(R, S, L); L += X
    except ImportError: pass
    (ROOT/'Data/level.json').write_text(json.dumps(dict(rooms=R, doors=S['doors'], ladders=S['ladders'], meshes=S['meshes'], lamps=L, props=P), separators=(',', ':'))); print(len(R), 'rooms', len(L), 'lamps', sum(len(p['at']) for p in P.values()), 'fittings of', len(P), 'kinds')
