"""Camera lines for fittings where they stand: propshot.py [-d metres] name[#n] ... >> build/look.add"""
import json, math, pathlib, sys
P = json.loads((pathlib.Path(__file__).resolve().parent.parent/'Data/level.json').read_text())['props']; a = sys.argv[1:]; d = 1.7
H = None
if a[0] == '-d': d = float(a[1]); a = a[2:]
if a[0] == '-h': H = float(a[1]); a = a[2:]                             # eye height above the floor
for s in a:
    n, _, k = s.partition('#'); t = P[n]['at'][int(k or 0) % len(P[n]['at'])]; y = math.radians(t[3] if len(t) > 3 else 0); z = t[2]+(.15 if P[n]['mass'] == 0 and t[2] % 1 else .9)
    print(f"{n}{k}", 2, round(t[0]+d*math.cos(y), 2), round(t[1]+d*math.sin(y), 2), round(z+.25 if H is None else t[2]+H, 2), round((math.degrees(y)+180) % 360, 1), -8, 75)
