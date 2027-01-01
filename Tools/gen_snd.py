"""All sounds are synthesised here (own work, no samples). Writes mono 48 kHz wav files to Assets/snd; names ending in _lp are seamless loops."""
import pathlib, wave
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
SR = 48000; OUT = pathlib.Path(__file__).resolve().parent.parent/'Assets/snd'; pi2 = 2*np.pi
def T(s): return np.arange(int(s*SR))/SR
def noise(s, q): return q.standard_normal(int(s*SR))
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, min(hi, SR*.49)], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def env(t, a, d): return np.minimum(1, t/a)*np.exp(-t/d)
def slow(s, f, q, lo=0, hi=1):                                         # smooth random control curve
    n = max(4, int(s*f)+3); x = np.interp(np.linspace(0, n-1, int(s*SR)), np.arange(n), q.random(n)); return lo+(hi-lo)*x
def loop(x, f=1.0):                                                    # crossfade the tail into the head
    k = int(f*SR); w = np.sin(np.linspace(0, np.pi/2, k)); y = x[:-k].copy(); y[:k] = y[:k]*w+x[-k:]*w[::-1]; return y
def modes(s, F, D, A, q): t = T(s); return sum(a*np.exp(-t/d)*np.sin(pi2*f*t+q.random()*6.28) for f, d, a in zip(F, D, A))
def room(x, s, q, bright=4000, wet=.35):
    t = T(s); ir = lp(noise(s, q)*np.exp(-t*6.9/s), bright); ir /= np.sqrt((ir**2).sum()); y = np.concatenate([x, np.zeros(len(ir))]); w = fftconvolve(x, ir); y[:len(w)] += wet*w; return y
def sweep(f): return np.sin(pi2*np.cumsum(f)/SR)
def bubbles(s, rate, q, lo=300, hi=1800):                              # rising sine blips: what makes water sound like water
    y = np.zeros(int(s*SR)+SR)
    for at in np.cumsum(q.exponential(1/rate, int(s*rate*1.3))):
        if at > s: break
        f0 = np.exp(q.uniform(np.log(lo), np.log(hi))); d = q.uniform(.006, .05)*(500/f0)**.5; t = T(d*6); b = np.exp(-t/d)*np.sin(pi2*(f0*t+f0*q.uniform(.5, 3)*t*t))*np.minimum(1, t/.001); i = int(at*SR); y[i:i+len(b)] += b*q.uniform(.1, 1)**2
    return y[:int(s*SR)]
def step(kind, q):
    s = .35; t = T(s); th = env(t, .002, .028)*np.sin(pi2*(95+q.uniform(-12, 12))*t)
    if kind == 'wood': x = th+.5*modes(s, [180, 310, 540, 890], [.05, .035, .02, .012], [1, .6, .35, .2], q)+.12*bp(noise(s, q), 800, 5000)*env(t, .002, .018)
    elif kind == 'carpet': x = .8*th+.25*bp(noise(s, q), 200, 1400)*env(t, .008, .04)
    elif kind == 'steel': x = .6*th+.5*modes(s, [240, 417, 733, 1290, 2110], [.16, .12, .08, .05, .03], [1, .8, .5, .35, .2], q)+.15*hp(noise(s, q), 2500)*env(t, .001, .008)
    elif kind == 'tile': x = .6*th+.4*modes(s, [620, 1480, 2900], [.012, .008, .005], [1, .6, .4], q)+.2*bp(noise(s, q), 1500, 7000)*env(t, .001, .012)
    else: s = .7; t = T(s); x = .5*bp(noise(s, q), 300, 4500)*env(t, .03, .11)*(1+.5*np.sin(pi2*11*t))+.7*bubbles(s, 60, q)*env(t, .04, .22)
    return x
def make(name):
    q = np.random.default_rng(abs(hash_(name))); g = .7
    if name.startswith('step_'): x = step(name.split('_')[1], q); g = .5
    elif name == 'engine_lp':                                          # reciprocating engines at 75 rpm, felt more than heard
        s = 9.6; t = T(s); b = 75/60; ph = (t*b) % 1; x = sum(np.exp(-((ph-c+.5) % 1-.5)**2/.004)*a for c, a in ((0, 1), (.25, .5), (.5, .8), (.75, .45)))*sweep(np.full(len(t), 41.)); x = 1.2*x+.5*lp(noise(s, q), 90)*3+.25*np.sin(pi2*30*t)*(1+.4*np.sin(pi2*b*t))+.10*bp(noise(s, q), 200, 700)*(1+.6*np.sin(pi2*2*b*t)); x = loop(x, 1.6)
    elif name == 'dynamo_lp': s = 6; t = T(s); x = sum(a*np.sin(pi2*f*t) for f, a in ((32, .8), (65, .7), (100, .35), (200, .18), (325, .09), (650, .05)))*(1+.1*np.sin(pi2*.5*t))+.25*bp(noise(s, q), 300, 1800); x = loop(x, 1)
    elif name == 'vent_lp': s = 9; x = loop(lp(noise(s, q), 420)*slow(s, .8, q, .7, 1)+.10*bp(noise(s, q), 900, 2400), 1.5); g = .35
    elif name == 'wind_lp':
        s = 12; x = loop(sum(bp(noise(s, q), f, f*1.5)*slow(s, .9, q)**2 for f in (160, 260, 430, 700, 1100)), 2); g = .6
    elif name == 'sea_lp': s = 12; x = loop(lp(noise(s, q), 500)*slow(s, .5, q, .3, 1)**2+.35*bp(noise(s, q), 600, 3500)*slow(s, .7, q)**3+.12*bubbles(s, 14, q, 250, 900), 2); g = .45
    elif name == 'rush_lp': s = 8; x = loop(1.1*lp(noise(s, q), 260)*slow(s, 3, q, .6, 1)+.8*bp(noise(s, q), 350, 3200)*slow(s, 6, q, .6, 1)+.35*bubbles(s, 220, q, 200, 1500), 1.2)
    elif name == 'gurgle_lp': s = 10; x = loop(bubbles(s, 26, q, 160, 900)+.25*lp(noise(s, q), 300)*slow(s, 1.5, q)**2, 1.5); g = .55
    elif name == 'under_lp': s = 10; x = loop(lp(noise(s, q), 110, 4)*4*slow(s, .6, q, .5, 1)+.3*lp(bubbles(s, 7, q, 120, 420), 600), 1.5); g = .6
    elif name == 'steam_lp': s = 8; x = loop(bp(noise(s, q), 180, 6500, 1)*slow(s, 5, q, .8, 1)+.8*lp(noise(s, q), 160)*slow(s, 4, q, .5, 1), 1.2); g = .8
    elif name == 'fire_lp': s = 8; c = (q.random(int(s*SR)) > .9997)*q.uniform(.2, 1, int(s*SR)); x = loop(lp(noise(s, q), 180)*2*slow(s, 4, q, .5, 1)+3*bp(fftconvolve(c, np.exp(-T(.01)/.0015))[:int(s*SR)], 900, 6000), 1.2); g = .5
    elif name == 'crowd_lp':                                           # murmur of many people far off: glottal pulses through wandering formants
        s = 14; n = int(s*SR); x = np.zeros(n)
        for _ in range(26):
            f = q.uniform(95, 230)*(1+.12*slow(s, 2.5, q, -1, 1)); src = lp((np.cumsum(f)/SR % 1)*2-1, 3000); syl = np.clip(np.sin(pi2*np.cumsum(slow(s, 1.2, q, 2.2, 5))/SR), 0, 1)*(slow(s, .5, q) > .45); syl = lp(syl, 14); a, b = q.uniform(350, 800), q.uniform(900, 2200); x += (bp(src, a*.85, a*1.2)+.6*bp(src, b*.9, b*1.12))*syl*q.uniform(.3, 1)
        x = loop(lp(room(x, 1.6, q, 2200, .9)[:n], 2400), 2); g = .4
    elif name == 'talk_lp':                                            # a handful of people talking low in the same room; no words to be made out
        s = 17; n = int(s*SR); x = np.zeros(n)
        for j in range(7):
            f = (q.uniform(95, 135) if j % 2 else q.uniform(170, 220))*(1+.10*slow(s, 3, q, -1, 1)); src = lp((np.cumsum(f)/SR % 1)*2-1, 3600); on = lp((slow(s, .45, q) > .52)*1., 6); syl = lp(np.clip(np.sin(pi2*np.cumsum(slow(s, 1.5, q, 2.6, 5.2))/SR), 0, 1)**.7*on, 16); k = slow(s, 4.5, q); y = np.zeros(n)
            for (a, b, w) in ((320, 2000, k < .33), (640, 1150, (k >= .33) & (k < .66)), (480, 850, k >= .66)): w = lp(w*1., 9); y += (bp(src, a*.85, a*1.2)+.5*bp(src, b*.9, b*1.1)+.12*bp(src, 2400, 3000))*w
            x += (y*syl+.10*bp(noise(s, q), 2500, 6500)*lp((slow(s, 5, q) > .84)*1., 18)*on)*q.uniform(.4, 1)
        x = loop(lp(room(x, .8, q, 3200, .45)[:n], 3800), 2); g = .4
    elif name.startswith('creak'):
        s = q.uniform(1.6, 3); t = T(s); r = slow(s, 5, q, 18, 75); p = np.cumsum(r)/SR; tick = np.diff(np.floor(p), prepend=0) > 0; F = q.uniform(260, 900)*np.array([1, 1.63, 2.41, 3.9]); ir = modes(.09, F, [.02, .014, .01, .006], [1, .7, .5, .3], q); x = room(fftconvolve(tick*slow(s, 4, q)**1.5, ir)[:len(t)]*np.sin(np.pi*t/s), .9, q); g = .5
    elif name.startswith('groan'):                                     # plating under stress
        s = q.uniform(4, 7); t = T(s); f = 48*2**(slow(s, .9, q, -.6, .9)); x = sum(sweep(f*k)*a for k, a in ((1, 1), (2.02, .6), (3.05, .5), (4.6, .3), (6.9, .16)))*slow(s, 3, q, .3, 1)+.5*bp(noise(s, q), 90, 500)*slow(s, 4, q)**2; x = room(np.tanh(1.6*x)*np.sin(np.pi*t/s)**.7, 3.2, q, 1800, .8); g = .75
    elif name == 'grind':                                              # iceberg along the plates: "like tearing calico" outside, a dull rumble below
        s = 8.5; t = T(s); r = noise(s, q); e = np.minimum(1, t/.6)*np.clip((s-t)/2.2, 0, 1); j = slow(s, 14, q)**2; x = 1.5*lp(r, 85)*4*slow(s, 6, q, .5, 1)+bp(r, 180, 900)*j*1.6+.5*bp(noise(s, q), 1200, 4200)*slow(s, 22, q)**3
        for _ in range(26): i = int(q.uniform(.2, s-1.2)*SR); m = modes(1, q.uniform(60, 420, 5), q.uniform(.05, .3, 5), q.random(5), q); x[i:i+len(m)] += m*q.uniform(.2, .9)
        x = room(np.tanh(x*e*.9), 2.4, q, 1500, .5)
    elif name == 'break':                                              # the hull parts
        s = 16; t = T(s); x = np.zeros(len(t))
        for k in range(130): i = int(min(s-2.2, q.gamma(2, 2.4))*SR); m = modes(2, np.exp(q.uniform(3.4, 6.9, 7)), q.uniform(.05, .6, 7), q.random(7), q)+2*env(T(2), .003, .12)*lp(noise(2, q), 220)*3; x[i:i+len(m)] += m*q.uniform(.1, 1)**2
        x = room(np.tanh(.8*(x+3*lp(noise(s, q), 70)*np.sin(np.pi*np.minimum(1, t/s))**.5*2)), 5, q, 1200, .6); g = .95
    elif name == 'fall': s = 5; t = T(s); x = room(np.tanh(sum(np.roll(env(t, .004, .3)*lp(noise(s, q), 400)*3, int(k*SR)) for k in (0, .35, .8, 1.3))+.8*bp(noise(s, q), 200, 2500)*env(t, .2, 1.2)), 3, q, 1500, .5); g = .9
    elif name == 'rocket': s = 9; t = T(s); w = bp(noise(s, q), 500, 5000)*np.minimum(1, t/.1)*np.exp(-t/1.6)*.5; b = np.zeros(len(t)); i = int(5.2*SR); m = env(T(3), .002, .35)*lp(noise(3, q), 260)*6; b[i:i+len(m)] = m; c = np.zeros(len(t)); i = int(5.7*SR); u = T(3); m = (q.random(len(u)) > .9985)*np.exp(-u/.8)*q.uniform(.3, 1, len(u)); c[i:i+len(m)] = m; x = room(w+b+2.5*bp(c, 1200, 6000), 3.5, q, 2500, .5); g = .85
    elif name.startswith('bell'): s = 3.5; f = 780 if name == 'bell' else 1150; x = modes(s, f*np.array([.5, 1, 1.19, 1.5, 2, 2.52, 3.03, 4.1]), [2.4, 1.5, 1.1, .8, .6, .4, .3, .18], [.5, 1, .6, .4, .5, .3, .22, .15], q)*np.minimum(1, T(s)/.001); g = .6
    elif name == 'telegraph': s = 2.2; x = sum(np.roll(modes(s, [1320, 2650, 4100, 5900], [.35, .22, .12, .06], [1, .6, .4, .2], q)*(T(s) > 0), int(k*SR)) for k in (0,)); x = sum(np.concatenate([np.zeros(int(k*SR)), x[:len(x)-int(k*SR)]]) for k in (0, .16, .32, .75, .91)); g = .5
    elif name == 'spark': s = 6; t = T(s); w = 60/(5*18); code = '-.-. --.- -..  -- --. -.--'; on = []; u = .065                                     # CQD MGY
    elif name == 'door': s = 1.1; t = T(s); x = np.zeros(len(t)); a = modes(.3, [240, 520, 1150, 2300], [.05, .03, .02, .01], [1, .7, .5, .3], q); b = modes(.5, [85, 150, 330, 610], [.09, .06, .04, .02], [1, .8, .4, .2], q); x[:len(a)] += .5*a; i = int(.42*SR); x[i:i+len(b)] += b; x += .05*bp(noise(s, q), 300, 900)*np.sin(np.pi*np.minimum(1, t/.45)); x = room(x, .6, q)
    elif name == 'wtdoor': s = 6; t = T(s); x = .4*bp(noise(s, q), 120, 900)*(t < 4.6)*slow(s, 20, q, .5, 1); m = modes(1.3, [52, 96, 171, 330, 640], [.5, .35, .25, .15, .1], [1, .9, .6, .4, .2], q)*2.5; i = int(4.6*SR); x[i:i+len(m)] += m[:len(x)-i]; x = room(x, 2.5, q, 1500, .5)
    elif name == 'splash': s = 1.8; t = T(s); x = bp(noise(s, q), 200, 5000)*env(t, .012, .22)+.9*bubbles(s, 130, q)*env(t, .08, .5)+env(t, .004, .07)*np.sin(pi2*70*t)
    elif name == 'switch': s = .16; x = np.zeros(int(s*SR)); [np.add.at(x, np.arange(len(y))+int(o*SR), a*y) for o, a in ((.004, 1.), (.021, .45)) for y in [(modes(.1, (1850, 3120, 5200), (.006, .004, .002), (1, .7, .4), q)+.5*hp(noise(.1, q), 2500)*env(T(.1), .0004, .002))]]; g = .4      # porcelain tumbler switch
    elif name == 'plunge':                                              # tens of tons go flat into the sea: the slap, the boom, the columns of water raining back
        s = 9; t = T(s); x = 2.2*lp(noise(s, q), 90)*3*env(t, .03, .9)+1.3*bp(noise(s, q), 120, 3200)*env(t, .02, .55)+.9*bp(noise(s, q), 500, 6000)*np.exp(-((t-1.9)/1.1)**2)*slow(s, 30, q, .4, 1)+.5*bp(noise(s, q), 300, 2200)*np.exp(-((t-3.8)/2.2)**2)*slow(s, 12, q, .3, 1)+.4*bubbles(s, 90, q)*np.clip((t-.6)/2, 0, 1)*np.exp(-t/4); x = room(np.tanh(x), 3, q, 2200, .4); g = .9
    elif name == 'crash':                                              # crockery and glass going over
        s = 3; x = np.zeros(int(s*SR)+SR)
        for _ in range(90): i = int(min(s-.6, q.gamma(1.6, .35))*SR); m = modes(.4, np.exp(q.uniform(7.2, 9.1, 5)), q.uniform(.008, .08, 5), q.random(5), q); x[i:i+len(m)] += m*q.uniform(.1, 1)
        x = room(x, 1, q, 7000, .3); g = .6
    elif name == 'thud': s = .8; x = room(modes(s, [70, 128, 240, 410], [.1, .07, .04, .025], [1, .8, .5, .3], q)+.4*lp(noise(s, q), 700)*env(T(s), .002, .03), .7, q)
    elif name == 'breath_lp': s = 5.2; t = T(s); a = np.clip(np.sin(pi2*t/2.6), 0, 1)**1.3; b = np.clip(-np.sin(pi2*t/2.6), 0, 1)**1.6; x = bp(noise(s, q), 500, 2600)*a*.6+bp(noise(s, q), 300, 1500)*b; g = .3
    elif name == 'pickup': s = .5; x = bp(noise(s, q), 700, 4000)*env(T(s), .02, .07)+.5*modes(s, [330, 495], [.1, .1], [.5, .4], q); g = .35
    if name == 'spark':                                                # 1912 rotary gap: a musical, hissing note
        on = np.zeros(len(t)); p = .4
        for ch in code:
            if ch == ' ': p += 3*u; continue
            d = u if ch == '.' else 3*u; on[int(p*SR):int((p+d)*SR)] = 1; p += d+u
        x = lp(on, 250)*(np.tanh(5*np.sin(pi2*500*t))*.35+.65*bp(noise(s, q), 900, 7000)*(.5+.5*np.sin(pi2*500*t))); g = .3
    x = hp(np.tile(x, 2), 22)[len(x):] if name.endswith('_lp') else hp(x, 22); x = x/np.abs(x).max()*g
    if not name.endswith('_lp'): k = min(len(x)//4, 2400); x[-k:] *= np.linspace(1, 0, k)
    with wave.open(str(OUT/f'{name}.wav'), 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x, -1, 1)*32767).astype('<i2').tobytes())
    seam = abs(x[0]-x[-1]) if name.endswith('_lp') else 0; return name, round(len(x)/SR, 2), round(float(np.sqrt((x**2).mean())), 3), round(float(seam), 3), bool(np.isfinite(x).all())
def hash_(s):
    h = 1469598103
    for c in s: h = (h ^ ord(c))*16777619 % 2**32
    return h
NAMES = ['engine_lp', 'dynamo_lp', 'vent_lp', 'wind_lp', 'sea_lp', 'rush_lp', 'gurgle_lp', 'under_lp', 'steam_lp', 'fire_lp', 'crowd_lp', 'talk_lp', 'breath_lp', 'grind', 'break', 'fall', 'rocket', 'bell', 'bell_small', 'telegraph', 'spark', 'door', 'wtdoor', 'splash', 'plunge', 'crash', 'thud', 'pickup', 'switch',
    *[f'creak{i}' for i in range(5)], *[f'groan{i}' for i in range(4)], *[f'step_{k}_{i}' for k in ('wood', 'carpet', 'steel', 'tile', 'water') for i in range(4)]]
if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(12) as P: R = list(P.map(make, NAMES))
    for r in R:
        if r[2] < .003 or r[3] > .15 or not r[4] or r[0].endswith('_lp'): print(*r)
    print(len(R), 'sounds')
