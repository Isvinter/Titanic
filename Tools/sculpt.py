"""Soft shapes from distance functions: capsules, ellipsoids and the like, melted together, meshed with surface nets. Points are (n,3) arrays in metres."""
import numpy as np
from meshlib import Mesh, norm
A = np.asarray
def cap(a, b, r0, r1=None):                                            # round cone from a to b
    a, b = A(a, float), A(b, float); r1 = r0 if r1 is None else r1; d = b-a; L = max(d@d, 1e-12)
    def f(p): t = np.clip((p-a)@d/L, 0, 1); return np.linalg.norm(p-a-t[:, None]*d, axis=1)-(r0+(r1-r0)*t)
    return f
def ell(c, r):                                                         # ellipsoid (good near the surface)
    c, r = A(c, float), A(r, float)
    def f(p): q = p-c; k0 = np.linalg.norm(q/r, axis=1); k1 = np.linalg.norm(q/r**2, axis=1); return np.where(k1 > 1e-9, k0*(k0-1)/np.maximum(k1, 1e-9), -r.min())
    return f
def chain(P, R): return melt(.0, *[cap(P[i], P[i+1], R[i], R[i+1]) for i in range(len(P)-1)])
def smin(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1) if k > 0 else (a < b)*1.; return b+(a-b)*h-(k*h*(1-h) if k > 0 else 0)
def melt(k, *F):                                                       # union with fillets of size k
    def f(p):
        d = F[0](p)
        for g in F[1:]: d = smin(d, g(p), k)
        return d
    return f
def cut(f, g, k=.0): return lambda p: -smin(-f(p), g(p), k)            # f without g
def both(f, g, k=.0): return lambda p: -smin(-f(p), -g(p), k)
def plane(n, d): n = norm(A(n, float)); return lambda p: p@n-d         # inside where n.p < d
def brick(c, h, r=.004):                                                # box with rounded edges
    c, h = A(c, float), A(h, float)-r
    def f(p): q = abs(p-c)-h; return np.linalg.norm(np.maximum(q, 0), axis=1)+np.minimum(q.max(1), 0)-r
    return f
def turn(f, M, t=(0, 0, 0)): M = A(M, float); t = A(t, float); return lambda p: f((p-t)@M)   # f moved by p -> M p + t
def folds(f, amp, fn): return lambda p: f(p)+amp*fn(p)                  # drapery: ripples on the surface
def net(m, f, lo, hi, h, mat, mat2=None, pick=None):                                         # surface nets; normals from the function itself
    lo, hi = A(lo, float), A(hi, float); n = np.ceil((hi-lo)/h).astype(int)+1; ax = [lo[i]+h*np.arange(n[i]) for i in range(3)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)
    D = np.concatenate([f(g) for g in np.array_split(G, max(1, len(G)//200000))]).reshape(n); S = D < 0; c = n-1; V = np.zeros((*c, 3)); W = np.zeros(c)
    for a in range(3):
        for i in range(2):
            for j in range(2):
                o = [0, 0, 0]; b, e = (a+1) % 3, (a+2) % 3; o[b], o[e] = i, j; q = list(o); q[a] = 1
                s0 = tuple(slice(o[k], o[k]+c[k]) for k in range(3)); s1 = tuple(slice(q[k], q[k]+c[k]) for k in range(3)); d0, d1 = D[s0], D[s1]; x = (d0 < 0) != (d1 < 0); t = np.where(x, d0/np.where(x, d0-d1, 1), 0)
                for k in range(3): V[..., k] += np.where(x, o[k]+(t if k == a else 0), 0)
                W += x
    on = W > 0; V[on] /= W[on][:, None]; V = lo+h*(V+np.stack(np.meshgrid(*[np.arange(k) for k in c], indexing='ij'), -1)); Q = []
    for a in range(3):
        b, e = (a+1) % 3, (a+2) % 3; s = [slice(1, c[k]) for k in range(3)]; s[a] = slice(0, c[a]); s0 = tuple(s); s[a] = slice(1, c[a]+1); s1 = tuple(s); x = S[s0] != S[s1]; I = np.argwhere(x); off = np.array([0, 0, 0]); off[b] = off[e] = 1; I = I+off
        inside = S[tuple(I.T)]; g = lambda db, de: V[tuple((I-np.eye(3, dtype=int)[b]*db-np.eye(3, dtype=int)[e]*de).T)]; q = np.stack([g(1, 1), g(0, 1), g(0, 0), g(1, 0)], 1); q[~inside] = q[~inside][:, ::-1]; Q.append(q)
    Q = np.concatenate(Q); P = Q.reshape(-1, 3); e = h*.4; N = np.stack([f(P+np.eye(3)[k]*e)-f(P-np.eye(3)[k]*e) for k in range(3)], -1); N = norm(N).reshape(-1, 4, 3)
    if pick is None: return m.quads(Q, mat, N)
    k = pick(Q.mean(1), N.mean(1)); m.quads(Q[~k], mat, N[~k]); return m.quads(Q[k], mat2, N[k])
