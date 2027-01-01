"""Printed and written paper: cells of the atlas drawn by gen_papers.py, laid on slightly curled sheets."""
import numpy as np
from meshlib import *
W, H = 4096, 4096
RECT = dict(news=(0, 0, 1100, 1500), menu1=(1100, 0, 1740, 1000), menu3=(1740, 0, 2380, 1000), letter1=(2380, 0, 3020, 900), letter2=(3020, 0, 3660, 900), tele=(1100, 1000, 2000, 1640), music=(2000, 1000, 2860, 2048), sil0=(2860, 900, 3160, 1300), sil1=(3160, 900, 3460, 1300), sil2=(3460, 900, 3760, 1300), sil3=(3760, 900, 4060, 1300), envelope=(2860, 1300, 3560, 1740), postcard=(3560, 1300, 4096, 1640), calendar=(1100, 1640, 1500, 2048), ship=(1500, 1640, 2000, 2000), log=(3660, 0, 4096, 900), telegram2=(2860, 1740, 3480, 2048), orders=(0, 1500, 540, 2040), card=(545, 1500, 1085, 2040), notice1=(3484, 1744, 3788, 2048), notice2=(3792, 1744, 4096, 2048),
    chart=(0, 2048, 2900, 4080), steam=(2900, 2048, 3300, 2448), vacuum=(3300, 2048, 3700, 2448), baro=(2900, 2448, 3300, 2848), volts=(3300, 2448, 3700, 2848), revs=(2900, 2848, 3300, 3248), deckplan=(2900, 3280, 4096, 4080))
def dial(m, name, c, r, n=48):                                         # round face of the atlas looking to +x, upright
    a, b, e, d = RECT[name]; f = lambda y, z: ((a+(e-a)*(.5-y*.496))/W, (b+(d-b)*(.5-z*.496))/H); t = np.linspace(0, 2*np.pi, n+1); m.tris([[c, (c[0], c[1]+r*np.cos(p), c[2]+r*np.sin(p)), (c[0], c[1]+r*np.cos(q), c[2]+r*np.sin(q))] for p, q in zip(t, t[1:])], 'papers', None, [[f(0, 0), f(np.cos(p), np.sin(p)), f(np.cos(q), np.sin(q))] for p, q in zip(t, t[1:])])
def aspect(n): a, b, c, d = RECT[n]; return (d-b)/(c-a)
def sheet(m, name, w, M=None, t=(0, 0, 0), curl=0., bow=0., back='paper', part=(0., 1.), n=9, thick=.0004, z=None):
    """Sheet lying in the x-y plane, reader at +x: text runs along -y (left-handed world), top edge towards -x, width w; curl lifts the corners, bow arches it, part = shown stretch from top to bottom."""
    a, b, c, d = RECT[name]; h = w*aspect(name)*(part[1]-part[0]); e = .004; U = np.linspace(0, 1, n); G, T = [], []
    for v in U:
        G.append([(-h/2+h*v, w/2-w*u, (z(u, v) if z else 0)+curl*((2*u-1)**2*(2*v-1)**2)**1.0+bow*(1-(2*v-1)**2)) for u in U]); vv = part[0]+(part[1]-part[0])*v; T.append([((a+(c-a)*(e+(1-2*e)*u))/W, (b+(d-b)*(e+(1-2*e)*vv))/H) for u in U])
    g = Mesh(); G = A(G); g.grid(G[::-1], 'papers', U=A(T)[::-1]); g.grid(G-[0, 0, thick], back)
    N = g.arrays()[1]
    if N[:1, 0, 2].mean() < 0: g = Mesh(); g.grid(G[::-1], 'papers', U=A(T)[::-1], flip=True); g.grid(G-[0, 0, thick], back, flip=True)
    return m.add(g, M, t)
