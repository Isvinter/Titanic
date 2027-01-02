"""faces.py [minute] [number] [metres] [degrees]: camera lines for Tools/look.sh, one per figure at the distance of a conversation, the camera that many degrees to the side -> build/look.add.
EXTRA=-folklook Tools/look.sh 20 lets them look into the camera: that shows what the turned head does to the face."""
import json, pathlib, sys; import numpy as np
R = pathlib.Path(__file__).resolve().parent.parent; a = sys.argv[1:]+['']*4; T, N, D, S = float(a[0] or 20), int(a[1] or 24), float(a[2] or .62), float(a[3] or 30)
J = json.load(open(R/'Data/folk.json')); F = J['figures']; rng = np.random.default_rng(3); at = [p for p in J['at'] if p[5] <= T < p[6] and not F[p[0]]['sleep']]; rng.shuffle(at); done = {}
L = json.load(open(R/'Data/level.json')); B = np.array([p[:3] for v in L['props'].values() for p in v['at']])
for n, x, y, z, yaw, *_ in at:
    if n in done or len(done) == N: continue
    f = F[n]; c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw)); h = np.array(f['neck'])+np.array(f['head'])*.07+[0, 0, .045]; h = np.array([x+h[0]*c-h[1]*s, y+h[0]*s+h[1]*c, z+h[2]]); w = np.radians(yaw)+np.arctan2(f['head'][1], f['head'][0])+np.radians(S*(-1)**len(done)); e = h+D*np.array([np.cos(w), np.sin(w), .05])
    if np.linalg.norm(B-e, axis=1).min() < .30: continue               # something stands where the camera would be
    done[n] = f'f{len(done):02d}_{n} {T:g} {e[0]:.3f} {e[1]:.3f} {e[2]:.3f} {(np.degrees(w)+180) % 360:.1f} -3 34'
(R/'build/look.add').write_text('\n'.join(done.values())+'\n'); print(len(done), 'faces')
