"""Bodies of the people aboard, from the CC0 data of the MakeHuman project (Assets/mh): shape targets, skeleton, skin weights, hair, eyes and shoes fitted to the body. Metres, x forward, y to the person's right, z up.
Only faces, necks and hands are ever shown; everything else is clothed by folk_sim.py. Uses nothing but numpy, so that it runs inside Blender as well."""
import json, pathlib, functools
import numpy as np
R = pathlib.Path(__file__).resolve().parent.parent/'Assets/mh'; A = np.asarray
TO = A([[0, 0, .1], [-.1, 0, 0], [0, .1, 0]])                          # decimetres, x left, y up, z forward -> ours (mirrored, so faces are turned over)
def norm(v): v = A(v, float); return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def obj(p):                                                            # vertices, uvs, faces, uv faces, groups
    V, T, F, FT, G, g = [], [], [], [], [], ''
    for l in open(p):
        if l[:2] == 'v ': V.append([float(x) for x in l.split()[1:4]])
        elif l[:3] == 'vt ': T.append([float(x) for x in l.split()[1:3]])
        elif l[:2] == 'g ': g = l[2:].strip()
        elif l[:2] == 'f ':
            k = [a.split('/') for a in l.split()[1:]]; k += k[-1:]*(4-len(k)); F.append([int(a[0])-1 for a in k]); FT.append([int(a[1])-1 if len(a) > 1 and a[1] else 0 for a in k]); G.append(g)
    return A(V), A(T if T else [[0, 0]]), A(F), A(FT), A(G)
@functools.lru_cache(None)
def base(): return obj(R/'3dobjs/base.obj')
@functools.lru_cache(None)
def target(n):
    L = [l.split() for l in open(R/'targets'/(n+'.target')) if l.strip() and l[0] != '#']; return A([int(l[0]) for l in L], int), A([[float(x) for x in l[1:4]] for l in L], float).reshape(-1, 3)
@functools.lru_cache(None)
def rig(): return json.load(open(R/'rigs/default.mhskel')), json.load(open(R/'rigs/default_weights.mhw'))['weights']
PAIRS = [('nose/nose-hump-decr', 'nose/nose-hump-incr'), ('nose/nose-scale-horiz-decr', 'nose/nose-scale-horiz-incr'), ('nose/nose-scale-vert-decr', 'nose/nose-scale-vert-incr'), ('nose/nose-point-down', 'nose/nose-point-up'), ('nose/nose-curve-concave', 'nose/nose-curve-convex'),
    ('nose/nose-point-width-decr', 'nose/nose-point-width-incr'), ('chin/chin-width-decr', 'chin/chin-width-incr'), ('chin/chin-prominent-decr', 'chin/chin-prominent-incr'), ('chin/chin-height-decr', 'chin/chin-height-incr'), ('chin/chin-bones-decr', 'chin/chin-bones-incr'),
    ('mouth/mouth-scale-horiz-decr', 'mouth/mouth-scale-horiz-incr'), ('mouth/mouth-lowerlip-volume-decr', 'mouth/mouth-lowerlip-volume-incr'), ('mouth/mouth-upperlip-volume-decr', 'mouth/mouth-upperlip-volume-incr'), ('mouth/mouth-trans-down', 'mouth/mouth-trans-up'),
    ('head/head-scale-horiz-decr', 'head/head-scale-horiz-incr'), ('head/head-scale-vert-decr', 'head/head-scale-vert-incr'), ('head/head-fat-decr', 'head/head-fat-incr'), ('forehead/forehead-scale-vert-decr', 'forehead/forehead-scale-vert-incr'), ('forehead/forehead-temple-decr', 'forehead/forehead-temple-incr')]
SIDES = [('cheek/{}-cheek-bones-decr', 'cheek/{}-cheek-bones-incr'), ('cheek/{}-cheek-volume-decr', 'cheek/{}-cheek-volume-incr'), ('eyes/{}-eye-scale-decr', 'eyes/{}-eye-scale-incr'), ('eyes/{}-eye-corner2-down', 'eyes/{}-eye-corner2-up'), ('eyes/{}-eye-eyefold-down', 'eyes/{}-eye-eyefold-up'),
    ('eyes/{}-eye-trans-in', 'eyes/{}-eye-trans-out'), ('ears/{}-ear-scale-decr', 'ears/{}-ear-scale-incr'), ('ears/{}-ear-wing-decr', 'ears/{}-ear-wing-incr'), ('eyes/{}-eye-bag-decr', 'eyes/{}-eye-bag-incr')]
SHAPES = ('oval', 'rectangular', 'round', 'square', 'triangular', 'invertedtriangular', 'diamond')
def body(sex, age, weight=0., height=0., seed=0, face=()):             # age 0 child (ten years) .. 1 young .. 2 old; weight and height -1 .. 1; face: extra (target, amount)
    V = base()[0].copy(); q = np.random.default_rng(seed); B = {'child': max(0, 1-age), 'young': 1-abs(1-age), 'old': max(0, age-1)}
    def put(n, k):
        if abs(k) > 1e-3: i, d = target(n); V[i] += d*k
    for a, k in B.items():
        if k <= 0: continue
        put(f'macrodetails/caucasian-{sex}-{a}', k); u = f'macrodetails/universal-{sex}-{a}-averagemuscle-'; put(u+'averageweight', k*(1-abs(weight))); put(u+('max' if weight > 0 else 'min')+'weight', k*abs(weight)); put(f'macrodetails/height/{sex}-{a}-averagemuscle-averageweight-{"max" if height > 0 else "min"}height', k*abs(height))
    def pick(s): v = np.clip(q.normal(0, s), -.8, .8); return v
    for lo, hi in PAIRS: v = pick(.30); put(hi if v > 0 else lo, abs(v))
    for lo, hi in SIDES:
        v = pick(.28)
        for s in 'lr': w = v+q.normal(0, .04); put((hi if w > 0 else lo).format(s), abs(w))
    put('head/head-'+SHAPES[q.integers(len(SHAPES))], q.uniform(.1, .5))
    for n, k in face: put(n, k)
    return V
def joints(V): s = rig()[0]; return {k: V[v].mean(0) for k, v in s['joints'].items()}
def order(): B = rig()[0]['bones']; done = []; left = list(B); [done.append(b) or left.remove(b) for _ in range(40) for b in list(left) if B[b]['parent'] is None or B[b]['parent'] in done]; return done
def between(a, b):                                                     # least rotation taking direction a to b
    a, b = norm(a), norm(b); v = np.cross(a, b); c = float(a@b)
    if c < -.9999: v = norm(np.cross(a, [0, 0, 1] if abs(a[2]) < .9 else [0, 1, 0])); return 2*np.outer(v, v)-np.eye(3)
    K = A([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3)+K+K@K/(1+c)
def about(ax, a): ax = norm(ax); K = A([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
class Poser:
    """Skeleton in our axes. aim: bone -> direction (our axes); turn: bone -> (axis, degrees) on top of what it inherits; fingers curl about their own hinge."""
    def __init__(s, V):
        s.V = V@TO.T; J = joints(V); B = rig()[0]['bones']; s.H = {b: J[B[b]['head']]@TO.T for b in B}; s.E = {b: J[B[b]['tail']]@TO.T for b in B}; s.par = {b: B[b]['parent'] for b in B}; s.ord = order(); W = rig()[1]; n = len(V)
        s.W = np.zeros((n, len(s.ord)), np.float32)
        for k, b in enumerate(s.ord):
            if W.get(b): i, w = zip(*W[b]); s.W[list(i), k] = w
        t = s.W.sum(1); s.W[t == 0, s.ord.index('root')] = 1; s.W /= s.W.sum(1, keepdims=True)
    def frames(s, aim={}, turn={}, root=np.eye(3), k=1.0, fix={}):             # k: how far along the way from the rest pose
        Q, T = {}, {}
        for b in s.ord:
            p = s.par[b]; P = Q[p] if p else np.eye(3); o = T[p]+P@(s.H[b]-s.H[p]) if p else s.H[b].copy(); r = P if p else about([0, 0, 1], 0)@root
            if b in aim: d0 = P@norm(s.E[b]-s.H[b]); d = norm(aim[b]); d = norm(slerp(d0, d, k)); r = between(d0, d)@r
            if b in turn: ax, a = turn[b]; r = about(P@A(ax, float), np.radians(a*k))@r
            if b in fix: D = fix[b]@r.T; c = np.clip((np.trace(D)-1)/2, -1, 1); t = np.arccos(c); ax = A([D[2, 1]-D[1, 2], D[0, 2]-D[2, 0], D[1, 0]-D[0, 1]]); r = about(ax, t*k)@r if 1e-5 < t < 3.13 else r if t <= 1e-5 else fix[b] if k > .5 else r
            Q[b], T[b] = r, o
        return Q, T
    def skin(s, X, W, Q, T):                                           # points X with weights W (n, bones)
        out = np.zeros_like(X)
        for k, b in enumerate(s.ord):
            w = W[:, k]
            i = w != 0
            if i.any(): out[i] += w[i, None]*((X[i]-s.H[b])@Q[b].T+T[b])
        return out
def slerp(a, b, k):
    a, b = norm(a), norm(b); c = np.clip(a@b, -1, 1); t = np.arccos(c)
    if t < 1e-4: return b
    if t > 3.1: m = norm(np.cross(a, [0, 1, 0])+1e-3); return slerp(a, m, 2*k) if k < .5 else slerp(m, b, 2*k-1)
    return (np.sin((1-k)*t)*a+np.sin(k*t)*b)/np.sin(t)
def clo(path, V):                                                      # clothes file fitted to the body V (still in decimetres): vertices, uvs, faces, uv faces
    rows, sc, on = [], {}, False
    for l in open(path):
        w = l.split()
        if not w or w[0][0] == '#': continue
        if w[0] in ('x_scale', 'y_scale', 'z_scale'): sc['xyz'.index(w[0][0])] = abs(V[int(w[1]), 'xyz'.index(w[0][0])]-V[int(w[2]), 'xyz'.index(w[0][0])])/float(w[3])
        elif w[0] == 'obj_file': o = obj(pathlib.Path(path).parent/w[1])
        elif w[0] == 'verts': on = True
        elif on and w[0].lstrip('-').isdigit(): rows.append(w)
        elif on and w[0] != 'material': on = False
    P = np.zeros((len(rows), 3)); s = A([sc.get(i, 1.) for i in range(3)]); I = np.zeros((len(rows), 3), int); K = np.zeros((len(rows), 3))
    for j, w in enumerate(rows):
        if len(w) == 1: I[j], K[j] = int(w[0]), (1, 0, 0); P[j] = V[int(w[0])]
        else: I[j], K[j] = [int(x) for x in w[:3]], [float(x) for x in w[3:6]]; P[j] = K[j]@V[I[j]]+(A([float(x) for x in w[6:9]])*s if len(w) >= 9 else 0)
    return P, *o[1:4], I, K
@functools.lru_cache(None)
def shown():                                                           # faces of the base mesh that may be seen: head, throat and hands; the trunk is never used
    V, T, F, FT, G = base(); u = T[FT].mean(1); c = V[F].mean(1); hand = (u[:, 0] > .36) & (u[:, 1] < .198) & (u[:, 0] < .764) & (abs(c[:, 0]) > 3.8); head = c[:, 1] > 5.55; return np.where((G == 'body') & (hand | (head & (abs(c[:, 0]) < .95))))[0], np.where((G == 'body') & hand)[0]
# ---- where the textures of the shown parts go: u0, v0, u1, v1 on the 2048 sheet -> left, top in pixels of a 1024 x 2048 sheet
ATLAS = dict(head=((.639, .147, .996, .820), (2, 2)), ear=((.010, .545, .153, .635), (735, 2)), throat=((.239, .849, .522, .976), (2, 1384)), hand=((.359, .009, .765, .199), (2, 1648)))
def atlas_uv(u, c):                                                    # u (n,4,2) on the sheet, c region names -> ours, v down
    o = np.empty_like(u)
    for k, ((a, b, d, e), (l, t)) in ATLAS.items(): i = c == k; o[i, :, 0] = ((u[i, :, 0]-a)*2048+l)/1024; o[i, :, 1] = ((e-u[i, :, 1])*2048+t)/2048
    return o
@functools.lru_cache(None)
def skin_faces():                                                      # shown faces with their region, without the inside of the mouth
    V, T, F, FT, G = base(); sh, hd = shown(); c = T[FT[sh]].mean(1); reg = np.where(np.isin(sh, hd), 'hand', np.where((c[:, 0] < .152) & (c[:, 1] > .54) & (c[:, 1] < .64), 'ear', np.where((c[:, 0] > .641) & (c[:, 1] > .149), 'head', 'throat'))); ok = ~((c[:, 0] > .753) & (c[:, 1] < .14)); return sh[ok], reg[ok]
# ---- poses
FINGERS = dict(flat=(4, 6, 4, 0), easy=(16, 24, 14, 8), loose=(26, 34, 22, 12), grip=(62, 78, 48, 30), fist=(78, 92, 60, 38), book=(38, 46, 26, 20))
class Pose:
    """One figure's pose: torso, legs and hands given as places; the arms are solved for. lean/bow in degrees forward, yaw/nod of the head (yaw to the right)."""
    def __init__(s, p, arms, legs=((.02, .05, -1), (.02, .05, -1)), shins=None, lean=0, side=0, twist=0, yaw=0, nod=0, sit=False, feet=(6, 6)):
        s.p = p; s.sit = sit; k = (p.V[:13380, 2].max()-p.V[:13380, 2].min())/1.75; s.k = k; aim, turn, fix = {}, {}, {}
        for b, w in (('spine04', .2), ('spine03', .3), ('spine02', .3), ('spine01', .2)): turn[b] = (s.axis(side, lean, twist), w*np.linalg.norm([side, lean, twist]))
        for b, w in (('neck01', .2), ('neck02', .25), ('head', .55)): turn[b] = (s.axis(0, nod-lean*.7, yaw), w*np.linalg.norm([nod-lean*.7, yaw]))
        for i, (c, y) in enumerate((('R', 1), ('L', -1))):
            t = A(legs[i], float)*(1, y, 1); q = A((shins or legs)[i], float)*(1, y, 1); aim['upperleg01.'+c] = aim['upperleg02.'+c] = t; aim['lowerleg01.'+c] = aim['lowerleg02.'+c] = q; fix['foot.'+c] = about([0, 0, 1], np.radians(y*feet[i]))
        if sit:                                                         # hips at the height of a chair: the thighs slope until the lower foot is on the floor
            z = [aim['upperleg01.'+c][2] for c in 'RL']; sh = {c: norm(aim['lowerleg01.'+c]) for c in 'RL'}; a, b = -.22, .55
            def drop(t):
                for i, c in enumerate('RL'):
                    th = norm(A([aim['upperleg01.'+c][0], aim['upperleg01.'+c][1], z[i]-t])); w = np.degrees(np.arccos(np.clip(th@sh[c], -1, 1))); q = slerp(sh[c], th, max(0, w-71)/w)      # a sharper knee would pinch the cloth behind it
                    for b_, v in (('upperleg01.', A([aim['upperleg01.'+c][0], aim['upperleg01.'+c][1], z[i]-t])), ('upperleg02.', A([aim['upperleg01.'+c][0], aim['upperleg01.'+c][1], z[i]-t])), ('lowerleg01.', q), ('lowerleg02.', q)): aim[b_+c] = v
                T = p.frames(aim, turn, fix=fix)[1]; return max(T['upperleg01.'+c][2]-T['foot.'+c][2] for c in 'RL')
            for _ in range(14): t = (a+b)/2; a, b = (t, b) if drop(t) < SEAT+.033 else (a, t)
        s.aim, s.turn, s.fix = aim, turn, fix; Q, T = p.frames(aim, turn, fix=fix); mid = (T['upperarm01.L']+T['upperarm01.R'])/2; s.T = T; s.mid = mid; s.hand = {}
        for i, (c, y) in enumerate((('R', 1), ('L', -1))):
            a = arms[i]
            if a is None: continue
            tgt, pole, fd, pn, curl = a; tgt = tgt(T, c) if callable(tgt) else mid+A(tgt, float)*(1, y, 1)*k; S = T['upperarm01.'+c]; l1 = np.linalg.norm(p.H['lowerarm01.'+c]-p.H['upperarm01.'+c]); l2 = np.linalg.norm(p.H['wrist.'+c]-p.H['lowerarm01.'+c])
            d = tgt-S; L = np.clip(np.linalg.norm(d), .05, (l1+l2)*.995); d = norm(d); x = (l1*l1-l2*l2+L*L)/(2*L); h = np.sqrt(max(l1*l1-x*x, 0)); po = A(pole, float)*(1, y, 1); po = norm(po-d*(po@d)); el = S+d*x+po*h; wr = S+d*L
            aim['upperarm01.'+c] = aim['upperarm02.'+c] = el-S; aim['lowerarm01.'+c] = aim['lowerarm02.'+c] = wr-el; w = p.H['wrist.'+c]; h0 = norm(p.H['finger3-1.'+c]-w); e = p.E['finger3-3.'+c]-w; n0 = norm(np.cross(p.H['finger2-1.'+c]-w, p.H['finger5-1.'+c]-w)); n0 = n0 if n0@(e-h0*(h0@e)) > 0 else -n0
            f = norm(A(fd, float)*(1, y, 1)) if fd is not None else norm(wr-el); n = A(pn, float)*(1, y, 1); n = norm(n-f*(f@n)); s.hand[c] = (wr, f, n); fr = lambda a, b: np.stack([a, b, np.cross(a, b)], 1); n0 = norm(n0-h0*(h0@n0)); fix['wrist.'+c] = fr(f, n)@fr(h0, n0).T
            g = FINGERS[curl]
            for j in range(2, 6):
                for q in range(1, 4): b = f'finger{j}-{q}.{c}'; ax = np.cross(norm(p.E[b]-p.H[b]), n0); turn[b] = (ax, g[q-1]*(1+.06*(j-3)))
            for q in range(1, 4): b = f'finger1-{q}.{c}'; ax = np.cross(norm(p.E[b]-p.H[b]), norm(n0+.5*norm(p.H['finger4-1.'+c]-p.H['finger2-1.'+c]))); turn[b] = (ax, g[3]*(.6 if q == 1 else 1))
    def axis(s, side, lean, yaw): v = A([side, lean, yaw], float); return v/max(np.linalg.norm(v), 1e-9)   # rolling to the right, forward, turning to the right
    def at(s, k=1.0): return s.p.frames(s.aim, s.turn, k=k, fix=s.fix)
OUT, BACK = (-.3, 1, -.3), (-1, .35, 0)
def hang(x=.03, o=.10): return ((x, .18+o, -.56), BACK, (.12, -.02, -1), (0, -1, 0), 'easy')
def pocket(): return ((.05, .225, -.47), (-1, .55, 0), (.45, -.2, -1), (-.3, -1, 0), 'easy')
def front(h=-.50, x=.21, y=.055): return ((x, y, h), (-.5, 1, -.3), (.15, -1, -.35), (-1, -.3, .1), 'easy')
def behind(y=.05): return ((-.165, y, -.49), (-.6, 1, 0), (-.05, -1, -.6), (-1, 0, .2), 'easy')
def thigh(f=.72, up=.085, y=-.02): return (lambda T, c: T['upperleg01.'+c]*(1-f)+T['lowerleg01.'+c]*f+A([0, (1 if c == 'R' else -1)*y, up]), (-.4, 1, 0), (1, -.25, -.12), (0, 0, -1), 'easy')
SEAT = .462                                                             # chairs, sofas and benches aboard are .43 to .50 high
SIT = dict(legs=((1, .10, -.05), (1, .10, -.05)), shins=((.10, .02, -1), (.10, .02, -1)), sit=True, feet=(8, 8))
