"""Final hull: body-plan breadths (H&W plan via Halpern) + parametric ends/bilge from fit_hull.json, fine-tuned to hydrostatics."""
import json, pathlib, sys
import numpy as np
from scipy.interpolate import PchipInterpolator as P
from scipy.optimize import least_squares
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import fit_hull as F
FT = F.FT; ROOT = pathlib.Path(__file__).parent.parent; Zf = F.Z/FT; xf = 425 - F.X/FT       # ft aft of FP
base = np.array(json.loads((ROOT/'Data/hull.json').read_text())['half_breadth'])/FT if (ROOT/'Data/hull.json').exists() else None
st = np.array([35, 71, 106, 142, 177, 213, 248, 319, 425, 567, 638, 673, 708, 744, 779, 815.])
b12 = np.array([3.6, 11, 18, 25, 31, 37, 41, 46, 46.25, 46, 38, 33, 27, 20, 12, 5]); b32 = np.array([7, 14.8, 22.6, 30.1, 37, 42.4, 45, 46, 46.25, 46, 44.3, 41.8, 37.3, 30.3, 20.4, 8.9])
b60 = np.array([10.8, 20.7, 30, 36.5, 41.7, 44.4, 45.4, 46.25, 46.25, 46.25, 45, 44.3, 43, 40.9, 37, 29.6]); b72 = np.array([20, 32, 37.5, 41, 43, 45, 46, 46.25, 46.25, 46.25, 46, 45.5, 44.5, 43, 41.5, 37.5])
def param(p): return F.table(p)/FT
def build(par, q):
    """q: aft scale of the uncertain 12 ft line, fore scale, bilge fullness, aft and fore scale of the 32 ft line."""
    out = np.zeros_like(par); s = st > 425
    a12, a32 = np.minimum(b12*np.where(s, q[0], q[1]), 46.25), np.minimum(b32*np.where(s, q[3], q[4]), 46.25)
    for i, x in enumerate(xf):
        xc = np.clip(x, st[0], st[-1]); y = np.array([float(P(st, b)(xc)) for b in (a12, a32, b60, b72)]); y[1:] = np.maximum.accumulate(y)[1:]
        j = np.argmin(abs(xf-xc)); up = np.array([np.interp(z, Zf, par[j]) for z in (12, 32.25, 60, 72)])
        lo = par[j][Zf < 12]/max(np.interp(12, Zf, par[j]), .01); col = np.where(Zf < 12, 0, P([12, 32.25, 60, 72, 80], [*y, y[3]*1.0])(np.clip(Zf, 12, 80)))
        col[Zf < 12] = np.clip(lo, 0, 1)**q[2]*y[0]
        if x < st[0] or x > st[-1]: col = col*np.clip(par[i]/np.maximum(par[j], .05), 0, 1)          # ends keep the parametric stem/counter outline
        out[i] = np.clip(col, 0, 46.25)
    return out*FT
if __name__ == '__main__':
    p = np.array([98.561, 60.705, 2.125, 1.205, 70., 56.523, 0]); par = param(p); T = F.TARGET
    def resid(q):
        h = F.hydro(build(par, q), F.T0); return [(h['V']/T['V']-1)*80, (h['Awp']/T['Awp']-1)*40, (h['LCF']-T['LCF'])*1.0, (h['BM']/T['BM']-1)*40, (F.hydro(build(par, q), 34.25*FT)['LCB']+5.7*FT)*2, *(np.array(q)-1)*1.5]
    r = least_squares(resid, np.ones(5), bounds=(.8, 1.25), diff_step=1e-2, max_nfev=12); tab = build(par, r.x); h = F.hydro(tab, F.T0)
    print('scales', np.round(r.x, 3))
    for k in T: print(f'{k:4s} {h[k]:10.3f} target {T[k]:10.3f} {100*(h[k]/T[k]-1):+.2f}%')
    print('Cm %.3f  LCB@34.25ft %.2f ft (target -5.7)' % (h['Cm'], F.hydro(tab, 34.25*FT)['LCB']/FT))
    (ROOT/'Data/hull.json').write_text(json.dumps(dict(units='m', x=[round(v, 3) for v in F.X.tolist()], z=[round(v, 3) for v in F.Z.tolist()], half_breadth=np.round(tab, 4).tolist())))
    with open(ROOT/'Data/hull.txt', 'w') as f:
        f.write(f"{len(F.X)} {len(F.Z)}\n"+' '.join(f'{v:.3f}' for v in F.X)+'\n'+' '.join(f'{v:.3f}' for v in F.Z)+'\n'+'\n'.join(' '.join(f'{v:.4f}' for v in row) for row in tab)+'\n')
