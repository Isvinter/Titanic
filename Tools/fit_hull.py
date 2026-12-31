"""Fit a parametric Titanic hull to the known hydrostatics and write Data/hull.json (offset table, metres)."""
import json, pathlib
import numpy as np
from scipy.optimize import least_squares
FT = 0.3048
B, LPP = 92.5*FT, 850*FT
LEN_FWD, LEN_AFT = 429.0*FT, -453.75*FT      # stem head / counter stern relative to amidships (LOA 882.75 ft)
T0 = 32.25*FT
Z = np.concatenate([np.linspace(0, 2, 9), np.linspace(2.5, 12, 20), np.linspace(12.75, 23.25, 15)])
X = np.unique(np.concatenate([np.linspace(LEN_AFT, -100, 20), np.linspace(-100, 100, 41), np.linspace(100, LEN_FWD, 24)]))

def ends(z, p):
    """Fore and aft extent of the hull at height z (stem rake, cruiser-less counter stern)."""
    fwd = LPP/2 - 0.35 + (z-T0)*0.085 - 4.0*np.clip(1-z/2.2, 0, 1)**2
    aft_low = -LPP/2 + 0.3
    k = np.clip((z-9.2)/(17.0-9.2), 0, 1)
    aft = aft_low + (LEN_AFT-aft_low)*k**0.75
    return np.minimum(fwd, LEN_FWD), aft

def half(x, z, p):
    ent, run, pe, pr, vb, vs, xm = p
    fwd, aft = ends(z, p)
    zr = np.clip(z/T0, 0, 1.9)
    # parallel middle body shrinks towards the keel -> U/V sections
    lf = np.where(zr < 1, ent + vb*np.clip(1-zr, 0, None)**1.5, ent - 0.22*ent*np.clip(zr-1, 0, .8)/.8)
    la = np.where(zr < 1, run + vs*np.clip(1-zr, 0, None)**1.3, run - 0.45*run*np.clip(zr-1, 0, .8)/.8)
    sf = np.clip((x-(fwd-lf))/lf, 0, 1); sa = np.clip(((aft+la)-x)/la, 0, 1)
    y = np.where(sf > 0, (1-sf**pe)**1.15, 1.0)*np.where(sa > 0, (1-sa**pr)**1.05, 1.0)
    r = 0.27*T0*1.0                                    # bilge
    bil = np.where(z < r, 1-(r-np.sqrt(np.clip(r*r-(r-np.minimum(z, r))**2, 0, None)))/(B/2)*1.0, 1.0)
    return np.where((x > fwd) | (x < aft), 0, y*bil*B/2)

def table(p):
    return half(X[:, None], Z[None, :], p)

def hydro(tab, T, trim=0.0):
    """trim > 0: deeper aft, metres over LPP."""
    zz = np.linspace(0, 1, 60)
    A = np.zeros(len(X)); M = np.zeros(len(X)); Y = np.zeros(len(X))
    for i, x in enumerate(X):
        t = T - trim*x/LPP
        z = zz*t; y = np.interp(z, Z, tab[i])
        A[i] = 2*np.trapezoid(y, z); M[i] = 2*np.trapezoid(y*z, z); Y[i] = np.interp(t, Z, tab[i])
    V = np.trapezoid(A, X); Aw = 2*np.trapezoid(Y, X)
    return dict(V=V, LCB=np.trapezoid(A*X, X)/V, KB=np.trapezoid(M, X)/V, Awp=Aw,
                LCF=2*np.trapezoid(Y*X, X)/Aw, BM=2/3*np.trapezoid(Y**3, X)/V, Cm=A.max()/(B*T))

TARGET = dict(V=48300*35*FT**3, Awp=59889*FT**2, LCF=-10*FT, KB=17.47*FT, BM=20.86*FT)
def resid(p):
    tab = table(p); h = hydro(tab, T0); h2 = hydro(tab, 34.25*FT)
    return [(h['V']/TARGET['V']-1)*60, (h['Awp']/TARGET['Awp']-1)*40, (h['LCF']-TARGET['LCF'])*2,
            (h['KB']/TARGET['KB']-1)*15, (h['BM']/TARGET['BM']-1)*25, (h2['LCB']+5.7*FT)*3]
if __name__ == '__main__':
    r = least_squares(resid, [100, 95, 1.9, 2.0, 25, 40, 0], bounds=([50, 50, 1.1, 1.1, 0, 0, -1], [128, 128, 4, 4, 70, 75, 1]), diff_step=1e-3)
    tab = table(r.x); h = hydro(tab, T0)
    print('params', np.round(r.x, 3))
    for k, v in h.items(): print(f'{k:4s} {v:10.3f}', f'target {TARGET[k]:10.3f}  {100*(v/TARGET[k]-1):+.2f}%' if k in TARGET else '')
    print('LCB@34.25ft', hydro(tab, 34.25*FT)['LCB']/FT, 'ft (target -5.7)')
    out = pathlib.Path(__file__).parent.parent/'Data/hull.json'
    out.write_text(json.dumps(dict(units='m', x=[round(v, 3) for v in X.tolist()], z=[round(v, 3) for v in Z.tolist()],
                                   half_breadth=np.round(tab, 4).tolist())))
