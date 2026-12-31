"""Counter stern: deck outlines traced from The Shipbuilder 1911, plates V-VII (half breadths in feet), faired into the body-plan table above the waterline.
refine(X, Z, table) -> finer table with the counter; tip(v) -> aft end of the hull, v = height above the level deck lines (sheer taken off)."""
import json, pathlib
import numpy as np
from scipy.interpolate import PchipInterpolator as P
FT = .3048; ZD = json.loads((pathlib.Path(__file__).parent.parent/'Data/rooms.json').read_text())['decks']
def sheer(x): x = np.asarray(x, float); return 1.52*np.maximum(0, (-x-30)/99.5)**2
FTS = [700, 720, 740, 760, 780, 790, 800, 810, 820, 830, 840]                # feet aft of the forward perpendicular; then up to the tip
LINE = dict(F=([42.8, 41.2, 38.6, 35.0, 30.9, 28.2, 25.4, 21.3, 17.0, 12.5, 7.8, 4.2, 0], [848, 852.5]),
            E=([42.6, 41.4, 39.8, 37.6, 34.6, 32.8, 30.8, 28.2, 25.1, 20.6, 14.5, 11.0, 7.1, 0], [844, 848, 853]),
            D=([43.6, 42.8, 41.8, 40.6, 39.5, 38.7, 37.8, 36.7, 35.3, 33.6, 31.6, 29.6, 26.3, 22.7, 18.8, 13.0, 0], [848, 856, 862, 866.5, 870, 872.8]),
            C=([44.4, 43.8, 42.9, 41.8, 41.1, 40.2, 39.2, 38.0, 36.6, 35.2, 33.3, 31.6, 28.9, 25.9, 21.6, 14.6, 0], [847.5, 857, 864, 870, 874.6, 877.3]),
            B=([44.6, 44.0, 43.1, 42.0, 41.2, 40.2, 39.3, 38.1, 37.0, 35.7, 34.0, 32.0, 29.6, 27.0, 23.6, 17.0, 0], [850, 858.5, 865.5, 871.5, 875.8, 878.6]))
KEYS = list(LINE); VK = np.array([ZD[k] for k in KEYS]); TIP = np.array([LINE[k][1][-1] for k in KEYS])
_v = np.array([0, ZD['G'], ZD['F'], ZD['E'], ZD['E']+.9, ZD['E']+1.9, ZD['D'], ZD['D']+1.2, ZD['C'], ZD['B'], ZD['B']+3]); _t = np.array([849, 850.5, 852.5, 853.2, 858.5, 866.5, 872.8, 875.3, 877.3, 878.6, 878.7])
_tip = P(_v, _t)
def tip(v): return _tip(np.clip(v, 0, _v[-1]))                              # feet
def _line(k):
    y, t = LINE[k]; x = np.array(FTS+t, float); s = np.sqrt(np.maximum(0, x[-1]-x)); f = P(s[::-1], np.array(y, float)[::-1]); return lambda d: f(np.sqrt(np.maximum(0, d)))  # over the root of the distance from the tip: round ends stay round
F_ = [_line(k) for k in KEYS]
def column(x, Z, base):
    """One station: monotone curve through the fitted form below the waterline and the traced deck lines above; every deck line is stretched to end at the profile."""
    ft = 425-x/FT; V = Z-sheer(x); b = lambda v: np.interp(v, V, base)/FT; w = np.clip((ft-690)/70, 0, 1); w = w*w*(3-2*w); out = np.array(base, float)
    for i in np.where(V > 7.2)[0]:
        T = float(tip(V[i])); u = np.clip((ft-700)/max(T-700, 1), 0, 1); up = [float(f((1-u)*(t-700))) for f, t in zip(F_, TIP)]; lo = [b(6.), b(7.2), b(8.4)]
        up[0] = max(lo[-1], .55*up[0]+.45*min(b(VK[0]), up[0])) if ft < 846 else up[0]; kn = np.maximum.accumulate(np.array(lo+up)); y = float(P(np.array([6., 7.2, 8.4, *VK]), kn)(min(V[i], VK[-1])))
        out[i] = 0 if ft >= T else (base[i]/FT+(y-base[i]/FT)*w)*FT
    return np.maximum(0, out)
def refine(X, Z, tab):
    """The offset table with stations and water lines fine enough for the round end."""
    X, Z, tab = map(np.asarray, (X, Z, tab)); e = (425-np.array([850, 851.5, 853, 854.5, 856, 858, 860, 862, 864, 866, 868, 869.5, 871, 872.2, 873.2, 874.3, 875.3, 876.2, 877, 877.6, 878.1, 878.45, 878.65, 878.75]))*FT
    XN = np.unique(np.round(np.concatenate([X[X > (425-848)*FT], e]), 3)); ZN = np.unique(np.round(np.concatenate([Z, np.arange(15, 21, .25)]), 3))
    A = np.stack([np.interp(ZN, Z, r) for r in tab]); A = np.stack([np.interp(XN, X, A[:, k]) for k in range(len(ZN))], 1); return XN, ZN, np.stack([column(x, ZN, r) if x < (425-690)*FT else r for x, r in zip(XN, A)])
