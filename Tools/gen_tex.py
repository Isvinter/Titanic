"""Own pattern textures (colour + normal) -> Assets/gen: riveted hull plating, Olympic-class linoleum, checker, trellis, water ripples, hull half-breadth mask."""
import json, pathlib
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
ROOT = pathlib.Path(__file__).resolve().parent.parent; O = ROOT/'Assets/gen'; O.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(3)
def save(n, a): Image.fromarray((np.clip(a, 0, 1)*255+.5).astype('u1')).save(O/f'{n}.png')
def normal(h, sx, sy=None):                                            # h in metres; sx metres per pixel; DirectX green
    sy = sy or sx; dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/(2*sx); dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))/(2*sy); n = np.stack([-dx, -dy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n*.5+.5
def noise(n, s, m='wrap'): a = gf(rng.standard_normal((n, n)), s, mode=m); return a/a.std()
N = 2048
# hull plating: tile 9 m x 3.6 m, in-and-out strakes 1.8 m high, plates 9 m long, double rivet rows
W, H = 9., 3.6; y, x = np.mgrid[0:N, 0:N]; X, Y = x/N*W, y/N*H; sx, sy = W/N, H/N
h = np.where((Y % 3.6) < 1.8, .014, 0.); h = gf(h, (1.2, 0), mode='wrap')
for yo, xo in ((0, 0.), (1.8, 4.5)): h += np.where((abs(((X-xo+W/2) % W)-W/2) < .11) & ((Y-yo) % 3.6 < 1.8), .008, 0)
P = [(px, yr) for yr in (.05, .13, 1.67, 1.75, 1.85, 1.93, 3.47, 3.55) for px in np.arange(.045, W, .09)]+[(xo+o, yo+q) for yo, xo in ((0, 0.), (1.8, 4.5)) for o in (-.07, .07) for q in np.arange(.2, 1.65, .09)]
for cx, cy in P:
    i0, i1, j0, j1 = int((cy-.03)/sy), int((cy+.03)/sy)+2, int((cx-.03)/sx), int((cx+.03)/sx)+2; ii, jj = np.arange(i0, i1) % N, np.arange(j0, j1) % N; yy, xx = np.meshgrid(np.arange(i0, i1)*sy-cy, np.arange(j0, j1)*sx-cx, indexing='ij'); h[np.ix_(ii, jj)] += .006*np.sqrt(np.clip(1-(xx**2+yy**2)/.018**2, 0, 1))
h += .0016*noise(N, 90)+.0002*noise(N, 8); save('hullplate_n', normal(h, sx, sy)); save('hullplate_c', np.repeat((.88+.05*noise(N, 60)+.025*noise(N, 4))[..., None], 3, 2)); save('hullplate_r', np.clip(.5+.05*noise(N, 40), 0, 1))
# linoleum tiles as in the first-class entrances: black octagons, white fields, red medallion; tile .9 m
M = 1024; y, x = np.mgrid[0:M, 0:M]/M*2-1; r = np.hypot(x, y); a = np.arctan2(y, x); red, blk, wht, buff = [np.array(c) for c in ((.33, .05, .04), (.025, .025, .028), (.72, .69, .60), (.50, .40, .24))]
c = np.ones((M, M, 3))*wht; sq = np.maximum(abs(x), abs(y)); di = abs(x)+abs(y); oc = np.maximum(sq, di/1.414)
def put(k, col): c[k] = col
put(oc < .86, blk); put(oc < .80, wht); put(oc < .60, buff); put(r < .5+.07*np.cos(8*a), red); put(r < .36+.05*np.cos(8*a), wht); put(r < .24+.03*np.cos(8*a+np.pi), blk); put(r < .13, buff); put(di > 1.55, red); put(di > 1.72, blk); put(sq > .985, blk)
g = noise(M, 1.2)*.02+noise(M, 20)*.02; c = gf(c, (.8, .8, 0), mode='wrap')*(1+g[..., None]); save('lino_tile_c', c); save('lino_tile_n', normal(gf(-.0008*(sq > .985), 1)+noise(M, 60)*.0003, .9/M)); save('lino_tile_r', .32+noise(M, 25)*.05+noise(M, 3)*.02)
k = np.floor((x+1)*2)+np.floor((y+1)*2); c = np.where((k % 2 == 0)[..., None], blk*1.4, wht)*(1+g[..., None]); ed = np.minimum(((x+1)*2) % 1, ((y+1)*2) % 1); save('tile_checker_c', c*np.where(ed < .02, .6, 1)[..., None]); save('tile_checker_n', normal(gf(-.001*(ed < .02), 1, mode='wrap'), 1.2/M)); save('tile_checker_r', .3+noise(M, 25)*.05)
# trellis: tile .5 m
u, v = (x+y)*2.5, (x-y)*2.5; sl = lambda t: abs((t % 1)-.5) < .16; t1, t2 = sl(u), sl(v); hh = np.where(t1, .012, 0)+np.where(t2, .008, 0); hh = gf(hh.astype(float), 1.5, mode='wrap'); save('trellis_n', normal(hh, .5/M)); save('trellis_c', np.where((t1 | t2)[..., None], np.array([.80, .79, .72]), np.array([.36, .37, .33]))*(1+g[..., None])); save('trellis_r', .55+0*x)
# ripples: two tileable normal maps from a random sea spectrum, tile 4 m
def ripple(n, L, kmin, kmax, slope, sd):
    q = np.random.default_rng(sd); k = np.fft.fftfreq(n, L/n)*2*np.pi; KX, KY = np.meshgrid(k, k); K = np.hypot(KX, KY); s = np.where((K > kmin) & (K < kmax), 1/np.maximum(K, 1e-3)**2.2, 0); f = np.fft.ifft2(s*np.exp(2j*np.pi*q.random((n, n)))).real; g = np.hypot(*np.gradient(f, L/n)).std(); return f*slope/g
save('ripple_n', normal(ripple(M, 4., 4, 90, .10, 5), 4/M)); save('swell_n', normal(ripple(M, 60., .25, 7, .05, 6), 60/M)); fo = ripple(M, 4., 6, 300, 1, 9); fo = (fo-fo.min())/np.ptp(fo); save('foam', np.repeat(np.clip((fo-.35)*2.2, 0, 1)[..., None], 3, 2))
# half-breadth of the hull as an image: u = x from -140..140 m, v = z 0..32 m, value = half breadth / 16 m (two 8-bit channels)
HL = json.loads((ROOT/'Data/hull.json').read_text()); xi, zi = np.linspace(-140, 140, 1024), np.linspace(0, 32, 256)
Y = np.array([np.interp(zi, HL['z'], r) for r in HL['half_breadth']]); Y = np.stack([np.interp(xi, HL['x'], Y[:, j], 0, 0) for j in range(len(zi))]); q = np.round(Y/16*65535).astype(int); Image.fromarray(np.stack([q >> 8, q & 255, q*0], -1).astype('u1')).save(O/'hullmask.png')
# stars: equirectangular 4096x2048 random field with Milky Way band; real bright stars are added from Data/stars.json if present
S = np.zeros((2048, 4096)); n = 9000; q = np.random.default_rng(12); ra, sd = q.random(n)*2*np.pi, q.uniform(-1, 1, n); mag = 6.5+np.log10(q.random(n))/.51; px, py = (ra/(2*np.pi)*4096).astype(int) % 4096, ((np.arccos(sd))/np.pi*2048).astype(int) % 2048
np.maximum.at(S, (py, px), np.clip(10**(-.4*(mag-1.0)), .004, 1)); S = np.sqrt(gf(S, .55, mode='wrap')*2.4)
lat, lon = np.meshgrid(np.linspace(np.pi/2, -np.pi/2, 2048), np.linspace(0, 2*np.pi, 4096), indexing='ij'); pole = np.array([np.cos(.47)*np.cos(3.37), np.cos(.47)*np.sin(3.37), np.sin(.47)]); b = np.arcsin(np.cos(lat)*np.cos(lon)*pole[0]+np.cos(lat)*np.sin(lon)*pole[1]+np.sin(lat)*pole[2]); cl = gf(np.random.default_rng(4).standard_normal((512, 1024)), 9, mode='wrap'); cl = np.array(Image.fromarray(cl/cl.std()).resize((4096, 2048), 3)); mw = np.exp(-(b/.17)**2)*(.10+.035*cl)
save('stars', np.stack([np.clip(S+mw*.92, 0, 1), np.clip(S+mw*.95, 0, 1), np.clip(S*1.03+mw, 0, 1)], -1));
print(sorted(p.name for p in O.iterdir()))
# ---- wear of all painted, wooden and metal surfaces (see base() in ue_materials.py): R cloudy variation, G oil runs, B smears of hands and cloths
w = .55*noise(1024, 70)+.35*noise(1024, 22)+.20*noise(1024, 6)+.12*noise(1024, 1.2); w = .5+.16*w/w.std(); r8 = np.random.default_rng(8); runs = np.zeros((1024, 1024))
for _ in range(230):                                                   # drops start at a joint and thin out downwards
    x0, y0, l, b, k = r8.integers(1024), r8.integers(1024), int(r8.gamma(2.2, 55)), r8.uniform(1.2, 4.5), r8.uniform(.35, 1); t = np.arange(l); xs = x0+np.cumsum(r8.normal(0, .10, l)); wd = b*(1-.55*t/max(l, 1)); a = k*(1-t/max(l, 1))**.7
    for d in range(-9, 10): runs[(y0+t) % 1024, (np.round(xs).astype(int)+d) % 1024] = np.maximum(runs[(y0+t) % 1024, (np.round(xs).astype(int)+d) % 1024], a*np.exp(-(d/wd)**2))
    yy, xx = np.ogrid[-14:15, -14:15]; runs[np.ix_((y0+np.arange(-14, 15)) % 1024, (x0+np.arange(-14, 15)) % 1024)] += .7*k*np.exp(-(xx**2+yy**2)/(2.2*b)**2)
pool = np.clip((noise(1024, 26)+.5*noise(1024, 9)-1.35)*.8, 0, 1); q = np.random.default_rng(9); sm = np.zeros((1024, 1024))
for a in range(0, 180, 15): f = np.fft.rfft2(q.standard_normal((1024, 1024))); ky, kx = np.meshgrid(np.fft.fftfreq(1024), np.fft.rfftfreq(1024), indexing='ij'); u, v = kx*np.cos(np.radians(a))+ky*np.sin(np.radians(a)), -kx*np.sin(np.radians(a))+ky*np.cos(np.radians(a)); z = np.fft.irfft2(f*np.exp(-(u*26)**2*20-(v*3)**2*20), (1024, 1024)); m_ = np.clip(noise(1024, 60)-.6, 0, 1); sm += z/z.std()*m_
save('wear', np.stack([w, np.clip(gf(runs, .7, mode='wrap')+pool*.55, 0, 1), .5+.13*sm/sm.std()], -1))
