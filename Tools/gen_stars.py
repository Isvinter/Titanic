"""The sky of the night as it was: the stars of the Yale Bright Star Catalogue (Data/stars.npz: right ascension and declination 2000 with the proper motion taken back to 1912, magnitude, B-V), the planets of 15 April 1912 and the Milky Way.
-> build/mesh/env_stars.tmesh in equatorial axes of 1912, mirrored in y for Unreal; TitanicSea turns it with the hour. Run with --sky it lists what stood where."""
import json, pathlib, sys
import numpy as np
from meshlib import Mesh
ROOT = pathlib.Path(__file__).resolve().parent.parent; A = np.asarray; R = 22000; D = np.radians
JD = 2419507.5+(2+40/60)/24                                            # 15 April 1912, 2.40 h Greenwich: twenty to twelve on board
LAT, LON = 41.77, -49.95
def unit(ra, de): return np.stack([np.cos(D(de))*np.cos(D(ra)), np.cos(D(de))*np.sin(D(ra)), np.sin(D(de))], -1)
def radec(v): return np.degrees(np.arctan2(v[..., 1], v[..., 0])) % 360, np.degrees(np.arcsin(v[..., 2]/np.linalg.norm(v, axis=-1)))
def precess(v, jd=JD):                                                 # mean equator of 2000 -> that of the date
    t = (jd-2451545)/36525; z_, z, th = [D(p/3600) for p in (2306.2181*t+.30188*t*t, 2306.2181*t+1.09468*t*t, 2004.3109*t-.42665*t*t)]; rz = lambda a: A([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]]); ry = A([[np.cos(th), 0, -np.sin(th)], [0, 1, 0], [np.sin(th), 0, np.cos(th)]])
    return v@(rz(-z)@ry@rz(-z_)).T
# a, e, i, L, long. of perihelion, node at 2000 and their change per century (Standish, good to a few minutes of arc 1800-2050); magnitude at 1 AU from sun and earth
ELEM = dict(Mercury=((.38709927, .20563593, 7.00497902, 252.25032350, 77.45779628, 48.33076593), (.00000037, .00001906, -.00594749, 149472.67411175, .16047689, -.12534081), -.4), Venus=((.72333566, .00677672, 3.39467605, 181.97909950, 131.60246718, 76.67984255), (.00000390, -.00004107, -.00078890, 58517.81538729, .00268329, -.27769418), -4.4),
    Earth=((1.00000261, .01671123, -.00001531, 100.46457166, 102.93768193, 0), (.00000562, -.00004392, -.01294668, 35999.37244981, .32327364, 0), 0), Mars=((1.52371034, .09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891), (.00001847, .00007882, -.00813131, 19140.30268499, .44441088, -.29257343), -1.5),
    Jupiter=((5.20288700, .04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909), (-.00011607, -.00013253, -.00183714, 3034.74612775, .21252668, .20469106), -9.4), Saturn=((9.53667594, .05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448), (-.00125060, -.00050991, .00193609, 1222.49362201, -.41897216, -.28867794), -8.9))
def helio(n, t):
    e0, d, _ = ELEM[n]; a, e, i, L, w, o = A(e0)+A(d)*t; M = D((L-w+180) % 360-180); E = M
    for _ in range(12): E -= (E-e*np.sin(E)-M)/(1-e*np.cos(E))
    x, y = a*(np.cos(E)-e), a*np.sqrt(1-e*e)*np.sin(E); w, o, i = D(w-o), D(o), D(i); c, s = np.cos, np.sin
    return A([(c(w)*c(o)-s(w)*s(o)*c(i))*x+(-s(w)*c(o)-c(w)*s(o)*c(i))*y, (c(w)*s(o)+s(w)*c(o)*c(i))*x+(-s(w)*s(o)+c(w)*c(o)*c(i))*y, s(w)*s(i)*x+c(w)*s(i)*y])
def planets(jd=JD):                                                    # name -> (unit vector, equator of 2000; magnitude)
    t = (jd-2451545)/36525; E = helio('Earth', t); ep = D(23.43928); out = {}
    for n in ELEM:
        if n == 'Earth': continue
        P = helio(n, t); g = P-E; r, d = np.linalg.norm(P), np.linalg.norm(g); out[n] = (A([g[0], np.cos(ep)*g[1]-np.sin(ep)*g[2], np.sin(ep)*g[1]+np.cos(ep)*g[2]])/d, ELEM[n][2]+5*np.log10(r*d))
    return out
def sidereal(jd=JD): return (280.46061837+360.98564736629*(jd-2451545)+LON) % 360
def horizon(v, jd=JD):                                                 # azimuth from north over east, altitude; v of the date
    th, ph = D(sidereal(jd)), D(LAT); a, b = np.cos(th)*v[..., 0]+np.sin(th)*v[..., 1], np.sin(th)*v[..., 0]-np.cos(th)*v[..., 1]; n, e, u = np.cos(ph)*v[..., 2]-np.sin(ph)*a, -b, np.sin(ph)*v[..., 2]+np.cos(ph)*a; return np.degrees(np.arctan2(e, n)) % 360, np.degrees(np.arcsin(u))
def milkyway(w=2048, h=1024):                                          # surface brightness over the equatorial sphere of 1912
    from scipy.ndimage import gaussian_filter as gf
    ra, de = np.meshgrid((np.arange(w)+.5)/w*360, 90-(np.arange(h)+.5)/h*180); v = unit(ra, de); pole, cen = precess(unit(192.8595, 27.1283)), precess(unit(266.4050, -28.9362)); third = np.cross(pole, cen); b = np.degrees(np.arcsin(v@pole)); l = np.degrees(np.arctan2(v@third, v@cen)); q = np.random.default_rng(7)
    def noise(s, k):                                                   # clouds on the sphere: noise in space, so that no seam shows
        N = gf(q.standard_normal((s, s, s)), 1.1, mode='wrap'); N /= N.std(); p = (v*.5+.5)*(s/k); from_ = np.floor(p).astype(int); f = p-from_; f = f*f*(3-2*f); o = 0
        for c in np.ndindex(2, 2, 2): o = o+np.prod(np.where(A(c) == 1, f, 1-f), -1)*N[tuple(np.moveaxis((from_+c) % s, -1, 0))]
        return o
    n1, n2, n3 = noise(40, 1.6), noise(80, 1.3), noise(160, 1.1); cloud = .55*n1+.35*n2+.22*n3; band = np.exp(-(np.abs(b+1)/(7.5+5*np.exp(-(l/32)**2)+1.5*n1))**1.35)
    along = .30+.95*np.exp(-(l/38)**2)+.52*np.exp(-((l-76)/20)**2)+.18*np.exp(-((l+75)/22)**2)+.10*np.exp(-((np.abs(l)-180)/40)**2); rift = np.exp(-((b-2.2-.03*l)/(2.6+.8*n2))**2)*np.clip(1-np.abs(l-28)/62, 0, 1)**.5
    return np.clip(band*along*(1+.38*cloud)*(1-.72*np.clip(rift*(1+.5*n2), 0, 1)), 0, 1.6)/1.6
def starmap(V, mag, w=4096, h=2048):                                   # the brighter stars spread on the equatorial sphere, for their images in the sea; root of a quarter of the brightness
    I = np.zeros((h, w)); ra, de = radec(V)
    for a, d, m in zip(ra, de, mag):
        if m > 4.6: continue
        x, y = a/360*w, (90-d)/180*h; sy = .85; sx = min(sy/max(np.cos(D(d)), .02), w/8); X = np.arange(int(x-4*sx), int(x+4*sx)+2); Y = np.arange(max(0, int(y-5)), min(h, int(y+6))); np.add.at(I, np.ix_(Y, X % w), 10**(-.4*(m-1)*.62)*np.exp(-((Y+.5-y)/sy)[:, None]**2/2-((X+.5-x)/sx)[None]**2/2))
    return np.sqrt(np.clip(I/4, 0, 1))
def catalogue(): S = np.load(ROOT/'Data/stars.npz')['stars'].astype(float); P = planets(); V = np.concatenate([unit(S[:, 0], S[:, 1]), [p[0] for p in P.values()]]); return precess(V), np.r_[S[:, 2], [p[1] for p in P.values()]], np.r_[S[:, 3], [dict(Mars=1.5, Jupiter=.8, Saturn=1.0).get(n, .8) for n in P]], [None]*len(S)+list(P)
if __name__ == '__main__':
    V, mag, bv, names = catalogue()
    if '--sky' in sys.argv:
        az, al = horizon(V); print(f'sidereal time on board {sidereal()/15:.2f} h; {int(((al > 0) & (mag < 6)).sum())} stars to magnitude 6 above the horizon')
        for i in [i for i in np.argsort(mag)[:60] if al[i] > -5][:26]+list(range(len(V)-5, len(V))): ra, de = radec(V[i]); print(f'{names[i] or "":8s} mag {mag[i]:5.2f}  ra {ra/15:5.2f} h  dec {de:6.1f}  azimuth {az[i]:5.0f}  altitude {al[i]:5.1f}')
        sys.exit()
    V = V*[1, -1, 1]; u = np.cross(V, [0, 0, 1.]); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(u, V); r = (D(.075)+D(.060)*10**(-.4*np.clip(mag-1, -2, 6)*.5))[:, None]*R; Q = np.stack([V*R+(a*u+b*w)*r for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1); k = np.clip(np.round((mag+2.5)*6), 0, 63); c = np.clip(np.round((bv+.3)*6), 0, 15)
    U = np.stack([np.stack([2*k+a, 2*c+b], -1) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], 1); m = Mesh(); m.quads(Q, 'stars', N=-V, U=U)      # corner of the disc in the fractions, magnitude and colour in the whole parts
    a, d = np.linspace(0, 360, 97), np.linspace(-90, 90, 49); G = unit(*np.meshgrid(a, d))*[1, -1, 1]*(R+400); m.grid(G, 'milkyway', np.stack(np.meshgrid(a/360, .5-d/180), -1)); m.write(ROOT/'build/mesh/env_stars.tmesh', nanite=False, nocoll=True)
    from PIL import Image
    I = milkyway(); Image.fromarray((np.sqrt(I)*255).astype('u1')).save(ROOT/'Assets/gen/milkyway.png'); Image.fromarray((starmap(catalogue()[0], mag)*255).astype('u1')).save(ROOT/'Assets/gen/starmap.png'); print(f'{len(V)} stars, sidereal time at the impact {sidereal():.3f} deg')
