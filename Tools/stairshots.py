#!/usr/bin/env python3
"""stairshots.py <parts> <out prefix>: camera lines for Tools/shots.sh, one from the foot and one from the head of every flight."""
import json, math, sys
from pathlib import Path
L = json.load(open(Path(__file__).resolve().parent.parent/'Data/level.json')); R = L['rooms']; n = int(sys.argv[1]); O = [[] for _ in range(n)]; k = 0
for i, s in enumerate(L['stairs']):
    for e, (a, b, r, z) in (('foot', (s['way'][0], s['way'][1], R[s['a']], s['z0'])), ('head', (s['way'][-1], s['way'][-2], R[s['b']], s['z1']))):
        dx, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dy) or 1; dx, dy = dx/l, dy/l; back = 2.2
        x = min(max(a[0]-dx*back, r['x0']+.3), r['x1']-.3); y = min(max(a[1]-dy*back+(1.0 if e == 'head' else -.6), r['y0']+.3), r['y1']-.3)
        yaw = math.degrees(math.atan2(a[1]+dy*1.2-y, a[0]+dx*1.2-x)); O[k*n//(2*len(L['stairs']))].append(f"{s['name']}_{s['lo'] if e == 'foot' else s['hi']}_{e} -1 {x:.2f} {y:.2f} {z+1.65:.2f} {yaw:.0f} {-12 if e == 'foot' else -22} 95"); k += 1
for i, o in enumerate(O): open(f'{sys.argv[2]}{i}.txt', 'w').write('\n'.join(o)+'\n')
