"""roomshot.py minutes type[@deck][#n] ... : prints shot lines from a free corner of matching rooms (for Tools/shots.sh)."""
import json, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent; L = json.loads((ROOT/'Data/level.json').read_text()); sys.path.insert(0, str(ROOT/'Tools'))
import props, exterior, details, details2, details3, details4, details5, details6, machines; LIB = {**props.LIB, **exterior.LIB, **details.LIB, **details2.LIB, **details3.LIB, **details4.LIB, **details5.LIB, **details6.LIB, **machines.LIB}
P = [(a[0], a[1], a[2], max(LIB[n][3])/2) for n, p in L['props'].items() for a in p['at'] if LIB[n][3][0] > .3 and LIB[n][4] and not n.startswith('lamp')]; P = np.array(P)
from gen_mesh import half
def line(t, spec):
    s, n = (spec.split('#')+['0'])[:2]; ty, dk = (s.split('@')+[None])[:2]; R = [r for r in L['rooms'] if r['type'] == ty and (dk is None or r['deck'] == dk)]
    if not R: return f'# no {spec}'
    r = R[int(n) % len(R)]; z = r['z']+1.62; x0, x1 = r['x0']+.45, r['x1']-.45; w = float(min(half(r['x0'], z), half(r['x1'], z), half(r['x0'], r['z']+.2)+.4)) if r['deck'] not in ('A', 'BOAT') else 14.; y0, y1 = max(r['y0'], -w+.4 if r['hullP'] else -99)+.45, min(r['y1'], w-.4 if r['hullS'] else 99)-.45
    q = P[(P[:, 0] > r['x0']) & (P[:, 0] < r['x1']) & (P[:, 1] > r['y0']-1) & (P[:, 1] < r['y1']+1) & (abs(P[:, 2]-r['z']) < 1.2)]; C = [(x, y) for x in np.linspace(x0, x1, 9) for y in np.linspace(y0, y1, 9)]; cx, cy = (x0+x1)/2, (y0+y1)/2
    sc = lambda c: min(1.0, min((np.hypot(q[:, 0]-c[0], q[:, 1]-c[1])-q[:, 3]*.8).min(), 9) if len(q) else 9)*3+min(6, np.hypot(c[0]-cx, c[1]-cy))*.5; x, y = max(C, key=sc)
    return f"{ty}{'_'+dk if dk else ''}{n if n != '0' else ''} {t} {x:.2f} {y:.2f} {z:.2f} {np.degrees(np.arctan2(cy-y, cx-x)):.0f} -9 92"
if __name__ == '__main__': print(*[line(sys.argv[1], a) for a in sys.argv[2:]], sep='\n')
