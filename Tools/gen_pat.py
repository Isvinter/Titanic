"""Pattern textures of our own design for linoleum, carpets, wallpaper, silk and moulded ceilings -> Assets/gen/<name>_{c,n,r}.png. All tileable. SIZES: metres per tile (read by ue_materials.py)."""
SIZES = dict(lino_hall2=.92, lino_smoke=1.1, lino_dining2=.76, axm_green=1.3, axm_red=1.3, axm_rose=1.15, paper_rose=.46, paper_green=.44, paper_blue=.44, paper_gold=.36, damask_red=.7, damask_green=.7, damask_gold=.7, ceil_orn=1.5, strapwork=1.2, lino_red=.6, lino_green=.6, lino_blue=.6, lino_corr=.8)
if __name__ == '__main__':
    import pathlib; import numpy as np; from PIL import Image, ImageDraw; from scipy.ndimage import gaussian_filter as gf
    O = pathlib.Path(__file__).resolve().parent.parent/'Assets/gen'; O.mkdir(parents=True, exist_ok=True); M = 1024; rng = np.random.default_rng(21); C = lambda *a: np.array(a, float)
    y, x = np.mgrid[0:M, 0:M]/M; fx = lambda ox, oy: (((x-ox+.5) % 1)-.5, ((y-oy+.5) % 1)-.5); pi = np.pi
    def noise(s): a = gf(rng.standard_normal((M, M)), s, mode='wrap'); return a/a.std()
    def on(d, soft=.0016): return np.clip(.5-d/soft/2, 0, 1)                                # mask of d < 0
    def lay(c, k, col): return c*(1-k[..., None])+col*k[..., None]
    def save(n, c, h=None, r=.4, grain=.03):
        c = c*(1+(noise(1.1)*.5+noise(24)*.5)[..., None]*grain); Image.fromarray((np.clip(c, 0, 1)*255+.5).astype('u1')).save(O/f'{n}_c.png'); sx = SIZES[n]/M; h = np.zeros((M, M)) if h is None else h
        dx, dy = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/(2*sx), (np.roll(h, -1, 0)-np.roll(h, 1, 0))/(2*sx); q = np.stack([-dx, -dy, np.ones_like(h)], -1); q /= np.linalg.norm(q, axis=-1, keepdims=True); Image.fromarray(((q*.5+.5)*255+.5).astype('u1')).save(O/f'{n}_n.png')
        Image.fromarray((np.clip(r+noise(30)*.03+noise(2)*.015+0*x, 0, 1)*255+.5).astype('u1')).save(O/f'{n}_r.png')
    def polar(ox, oy): X, Y = fx(ox, oy); return np.hypot(X, Y), np.arctan2(Y, X), X, Y
    def octa(X, Y): return np.maximum(np.maximum(abs(X), abs(Y)), (abs(X)+abs(Y))/1.414)
    seam = lambda w: on(np.minimum(np.minimum(x, 1-x), np.minimum(y, 1-y))-w)
    blk, crm, buf, red, grn, blu, brn = C(.035, .035, .04), C(.62, .57, .45), C(.45, .33, .17), C(.30, .055, .04), C(.07, .15, .09), C(.05, .09, .17), C(.17, .09, .05)
    # second-class entrance: cream octagons with red and green stars, dark lozenges at the corners
    r, a, X, Y = polar(.5, .5); c = np.ones((M, M, 3))*brn; o = octa(X, Y); c = lay(c, on(o-.47), crm); c = lay(c, on(abs(o-.415)-.012), red); c = lay(c, on(r-(.27+.055*np.cos(8*a))), grn); c = lay(c, on(r-(.215+.045*np.cos(8*a))), crm); c = lay(c, on(r-(.15+.035*np.cos(8*a+pi))), red); c = lay(c, on(r-.06), buf)
    r, a, X, Y = polar(0, 0); c = lay(c, on(abs(X)+abs(Y)-.15), buf); c = lay(c, on(abs(X)+abs(Y)-.10), blk); save('lino_hall2', c, None, .36)
    # smoking room: blue and red tiles with interlaced squares, buff ground
    c = np.ones((M, M, 3))*buf*.9
    for (ox, oy), m1, m2 in (((.25, .25), blu, red), ((.75, .75), blu, red), ((.75, .25), red, blu), ((.25, .75), red, blu)):
        r, a, X, Y = polar(ox, oy); s1, s2 = np.maximum(abs(X), abs(Y)), (abs(X)+abs(Y))/1.414; in_ = on(s1-.242); st = np.minimum(np.maximum(s1, 0)-.165, s2-.165); c = lay(c, in_*on(s1-.236), m1); c = lay(c, in_*on(abs(s1-.215)-.006), crm); c = lay(c, on(st), crm); c = lay(c, on(st+.014), m2); c = lay(c, on(r-(.085+.022*np.cos(8*a))), buf); c = lay(c, on(r-(.05+.012*np.cos(4*a))), blk)
    save('lino_smoke', c, None, .34)
    # second-class dining saloon: small red and cream parquetry
    r, a, X, Y = polar(.5, .5); c = np.ones((M, M, 3))*red; k = np.floor((x+y)*4) % 2 == np.floor((x-y)*4) % 2; c = lay(c, k*1., crm*.92); d1, d2 = abs(((x+y)*4+.5) % 1-.5), abs(((x-y)*4+.5) % 1-.5); c = lay(c, on(np.minimum(d1, d2)-.05, .02), blk)
    for ox, oy in ((0, 0), (.5, .5), (.25, .25), (.75, .75), (.25, .75), (.75, .25), (0, .5), (.5, 0)): r, a, X, Y = polar(ox, oy); c = lay(c, on(np.maximum(abs(X), abs(Y))-.036), buf)
    save('lino_dining2', c, None, .36)
    # Axminster carpets: ogee trellis of leaves with large blooms, half-drop
    def bloom(c, ox, oy, s, cols, h):
        r, a, X, Y = polar(ox, oy); lf = on(r-s*(.62+.38*np.cos(8*a+pi/8*0))*(1+.10*np.cos(16*a)), .004); c = lay(c, lf, cols[0]); vein = on(abs(np.sin(4*a))*r-.004, .004)*lf*(r > s*.35); c = lay(c, vein, cols[0]*.55)
        for k, (q, n, ph) in enumerate(((.60, 5, 0), (.44, 5, pi/5), (.28, 5, 0))): p = on(r-s*q*(.80+.20*abs(np.cos(n*(a+ph)/2))*1.2), .004); c = lay(c, p, cols[1]*(1-.16*k)); c = lay(c, on(abs(r-s*q*(.80+.20*abs(np.cos(n*(a+ph)/2))*1.2))-.0022, .002), cols[1]*.45); h += p*.0006
        c = lay(c, on(r-s*.11), cols[2]); return c, h
    def trellis(k=.32): f = np.cos(2*pi*x)+np.cos(2*pi*y)+k*np.cos(4*pi*y)*np.cos(2*pi*x); return f
    def carpet(n, ground, g2, band, leaf, rose, eye):
        c = np.ones((M, M, 3))*ground; h = np.zeros((M, M)); f = trellis(); c = lay(c, on(-f, .1), g2); w = .17+.07*np.cos(24*pi*(x+y))*np.cos(24*pi*(x-y)); b = on(abs(f)-w, .03); c = lay(c, b, leaf); c = lay(c, on(abs(f)-.05, .03), band); h += b*.0008
        for ox, oy, s in ((0, 0, .30), (.5, .5, .30)): c, h = bloom(c, ox, oy, s, (leaf, rose, eye), h)
        for ox, oy in ((.5, 0), (0, .5)): c, h = bloom(c, ox, oy, .12, (leaf*1.15, eye, rose), h)
        weave = np.sin(x*M*pi/2)*np.sin(y*M*pi/2)*.0002; save(n, gf(c, (1.1, 1.1, 0), mode='wrap')*(1+.05*rng.standard_normal((M, M, 1))), gf(h, 2, mode='wrap')+weave+gf(rng.standard_normal((M, M)), 1.2, mode='wrap')*.0011, .92, .07)
    carpet('axm_green', C(.075, .13, .085), C(.055, .10, .07), C(.42, .34, .16), C(.15, .21, .10), C(.40, .13, .11), C(.50, .40, .20)); carpet('axm_red', C(.24, .035, .035), C(.19, .025, .03), C(.42, .31, .14), C(.10, .12, .07), C(.44, .17, .12), C(.50, .38, .18)); carpet('axm_rose', C(.42, .22, .19), C(.36, .17, .155), C(.55, .46, .28), C(.27, .27, .16), C(.55, .36, .30), C(.60, .52, .32))
    # wallpaper and silk: palmettes in an ogee net, tone on tone, or stripes with garlands
    class Pen:                                                         # mask drawn with closed curves, twice the size, wrapped round the tile
        def __init__(s): s.im = Image.new('L', (2*M, 2*M)); s.d = ImageDraw.Draw(s.im)
        def poly(s, P, v=255):
            P = np.asarray(P, float); lo, hi = np.floor(P.min(0)).astype(int), np.floor(P.max(0)).astype(int)
            for i in range(lo[0], hi[0]+1):
                for j in range(lo[1], hi[1]+1): s.d.polygon([tuple(q) for q in (P-[i, j])*2*M], fill=v)
        def path(s, p, a_, L, c, n=48): t = np.linspace(0, 1, n); g = a_+c*t; d = np.stack([np.cos(g), np.sin(g)], 1)*L/(n-1); return t, np.vstack([p, p+np.cumsum(d[:-1], 0)]), np.stack([-np.sin(g), np.cos(g)], 1)
        def leaf(s, p, a_, L, w, c=0., teeth=0, v=255, vein=0, full=.72):      # from p in direction a_, bending by c; notched edge; rib left out
            t, P, N_ = s.path(np.asarray(p, float), a_, L, c); W_ = w*np.sin(pi*t**full)**.85; W_ = W_*(1-.34*((t*teeth) % 1)**2*(t < .93)) if teeth else W_; s.poly(np.vstack([P+N_*W_[:, None], (P-N_*W_[:, None])[::-1]]), v)
            if vein is not None: k = (t > .04) & (t < .86); V_ = (.055*w+.0006)*(1-t[k])**.5; s.poly(np.vstack([P[k]+N_[k]*V_[:, None], (P[k]-N_[k]*V_[:, None])[::-1]]), vein)
        def line(s, P, w, v=255): P = np.asarray(P, float); g = np.gradient(P, axis=0); g /= np.linalg.norm(g, axis=1, keepdims=True)+1e-9; N_ = np.stack([-g[:, 1], g[:, 0]], 1)*w/2; s.poly(np.vstack([P+N_, (P-N_)[::-1]]), v)
        def disc(s, p, r, v=255, e=1.): t = np.linspace(0, 2*pi, 40); s.poly(np.stack([p[0]+r*np.cos(t), p[1]+r*e*np.sin(t)], 1), v)
        def mask(s): return np.asarray(s.im.resize((M, M), Image.LANCZOS))/255.
    def acanthus():                                                    # upright bunch of notched leaves round a pomegranate, scrolls below
        P = Pen(); up = -pi/2
        for ox, oy in ((0, 0), (.5, .5)):
            o = np.array([ox, oy+.02])
            K = 1.22; J = lambda u, v: o+np.array([u, v-.02])*K
            for e in (-1, 1):
                P.leaf(J(0, .13), pi/2-e*1.15, .27*K, .022*K, e*3.5); P.leaf(J(0, .12), pi/2-e*1.75, .20*K, .019*K, e*3.0); P.leaf(J(0, .15), pi/2-e*.45, .17*K, .018*K, -e*1.3, 4)
                for a_, L, w, c in ((1.28, .185, .028, 1.1), (.93, .235, .034, .85), (.60, .275, .038, .62), (.28, .305, .038, .42)): P.leaf(J(e*.012, .115), up+e*a_, L*K, w*K, e*c, 4, full=.62)
            P.leaf(J(0, .12), up, .345*K, .046*K, 0, 5, full=.62); P.leaf(J(0, .14), pi/2, .17*K, .015*K)
            P.disc(J(0, .045), .062*K, 0, 1.18); P.disc(J(0, .045), .052*K, 255, 1.20); [P.disc(J(i*.019+(j % 2)*.0095, .045+j*.0165), .0052*K, 0) for i in range(-2, 2+1) for j in range(-3, 4) if np.hypot((i*.019+(j % 2)*.0095)/.046, j*.0165/.055) < .93]
            [P.leaf(J(0, -.012), up+k*.42, .050*K, .010*K, 0, 0, 255, None) for k in (-1, 0, 1)]
        return P.mask()
    AC = acanthus()
    def damask(n, a_, b_, r0, r1, net=.05):
        m = AC.copy(); f = trellis(.45); free = np.clip(1-gf(AC, 7, mode='wrap')*5, 0, 1); m = np.maximum(m, on(abs(f)-net, .03)*free); m = np.maximum(m, on(abs(abs(f)-.17)-.014, .02)*.7*free); c = lay(np.ones((M, M, 3))*a_, m, b_); thr = np.sin(y*M*pi/2)*.00004; save(n, c, gf(m, 1.2, mode='wrap')*.0003+thr, r0+(r1-r0)*m, .025)
    damask('paper_green', C(.40, .46, .34), C(.52, .57, .44), .75, .55); damask('paper_blue', C(.40, .47, .54), C(.60, .64, .66), .75, .55); damask('damask_red', C(.30, .045, .045), C(.40, .075, .06), .62, .36); damask('damask_green', C(.10, .19, .12), C(.17, .29, .18), .62, .36); damask('damask_gold', C(.48, .36, .17), C(.62, .50, .27), .6, .34)
    for n, g, s1, s2, k in (('paper_rose', C(.72, .66, .56), C(.66, .52, .46), C(.55, .22, .20), 1), ('paper_gold', C(.70, .62, .46), C(.62, .51, .31), C(.50, .36, .16), 0)):
        t = (x*4) % 1; c = np.ones((M, M, 3))*g; c = lay(c, on(abs(t-.5)-.25, .01), s1); c = lay(c, on(abs(abs(t-.5)-.29)-.012, .01), s2*1.1)
        G_, D_, L_, H_ = Pen(), Pen(), Pen(), Pen(); yy = np.linspace(-.1, 1.1, 260)      # leaves and stalk; rose dark, middle, light
        for i in range(4):
            sh = (i % 2)*.125; bx = lambda v: i/4+.017*np.sin(4*pi*(v+sh)); G_.line(np.stack([bx(yy), yy], 1), .0032)
            for j in range(16):
                v = j/16+.012; e = 1 if j % 2 else -1; near = abs(((v+sh)*4-.5+.5) % 1-.5) < .17; G_.leaf((bx(v), v), -pi/2+e*1.0, .030 if near else .043, .0085, -e*.7, 0); G_.leaf((bx(v), v+.012), -pi/2-e*.8, .026, .0055, e*.9, 0)
            for j in range(4):
                v = (j+.5)/4-sh; q = np.array([bx(v), v]); u0 = j*1.3+i
                for k in range(5): t_ = u0+k*2*pi/5; D_.disc(q+.0125*np.array([np.cos(t_), np.sin(t_)]), .0118)
                for k in range(5): t_ = u0+.6+k*2*pi/5; L_.disc(q+.0085*np.array([np.cos(t_), np.sin(t_)]), .0092); L_.line(q+np.stack([.0175*np.cos(t_+np.linspace(-.5, .5, 9)), .0175*np.sin(t_+np.linspace(-.5, .5, 9))], 1), .0016, 0)
                for k in range(3): t_ = u0+k*2*pi/3; H_.disc(q+.0042*np.array([np.cos(t_), np.sin(t_)]), .0058)
                w_ = np.linspace(.4, 3.4*pi, 40); D2 = np.stack([q[0]+.0008*w_*np.cos(w_), q[1]+.0008*w_*np.sin(w_)], 1); H_.line(D2, .0016, 0)
        leafc = C(.30, .36, .20) if k else s2*.82; c = lay(c, G_.mask(), leafc); c = lay(c, D_.mask(), s2*.80); c = lay(c, L_.mask()*.9, s2*.55+g*.45); c = lay(c, H_.mask()*.85, s2*.30+g*.72)
        save(n, c, None, .7, .02)
    # moulded plaster: circles and quatrefoils in relief for the saloon ceilings; strapwork for the oak rooms
    h = np.zeros((M, M)); bead = lambda d, w, H: H*np.sqrt(np.clip(1-(d/w)**2, 0, 1))
    for ox, oy, s in ((.5, .5, 1), (0, 0, .72)):
        r, a, X, Y = polar(ox, oy); h = np.maximum(h, bead(r-.33*s, .016, .014)); h = np.maximum(h, bead(r-.27*s, .008, .008)); q = np.min([np.hypot(X-.12*s*np.cos(t), Y-.12*s*np.sin(t)) for t in (0, pi/2, pi, 1.5*pi)], 0); h = np.maximum(h, bead(np.where(q < .115*s, q-.105*s, 9), .010, .009)); h = np.maximum(h, .010*on(r-.055*s*(1+.22*np.cos(8*a)), .01)); h = np.maximum(h, .006*on(abs(r-.30*s)-.010*s*(1+np.cos(36*a)), .006))
    for d in (np.minimum(abs(x-.5), abs(y-.5)),): r1, r2 = np.hypot(x-.5, y-.5), polar(0, 0)[0]; h = np.maximum(h, bead(np.where((r1 > .33) & (r2 > .24), d, 9), .014, .012))
    h = gf(h, 1.4, mode='wrap'); ao = np.clip(1-(gf(h, 7, mode='wrap')-h)*26, .72, 1.05); save('ceil_orn', (C(.80, .78, .71)*np.ones((M, M, 3)))*ao[..., None], h, .72, .012)
    h = np.zeros((M, M)); f = trellis(.6); h = np.maximum(h, bead(np.clip(abs(f), 0, 1), .16, .012)); h = np.maximum(h, bead(np.clip(abs(abs(f)-.5), 0, 1), .07, .007))
    for ox, oy in ((0, 0), (.5, .5)): r, a, X, Y = polar(ox, oy); h = np.maximum(h, .012*on(r-.09*(1+.25*np.cos(6*a)), .012)); h = np.maximum(h, bead(r-.14, .010, .010))
    h = gf(h, 1.6, mode='wrap'); ao = np.clip(1-(gf(h, 7, mode='wrap')-h)*26, .72, 1.05); save('strapwork', (C(.78, .76, .69)*np.ones((M, M, 3)))*ao[..., None], h, .72, .012)
    # inlaid linoleum of the cabins and corridors: mottled ground, fine lattice, small squares where the lines cross
    def lino(n, g, line, dot, eye):
        mt = np.clip(noise(3)*.5+noise(9)*.6, -2, 2)[..., None]; c = np.ones((M, M, 3))*g*(1+.09*mt); d1, d2 = abs(((x+y)*4+.5) % 1-.5), abs(((x-y)*4+.5) % 1-.5); c = lay(c, on(np.minimum(d1, d2)-.022, .02), line)
        for i in range(8):
            for j in range(8):
                if (i+j) % 2 == 0: r, a, X, Y = polar(i/8, j/8); k = abs(X)+abs(Y); c = lay(c, on(k-.030), dot); c = lay(c, on(k-.014), eye)
        for i in range(8):
            for j in range(8):
                if (i+j) % 2: r, a, X, Y = polar(i/8, j/8); c = lay(c, on(r-.016*(1+.35*np.cos(4*a))), line)
        save(n, c, None, .40, .03)
    lino('lino_red', C(.47, .20, .15), C(.33, .13, .10), C(.72, .62, .46), C(.26, .12, .09)); lino('lino_green', C(.31, .39, .29), C(.22, .28, .21), C(.70, .63, .47), C(.45, .17, .12)); lino('lino_blue', C(.32, .38, .45), C(.22, .26, .33), C(.74, .68, .54), C(.45, .18, .13))
    c = np.ones((M, M, 3))*C(.76, .71, .58)*(1+.05*np.clip(noise(5), -2, 2))[..., None]                  # first-class corridors: cream squares, red and blue lozenges at the corners
    for ox, oy, k in [(i/4, j/4, (i+j) % 2) for i in range(4) for j in range(4)]:
        r, a, X, Y = polar(ox, oy); q = abs(X)+abs(Y); c = lay(c, on(q-.052), (C(.48, .17, .13), C(.20, .29, .42))[k]); c = lay(c, on(abs(q-.036)-.003), C(.80, .75, .62))
        r, a, X, Y = polar(ox+.125, oy+.125); c = lay(c, on(np.maximum(abs(X), abs(Y))-.020), buf); c = lay(c, on(abs(X)+abs(Y)-.012), C(.40, .25, .15))
    g_ = np.minimum(abs((x*4+.5) % 1-.5), abs((y*4+.5) % 1-.5)); c = lay(c, on(g_-.012, .01), buf*.8); save('lino_corr', c, None, .36); print(len(SIZES), 'patterns')
