"""Anything that belongs inside but sticks out through the shell plating? python3 Tools/outside.py [metres]"""
import sys, glob, collections, pathlib, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from meshlib import Mesh; import gen_mesh as G
tol = float(sys.argv[1]) if len(sys.argv) > 1 else .004; M = G.ROOT/'build/mesh'; P = np.concatenate([m.arrays()[0].reshape(-1, 3, 3) for m in (Mesh.read(p) for p in glob.glob(str(M/'st_*_shell*.tmesh')))]); breadth = G.plating(P)
hit = collections.Counter(); far = {}
for p in sorted(glob.glob(str(M/'st_*.tmesh'))):
    n = pathlib.Path(p).stem
    if 'shell' in n or 'tear' in n or n.endswith(('_ramp', '_glass', '_C_00_tread', '_C_10_tread', '_C_11_tread')): continue      # marks.py paints on the outside there
    m = Mesh.read(p); A, N, U, mt = m.arrays(); A = A.reshape(-1, 3, 3); w = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, .5, 0], [.5, 0, .5], [0, .5, .5], [1/3, 1/3, 1/3]]); Q = np.einsum('kc,tcd->tkd', w, A); b = breadth(Q.reshape(-1, 3)).reshape(Q.shape[:2]); d = np.where((b > 0) & (np.abs(Q[..., 1]) < b+.4) & (Q[..., 2] < G.ZD['C']+G.sheer(Q[..., 0])-.1), np.abs(Q[..., 1])-b, -1); e = d.max(1)
    for i in np.where(e > tol)[0]:
        k = (n, m.mats[mt[i]])
        if k[1] in ('hull_black', 'trim_white') and e[i] < .05: continue      # sleeves of the side scuttles end flush with the plating
        if n.endswith('_tread') and k[1] in ('black', 'hull_side'): continue      # seams and rivets of the gangway doors
        hit[k] += 1
        if e[i] > far.get(k, (0,))[0]: far[k] = (round(float(e[i]), 3), *np.round(Q[i, d[i].argmax()], 2))
for k, c in hit.most_common(40): print(c, *k, *far[k])
print(sum(hit.values()), 'triangles outside the plating')
