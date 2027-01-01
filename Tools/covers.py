"""Blankets thrown back from the beds that were slept in (shapes: bed_sim.py, Data/covers.npz). Each belongs to a bed and lies at its place; while somebody sleeps there the game takes it away (TitanicFolk)."""
import functools, pathlib
import numpy as np
from meshlib import Mesh
from bedding import _up
ROOT = pathlib.Path(__file__).resolve().parent.parent; A = np.asarray
# bed: [(shape, height of the mattress, cloth)], lower berth first
COVERS = dict(bed_brass2=[('brass', .56, 'blanket')], bed_brass3=[('brass', .56, 'blanket')], bed_single2=[('single', .56, 'blanket_red')], berth_box2=[('berth', .55, 'blanket')], berth3=[('berth', .47, 'blanket')], berth4=[('berth', .47, 'blanket'), ('berth', 1.50, 'blanket_red')],
    bunk2=[('bunk', .46, 'wool_grey')], bunk3=[('bunk', .46, 'blanket_red'), ('bunk', 1.36, 'wool_grey')], bunk4=[('bunk', 1.36, 'blanket_red')])
COUNT = dict(brass=4, single=2, berth=4, bunk=4); KINDS = {(k, round(z*100), c) for b in COVERS.values() for k, z, c in b}
def name(k, z, c, i): return f'cover_{k}_{round(z*100)}_{c.split("_")[-1]}_{i}'
def of(bed, x, y): return [name(k, z, c, (int(round(x*37))+int(round(y*53))+n*3) % COUNT[k]) for n, (k, z, c) in enumerate(COVERS.get(bed, ()))]      # which ones lie on the bed at x, y
@functools.lru_cache(None)
def shapes(): return np.load(ROOT/'Data/covers.npz')
def high(n, x, y, r=.10):                                               # how high something the size of a hat lies on blanket n at x, y
    _, k, z, _, i = n.split('_'); Q = shapes()[k+i].astype(float).reshape(-1, 3); Q = Q[np.hypot(Q[:, 0]-x, Q[:, 1]-y) < r]; return float(np.percentile(Q[:, 2], 90))+.006+int(z)/100 if len(Q) > 12 else 0
def cover(k, z, c, i):
    Q = shapes()[f'{k}{i}'].astype(float)+[0, 0, z]; m = Mesh(); nx, ny = Q.shape[:2]; f = not _up(Q); du, dv = np.gradient(Q, axis=0), np.gradient(Q, axis=1); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2, keepdims=True)+1e-9; N = N if np.median(N[..., 2]) > 0 else -N; uv = np.stack(np.meshgrid(np.arange(ny)*.022, np.arange(nx)*.022), -1)
    up = lambda G: bool(np.cross(G[nx-3, ny//2+1]-G[nx-3, ny//2], G[nx-2, ny//2]-G[nx-3, ny//2])[2] < 0); f = not up(Q)
    m.grid(Q+N*.005, c, uv, flip=f); m.grid(Q-N*.005, 'linen', uv, flip=not f); [m.tube(e, .0058, c, 6) for e in (Q[0], Q[:, 0], Q[:, -1])]; return m                        # the sheet went with it: linen on the under side
LIB = {name(k, z/100, c, i): (functools.partial(cover, k, z/100, c, i), 0, 0, (0, 0), 0) for k, z, c in sorted(KINDS) for i in range(COUNT[k])}
if __name__ == '__main__':
    __import__('props').write(LIB)
