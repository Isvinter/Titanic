"""Laid decks and painted steel of our own making -> Assets/gen/{deckplank,floorplank,paint,bulkhead}_{c,n,r}.png. Paint is neutral (tinted by the material): brush marks, runs; the bulkhead has rivets beside every stiffener (.9 m, as in gen_mesh.dress) and one lapped seam. Decks: narrow pine planks running fore and aft (image x = along), payed seams, staggered butts, dowels over the beams. SIZE: metres per tile, along and across."""
SIZE = dict(deckplank=(8.128, 2.032), floorplank=(8.128, 1.92), paint=(1.2, 1.2), bulkhead=(1.8, 1.8))
if __name__ == '__main__':
    import pathlib; import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as gf
    O = pathlib.Path(__file__).resolve().parent.parent/'Assets/gen'; O.mkdir(parents=True, exist_ok=True); M = 2048
    def make(name, n, seam, col, var, pitch, seed):
        rng = np.random.default_rng(seed); L, W = SIZE[name]; ax, ay = L/M, W/M; pw = W/n; Y, X = np.mgrid[0:M, 0:M].astype(float); xm, ym = (X+.5)*ax, (Y+.5)*ay
        N = lambda sx, sy: (lambda a: a/a.std())(gf(rng.standard_normal((M, M)), (sy/ay, sx/ax), mode='wrap'))   # sigma in metres along, across
        k = np.floor(ym/pw).astype(int) % n; v = ym/pw-np.floor(ym/pw); beam = L/9; butt = (rng.permutation(np.arange(n)*5 % 9)+0)*beam; tone = rng.normal(0, 1, (n, 3)); off = rng.uniform(-9, 9, n); flat = rng.uniform(.3, 1, n)
        d = np.minimum(v, 1-v)*pw; db = abs((xm-butt[k]+L/2) % L-L/2); edge = np.minimum(d, np.maximum(0, db-(0 if seam > .003 else .0025)))                # distance to the nearest seam or butt
        warp = N(.5, .02)*.5+N(.14, .008)*.25; ring = np.sin(2*np.pi*((v-.5+off[k]*.02)*(4+6*flat[k])+warp*flat[k]*1.3+off[k])); ring = np.sign(ring)*abs(ring)**.7     # year rings cut lengthwise
        fib = N(.10, .0006)*.6+N(.03, .0011)*.4; stain = N(.5, .25); wear = N(1.2, .05)
        c = np.array(col)*np.ones((M, M, 3)); c *= (1+var*.55*tone[k][..., :1]+var*.055*tone[k]); c *= (1+.055*ring+.045*fib+.03*stain+.02*wear)[..., None]; c = c*(1-.05*np.clip(ring, 0, 1)[..., None]*np.array([0, .4, 1.]))
        h = .00012*fib+.00016*ring-.0009*np.exp(-(d/.006)**2)                                                 # rounded plank edges
        bx = (xm+beam/2) % beam-beam/2; bi = np.floor((xm+beam/2)/beam).astype(int) % 9; side = np.where((bi+k) % 2, .3, .7); r = np.hypot(bx, (v-side)*pw); plug = np.clip(.5-(r-.0085)/.0016, 0, 1); rim = np.exp(-((r-.0088)/.0011)**2)
        pt = rng.normal(0, .07, (n, 9))[k, bi]; c = c*(1+(plug*(pt-.05))[..., None])*(1-.35*rim[..., None]); h -= .0003*rim
        s = np.clip(.5-(edge-seam/2)/.0012, 0, 1)[..., None]; c = c*(1-s)+np.array(pitch)*(1+.15*N(.02, .003)[..., None])*s; h -= .0011*s[..., 0]*(1 if seam > .003 else .8); c *= (1-.16*np.exp(-(edge/.010)**2))[..., None]
        ro = np.clip(.66+.04*fib+.04*stain-.03*ring, .3, .95)*(1-s[..., 0])+(.42 if seam > .003 else .8)*s[..., 0]
        dx, dy = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/(2*ax), (np.roll(h, -1, 0)-np.roll(h, 1, 0))/(2*ay); q = np.stack([-dx, -dy, np.ones_like(h)], -1); q /= np.linalg.norm(q, axis=-1, keepdims=True)
        for e, a in (('c', c), ('n', q*.5+.5), ('r', ro)): Image.fromarray((np.clip(a, 0, 1)*255+.5).astype('u1')).save(O/f'{name}_{e}.png')
    make('deckplank', 16, .0055, (.655, .565, .435), .085, (.075, .068, .062), 3); make('floorplank', 16, .0016, (.70, .555, .37), .075, (.16, .10, .06), 9)
    def steel(name, seed, rivets):
        rng = np.random.default_rng(seed); L = SIZE[name][0]; a = L/M; Y, X = (np.mgrid[0:M, 0:M]+.5)*a
        def N(sx, sy): q = gf(rng.standard_normal((M, M)), (sy/a, sx/a), mode='wrap'); return q/q.std()
        brush = N(.0011, .035)*.6+N(.0022, .08)*.4; peel = N(.0035, .0035); h = .000030*brush+.000022*peel+.00025*N(.12, .12); c = 1+.012*N(.2, .2)+.010*N(.03, .12); ro = .42+.035*peel+.03*brush+.03*N(.1, .1)
        if rivets:
            per = lambda d, p: (d+p/2) % p-p/2; pitch = .09; H = np.zeros((M, M)); rad = .0125; ring = np.zeros((M, M))
            def row(du, dv): r = np.hypot(du, dv); q = np.clip(1-(r/rad)**2, 0, 1); return .0062*q**.75, np.exp(-((r-rad*1.02)/.0022)**2)
            for o in (-.055, .055): d, e = row(per(X-o, .9), per(Y-(.02 if o > 0 else .065), pitch)); H = np.maximum(H, d); ring = np.maximum(ring, e)
            lap = per(Y-.75, L); plate = .007/(1+np.exp(-(lap)/.0009))*(lap < .4)*(lap > -.4)*np.clip((.4-lap)/.35, 0, 1)      # upper plate over the lower one, eased out over the rest of the sheet
            for o in (.03, .075): d, e = row(per(X-(.045 if o > .05 else 0), pitch), per(Y-.75-o, L)); near = abs(per(X, .9)) > .10; H = np.maximum(H, d*near); ring = np.maximum(ring, e*near)
            h = h+gf(H, .0008/a, mode='wrap')+gf(plate, .0006/a, mode='wrap'); c = c*(1-.22*ring)*(1-.30*np.exp(-((lap+.0012)/.0018)**2)); run = gf(ring*(rng.random((M, M)) < .35), (.05/a, .003/a), mode='wrap'); run = np.roll(run/max(run.max(), 1e-9), int(.05/a), 0); c = c[..., None]*(1-.05*run[..., None]*np.array([.4, .8, 1.3]))
        else: c = c[..., None]*np.ones(3)
        dx, dy = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/(2*a), (np.roll(h, -1, 0)-np.roll(h, 1, 0))/(2*a); q = np.stack([-dx, -dy, np.ones_like(h)], -1); q /= np.linalg.norm(q, axis=-1, keepdims=True)
        for e, v in (('c', c*.96), ('n', q*.5+.5), ('r', ro)): Image.fromarray((np.clip(v, 0, 1)*255+.5).astype('u1')).save(O/f'{name}_{e}.png')
    steel('paint', 5, False); steel('bulkhead', 6, True); print(len(SIZE), 'surfaces')
