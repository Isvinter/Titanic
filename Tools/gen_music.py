"""The ship's band: two pieces long in the public domain (Johann Strauss, By the Beautiful Blue Danube, 1867; Lowell Mason's tune Bethany, 1856, for 'Nearer, My God, to Thee'), set for two violins, viola and cello
and played by synthesised bowed strings. Own work, no samples -> Assets/snd/band_*_lp.wav"""
import numpy as np, wave
from gen_snd import SR, OUT, bp, lp, hp, pi2, slow, fftconvolve
from scipy.signal import lfilter
def midi(n): return 440*2**((n-69)/12)
def body(x, kind):                                                      # resonances of the wooden box
    F = dict(violin=((285, 9, 1.0), (460, 11, 1.1), (560, 12, .8), (980, 6, .7), (1500, 5, .5), (2700, 3, .8)), viola=((225, 8, 1.0), (350, 9, 1.0), (620, 8, .8), (1100, 5, .6), (2200, 3, .5)), cello=((98, 7, 1.0), (175, 8, 1.1), (270, 8, .8), (520, 6, .6), (1000, 4, .5), (1900, 3, .35)))[kind]; y = .28*x
    for f, q, g in F: w = pi2*f/SR; a = np.sin(w)/(2*q); y = y+g*lfilter([a, 0, -a], [1+a, -2*np.cos(w), 1-a], x)
    return y
def voice(notes, kind, q, total, vib=1., gain=1., short=False):         # notes: (start s, length s, midi, loudness); one player
    f = np.zeros(int(total*SR)); a = np.zeros(len(f)); n = len(f); t = np.arange(n)/SR; f[:] = midi(notes[0][2]); pos = 0
    for s, d, m, v in notes:
        s += q.normal(0, .010); i, j = max(0, int(s*SR)), min(n, int((s+d)*SR)); u = t[i:j]-s
        if j <= i: continue
        glide = np.exp(-np.maximum(u, 0)/.018); old = f[i-1] if i else midi(m); fm = midi(m+q.normal(0, .035)); f[i:] = fm; f[i:j] = fm+(old-fm)*glide*(abs(old-fm)/fm < .6); dv = np.clip((u-.16)/.35, 0, 1)*vib; f[i:j] *= 1+.0042*dv*np.sin(pi2*(5.5+q.normal(0, .25))*u+q.random()*6)
        e = np.minimum(1, np.maximum(u, 0)/(.022 if short else .060))**.8*(np.exp(-np.maximum(u, 0)/.16) if short else 1)*np.clip((d-u)/(.05 if short else .075), 0, 1)**.7*(1+.10*np.sin(np.pi*np.clip(u/max(d, .1), 0, 1))); a[i:j] = np.maximum(a[i:j], v*e)
    f *= 1+.0012*(slow(total, 3, q)[:n]-.5); ph = pi2*np.cumsum(f)/SR; x = np.zeros(n); top = f.min()
    for k in range(1, int(min(40, 9500/top))+1): x += np.sin(k*ph+.3*np.sin(k))/k**1.05*(k*f < 11000)
    bow = bp(q.standard_normal(n), 1800, 7000)*.045; x = (x*(1+.05*(slow(total, 25, q)[:n]-.5))+bow)*lp(a, 30, 1); return gain*body(x, kind)
CH = dict(D=(2, 6, 9), D7=(2, 6, 9, 0), G=(7, 11, 2), A7=(9, 1, 4, 7), Em=(4, 7, 11), C=(0, 4, 7), Am=(9, 0, 4), D6=(2, 6, 9))
def below(m, ch, lo, skip=2): return next((x for x in range(m-skip, lo-1, -1) if x % 12 in CH[ch]), lo)
def hymn(q):
    b = 60/63; G = [('B4', 2, 'G'), ('A4', 1, 'D7'), ('G4', 1, 'G'), ('G4', 1, 'C'), ('E4', 1, 'C'), ('E4', 2, 'C'), ('D4', 2, 'G'), ('G4', 1, 'G'), ('B4', 1, 'G'), ('A4', 4, 'D')]; H = G[:6]+[('D4', 2, 'G'), ('F#4', 1, 'D7'), ('A4', 1, 'D7'), ('G4', 4, 'G')]; M = [('D5', 2, 'G'), ('E5', 1, 'C'), ('D5', 1, 'G'), ('D5', 1, 'G'), ('B4', 1, 'G'), ('D5', 2, 'G'), ('D5', 2, 'G'), ('E5', 1, 'C'), ('D5', 1, 'G'), ('D5', 1, 'G'), ('B4', 1, 'G'), ('A4', 2, 'D7')]; V = []; t = .6
    for verse in range(2):
        for n, d, c in G+H+M+H: V.append((t, d*b, note(n)+12*(verse == 1 and False), c, .78+.16*(d >= 2)+(.10 if n in ('D5', 'E5') else 0))); t += d*b*(1.0 if d < 4 else 1.10)
        t += 2.4
    total = t+.5; L = [V]; v1 = [(s, d*.985, m+12, v) for s, d, m, c, v in V]; v2 = [(s, d*.98, below(m+12, c, 60, 3), v*.8) for s, d, m, c, v in V]; va = [(s, d*.98, below(below(m+12, c, 60, 3), c, 52, 3), v*.8) for s, d, m, c, v in V]
    ce = [(s, d*.98, next(x for x in range(43 if CH[c][0] >= 7 else 48, 62) if x % 12 == CH[c][0]), v*.95) for s, d, m, c, v in V]; return total, [(v1, 'violin', 1.), (v2, 'violin', .62), (va, 'viola', .62), (ce, 'cello', .85)], False
def note(s): return dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)[s[0]]+(1 if '#' in s else 0)+12*(int(s[-1])+1)
def waltz(q):
    B = '''D4 F#4 A4|A4 - A5|A5 . F#5|F#5 . D4|D4 F#4 A4|A4 - A5|A5 . G5|G5 . C#4|C#4 E4 B4|B4 - B5|B5 . G5|G5 . C#4|C#4 E4 B4|B4 - B5|B5 . F#5|F#5 . D4|D4 F#4 A4|D5 - D6|D6 . A5|A5 . D4|D4 F#4 A4|D5 - D6|D6 . B5|B5 . E4|E4 G4 B4|B4 - -|- G#4 A4|F#5 - -|- D5 F#4|F#4 - E4|B4 - A4|D4 - .'''.split('|')
    C = 'D D D D D D A7 A7 A7 A7 A7 A7 A7 A7 D D D D D D D D7 G G Em Em A7 D D A7 A7 D'.split(); beat = .345; v1, v2, va, ce = [], [], [], []; t = .5; v1.append((t, beat*.9, note('D4')+12, .7)); t += beat
    for rep in range(2):
        for k, (bar, c) in enumerate(zip(B, C)):
            w = 1.0+(.10 if k % 4 == 3 else 0); N = bar.split(); bt = beat*w*(1.16 if k > 28 else 1); ts = [t, t+bt*.94, t+bt*1.97]      # the second beat a little early, as in Vienna
            for i, n in enumerate(N):
                if n in '.-': 
                    if n == '-' and v1 and (i > 0 or k > 0): s, d, m, v = v1[-1]; v1[-1] = (s, ts[i]+bt*.95-s, m, v)
                    continue
                echo = int(n[-1]) >= 5 and k < 24 and not (n == 'D5' and i == 0); v1.append((ts[i], bt*(.42 if echo else .97), note(n)+(0 if echo else 12 if rep == 0 else 0), .55 if echo else .9)) if True else 0
            r = next(x for x in range(38 if CH[c][0] < 9 else 43, 56) if x % 12 == CH[c][0 if k % 2 == 0 else 2 if len(CH[c]) > 2 else 0]); ce.append((ts[0], bt*.9, r, .95))
            for i in (1, 2): v2.append((ts[i], bt*.5, below(70, c, 55, 0), .62)); va.append((ts[i], bt*.5, below(64, c, 48, 0), .62))
            t += 3*bt
        t += beat*.0
    return t+1.2, [(v1, 'violin', 1.), (v2, 'violin', .55), (va, 'viola', .6), (ce, 'cello', .9)], True
def play(name, piece, seed):
    q = np.random.default_rng(seed); total, parts, dance = piece(q); y = np.zeros(int(total*SR))
    for i, (N, kind, g) in enumerate(parts): x = voice(N, kind, np.random.default_rng(seed*10+i), total, 1., g, dance and i in (1, 2, 3)); y[:len(x)] += x/np.sqrt((x**2).mean()+1e-9)*g
    s = .9; t = np.arange(int(s*SR))/SR; ir = lp(q.standard_normal(len(t))*np.exp(-t*6.9/s), 3800); ir /= np.sqrt((ir**2).sum()); w = fftconvolve(y, ir)[:len(y)]; y = hp(y+.22*w, 70); y *= .55/np.quantile(abs(y), .999); y = np.tanh(y); k = int(.3*SR); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k)
    with wave.open(str(OUT/f'{name}.wav'), 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y, -1, 1)*32000).astype('<i2').tobytes())
    print(name, round(total, 1), 's rms', round(float(np.sqrt((y**2).mean())), 3))
if __name__ == '__main__': OUT.mkdir(parents=True, exist_ok=True); play('band_waltz_lp', waltz, 3); play('band_hymn_lp', hymn, 5)
