"""cells.py <room id> ...: walkable cells of the last explore run around a room, as text ('#' reached, 'D' door)."""
import json, pathlib, sys
R0 = pathlib.Path(__file__).parent.parent; L = json.load(open(R0/'Data/level.json')); R = {r['id']: r for r in L['rooms']}
C = [tuple(map(float, l.split()[1:4])) for l in open(R0/'build/explore.txt') if l.startswith('c ')]; c = .15
for i in map(int, sys.argv[1:]):
    r = R[i]; m = 1.2; print(i, r['type'], r['deck'], [round(r[k], 2) for k in ('x0', 'x1', 'y0', 'y1', 'z')]); k = lambda x, y: (round((x-r['x0']+m)/c), round((y-r['y0']+m)/c))
    Z = {k(x, y) for x, y, z in C if abs(z-r['z']) < 1.1 and r['x0']-m < x < r['x1']+m and r['y0']-m < y < r['y1']+m}; D = {k(d['x'], d['y']) for d in L['doors'] if i in (d['a'], d['b'])}
    P = {k(a[0], a[1]): n[0] for n, p in L['props'].items() if p['mass'] == 0 for a in p['at'] if r['x0'] < a[0] < r['x1'] and r['y0'] < a[1] < r['y1'] and -.4 < a[2]-r['z'] < 1}
    nx, ny = k(r['x1']+m, r['y1']+m); x0, y0 = k(r['x0'], r['y0']); x1, y1 = k(r['x1'], r['y1'])
    for y in range(ny+1): print(''.join('D' if (x, y) in D else P[x, y] if (x, y) in P else '#' if (x, y) in Z else '+' if (x in (x0, x1) and y0 <= y <= y1) or (y in (y0, y1) and x0 <= x <= x1) else '.' for x in range(nx+1)))
