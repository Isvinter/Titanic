"""Textures of the sea -> Assets/gen: three tileable wave fields (slopes in R and G, mean square slope in B, 16 bit) whose mip levels turn waves too small to see into roughness, and foam (lace, blobs, streaks)."""
import pathlib, struct, zlib
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, map_coordinates
from scipy.spatial import cKDTree
O = pathlib.Path(__file__).resolve().parent.parent/'Assets/gen'; SPAN = .5              # slopes from -SPAN to SPAN
def png16(path, a):                                                    # Pillow writes no 16 bit colour
    a = (np.clip(a, 0, 1)*65535+.5).astype('>u2'); h, w, _ = a.shape; raw = b''.join(b'\0'+r.tobytes() for r in a); ck = lambda t, d: struct.pack('>I', len(d))+t+d+struct.pack('>I', zlib.crc32(t+d))
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+ck(b'IHDR', struct.pack('>IIBBBBB', w, h, 16, 2, 0, 0, 0))+ck(b'IDAT', zlib.compress(raw, 6))+ck(b'IEND', b''))
def waves(n, L, lo, hi, p, sd, aniso=.35):                             # random sea of wavelengths lo..hi m on a tile of L m, unit rms slope per axis; p: fall of the slope spectrum; waves run mostly along u
    q = np.random.default_rng(sd); k = np.fft.fftfreq(n, L/n)*2*np.pi; KX, KY = np.meshgrid(k, k); K = np.hypot(KX, KY); K[0, 0] = 1e9; lam = 2*np.pi/K
    s = np.where((lam > lo) & (lam < hi), K**-(1+p), 0)*(aniso+(1-aniso)*(KX/K)**2); f = np.fft.fft2(q.standard_normal((n, n)))*s; sx, sy = np.fft.ifft2(1j*KX*f).real, np.fft.ifft2(1j*KY*f).real; r = np.sqrt((sx**2+sy**2).mean()/2); h = np.fft.ifft2(f).real/r
    h -= .10*lo*0; return sx/r, sy/r, h
SETS = dict(wave_s=(2.9, .035, .9, .55, 1), wave_m=(27., .5, 9., .6, 2), wave_l=(230., 7., 75., .8, 3)); RMS = .11        # tile, shortest, longest wave, fall, seed; rms slope as stored
def cells(n, k, sd):                                                   # periodic Voronoi: distance to the nearest and the gap to the second nearest point, in mean cell sizes
    q = np.random.default_rng(sd).random((k*k, 2)); P = np.concatenate([q+[i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); y, x = np.mgrid[0:n, 0:n]/n; d, _ = cKDTree(P).query(np.stack([x.ravel(), y.ravel()], 1), k=2); d = d.reshape(n, n, 2)*k; return d[..., 0], d[..., 1]-d[..., 0]
def warp(a, s, amp, sd): r = np.random.default_rng(sd); n = len(a); w = [gf(r.standard_normal((n, n)), s, mode='wrap') for _ in '01']; w = [v/v.std()*amp for v in w]; y, x = np.mgrid[0:n, 0:n]; return map_coordinates(a, [y+w[0], x+w[1]], order=1, mode='grid-wrap')
def foam(n=1024):
    lace = np.zeros((n, n))
    for k, w, sd in ((9, 1., 1), (21, .8, 2), (47, .55, 3)): d, g = cells(n, k, sd); lace = np.maximum(lace, w*np.exp(-(warp(g, 18, 9, sd+10)/.13)**2)*(.55+.45*warp(d, 9, 5, sd+20)/.8))       # walls between bubbles
    r = np.random.default_rng(5); nz = lambda s, m=(1, 1): (lambda a: a/a.std())(gf(r.standard_normal((n, n)), (s*m[0], s*m[1]), mode='wrap')); blob = .5+.17*(nz(60)+.7*nz(24)+.5*nz(9)+.35*nz(3)); streak = .5+.17*(nz(10, (1, 9))+.7*nz(4, (1, 10))+.5*nz(1.6, (1, 8)))
    return np.clip(np.stack([.15*nz(2)*0+lace, blob, streak], -1), 0, 1)
if __name__ == '__main__':
    for name, (L, lo, hi, p, sd) in SETS.items(): sx, sy, h = waves(1024, L, lo, hi, p, sd); sx, sy = sx*RMS, sy*RMS; png16(O/f'{name}.png', np.stack([sx/SPAN/2+.5, sy/SPAN/2+.5, (sx**2+sy**2)/2/SPAN**2*4], -1)); print(name, 'height rms at slope 0.03: %.3f m' % (h.std()*.03))
    Image.fromarray((foam()*255+.5).astype('u1')).save(O/'seafoam.png')
