"""Leaded and stained glass of our own design -> Assets/gen/glasswin.png: four panels side by side, each 1:2 (saloon quarries, sailing ship, flowers, oval lights)."""
import pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter as gf
S = 2; W, H = 1024*S, 2048*S; O = pathlib.Path(__file__).resolve().parent.parent/'Assets/gen'; PI = np.pi; q = np.random.default_rng(1912)
def shade(c, a=.10): f = 1+q.uniform(-a, a); return tuple(int(np.clip(v*f*255, 0, 255)) for v in c)
class Pane:
    def __init__(s, ground): s.i = Image.new('RGB', (W, H), shade(ground, 0)); s.d = ImageDraw.Draw(s.i); s.l = Image.new('L', (W, H), 0); s.k = ImageDraw.Draw(s.l)
    def poly(s, P, c, lead=9, a=.10): P = [(x*W, y*H) for x, y in P]; s.d.polygon(P, fill=shade(c, a)); s.k.polygon(P, fill=0); s.k.line(P+[P[0], P[1]], fill=255, width=lead*S, joint='curve')
    def ell(s, x, y, rx, ry, c, lead=9): b = [(x-rx)*W, (y-ry)*H, (x+rx)*W, (y+ry)*H]; s.d.ellipse(b, fill=shade(c)); s.k.ellipse(b, fill=0, outline=255, width=lead*S)
    def line(s, P, lead=8): s.k.line([(x*W, y*H) for x, y in P], fill=255, width=lead*S, joint='curve')
    def border(s, c1, c2, w=.075, n=16):
        for j in range(n):
            for x0 in (0, 1-w): s.poly([(x0, j/n), (x0+w, j/n), (x0+w, (j+1)/n), (x0, (j+1)/n)], (c1, c2)[j % 2])
        for j in range(n//2):
            for y0 in (0, 1-w/2): x = w+(1-2*w)*np.array([j, j+1])/(n//2); s.poly([(x[0], y0), (x[1], y0), (x[1], y0+w/2), (x[0], y0+w/2)], (c2, c1)[j % 2])
    def done(s):
        a = np.asarray(s.i, float)/255; n = gf(q.standard_normal((H//4, W//4)), 5); n = np.asarray(Image.fromarray((n/n.std()).astype('f4')).resize((W, H), 3)); m = gf(q.standard_normal((H//4, W//4)), (40, 8)); m = np.asarray(Image.fromarray((m/m.std()).astype('f4')).resize((W, H), 3)); a = a*(1+.05*n+.08*m)[..., None]
        L = np.asarray(s.l.filter(ImageFilter.GaussianBlur(1.2*S)), float)/255; edge = gf(np.asarray(s.l, float)/255, 9*S); a = a*(1-.45*np.clip(edge*1.6, 0, 1))[..., None]; a = a*(1-L[..., None])+np.array([.012, .012, .014])*L[..., None]; return Image.fromarray((np.clip(a, 0, 1)*255).astype('u1')).resize((W//S, H//S), Image.LANCZOS)
AM, CR, GR, OL, RU, BL, SK, TE = (.86, .58, .24), (.90, .80, .58), (.55, .66, .42), (.36, .44, .20), (.62, .10, .07), (.16, .28, .52), (.62, .74, .78), (.13, .38, .40)
def quarries():                                                        # small panes, a wreath in the middle, amber edge
    p = Pane(CR); nx, ny = 6, 14
    for i in range(nx):
        for j in range(ny): p.poly([(i/nx, j/ny), ((i+1)/nx, j/ny), ((i+1)/nx, (j+1)/ny), (i/nx, (j+1)/ny)], CR if (i+j) % 5 else (.80, .78, .55), 7, .07)
    for j in range(ny):
        for x0, x1 in ((0, .06), (.94, 1)): p.poly([(x0, j/ny), (x1, j/ny), (x1, (j+1)/ny), (x0, (j+1)/ny)], AM)
    p.ell(.5, .52, .30, .15, AM, 11); p.ell(.5, .52, .245, .1225, CR, 9)
    for k in range(16): a = 2*PI*k/16; x, y = .5+.272*np.cos(a), .52+.136*np.sin(a); t = a+PI/2; P = [(x+.045*np.cos(t)*np.cos(u)-.016*np.sin(t)*np.sin(u), y+(.045*np.sin(t)*np.cos(u)+.016*np.cos(t)*np.sin(u))/2) for u in np.linspace(0, 2*PI, 13)]; p.poly(P, OL if k % 2 else GR, 5)
    for a in range(0, 360, 60): r = np.radians(a); p.ell(.5+.085*np.cos(r), .52+.0425*np.sin(r), .052, .026, RU, 6)
    p.ell(.5, .52, .045, .0225, AM, 6); return p.done()
def ship():
    p = Pane(SK); Y = np.linspace(0, .62, 9)
    for j in range(8):
        w = [(x, Y[j]+.018*np.sin(x*7+j)) for x in np.linspace(0, 1, 15)]; w2 = [(x, Y[j+1]+.018*np.sin(x*7+j+1)) for x in np.linspace(0, 1, 15)][::-1]; t = j/8; p.poly(w+w2, tuple(np.array(SK)*(1-t)+np.array((.93, .72, .42))*t), 6)
    for x in (.22, .45, .72): p.line([(x, 0), (x+.03, .62)], 6)
    p.ell(.74, .30, .11, .055, (.96, .80, .45))
    hull = [(.13, .60), (.20, .685), (.76, .70), (.90, .585), (.80, .605), (.70, .625), (.30, .63)]
    for x, h, f in ((.30, .24, .9), (.50, .17, 1.05), (.68, .25, .85)):
        p.poly([(x-.006, h-.03), (x+.006, h-.03), (x+.008, .64), (x-.008, .64)], (.35, .20, .10), 3)
        for k, (a, b) in enumerate(((0, .10), (.105, .22), (.225, .35))): y0, y1 = h+a*.98, h+b*.98; w0, w1 = (.055+.022*k)*f, (.075+.022*k)*f; p.poly([(x-w0, y0), (x+w0, y0)]+[(x+w1+.03*np.sin(PI*u), y0+(y1-y0)*u) for u in np.linspace(.1, 1, 6)]+[(x+w1*.3, y1-.012), (x-w1*.5, y1-.012), (x-w1, y1)]+[(x-w1+.025*np.sin(PI*u), y0+(y1-y0)*u) for u in np.linspace(.9, .1, 6)], ((.93, .88, .74), (.92, .84, .66), (.90, .80, .60))[k], 6)
    p.poly([(.88, .59), (.72, .33), (.75, .56)], (.90, .82, .64), 6); p.poly(hull, (.36, .15, .07), 9); p.line([(.19, .648), (.80, .652)], 5); p.poly([(.50, .12), (.62, .135), (.50, .15)], RU, 4)
    for j in range(7):
        y0 = .665+.048*j; w = lambda y, e: [(x, y+.012*np.sin(x*15+e*2.1)+.006*np.sin(x*31+e)) for x in np.linspace(0, 1, 41)]; p.poly(w(y0, j)+w(y0+.06, j+1)[::-1], (TE, BL, (.20, .46, .48), (.10, .24, .36))[j % 4], 6)
    p.border(AM, OL); return p.done()
def flowers():                                                         # poppies on long stems before pale quarries
    p = Pane((.88, .84, .66)); nx, ny = 5, 11
    for i in range(nx):
        for j in range(ny): p.poly([(i/nx, j/ny), ((i+1)/nx, j/ny), ((i+1)/nx, (j+1)/ny), (i/nx, (j+1)/ny)], (.88, .84, .66), 5, .06)
    St = [(.50, .16, 0., RU, 1.), (.27, .30, .8, (.80, .30, .10), .82), (.74, .27, -.7, (.80, .30, .10), .85), (.36, .52, 1.6, RU, .62), (.66, .50, -1.5, RU, .66)]
    for x, y, e, c, s in St:
        X = lambda t: x+(.5-x)*t**1.6+.05*np.sin(t*PI*1.3+e); T = np.linspace(0, 1, 22); p.poly([(X(t)-.012, y+(.97-y)*t) for t in T]+[(X(t)+.012, y+(.97-y)*t) for t in T[::-1]], OL, 5)
        for t, sg in ((.45, 1), (.62, -1), (.8, 1)):
            x0, y0 = X(t), y+(.97-y)*t; P = [(x0+sg*u*.24*s, y0-.075*u+sg*0-.030*np.sin(PI*u)) for u in np.linspace(0, 1, 9)]+[(x0+sg*u*.24*s, y0-.075*u+.022*np.sin(PI*u)) for u in np.linspace(1, 0, 9)]; p.poly(P, GR if sg > 0 else OL, 5, .2)
    for x, y, e, c, s in St:
        for k in range(5): a = 2*PI*k/5-PI/2; r = .115*s; cx, cy = x+r*.62*np.cos(a), y+r*.31*np.sin(a); p.poly([(cx+r*.68*np.cos(u)*(1+.10*np.cos(3*u)), cy+r*.34*np.sin(u)*(1+.10*np.cos(3*u))) for u in np.linspace(0, 2*PI, 21)], c, 6, .22)
        p.ell(x, y, .042*s, .021*s, (.12, .09, .06), 4); p.ell(x, y, .020*s, .010*s, AM, 3)
    p.border(TE, AM, .06, 18); return p.done()
def ovals():                                                           # tall lights with ovals, ribbons and festoons
    p = Pane((.92, .87, .70)); [p.poly([(i/3, j/6), ((i+1)/3, j/6), ((i+1)/3, (j+1)/6), (i/3, (j+1)/6)], (.92, .87, .70), 7, .05) for i in range(3) for j in range(6)]
    for y, r in ((.27, .34), (.70, .34)):
        p.ell(.5, y, r, r*.62, (.94, .90, .76), 9); p.ell(.5, y, r*.72, r*.44, (.93, .86, .62), 7)
        for k in range(12): a = 2*PI*k/12; p.line([(.5+r*.72*np.cos(a), y+r*.44*np.sin(a)), (.5+r*np.cos(a), y+r*.62*np.sin(a))], 6)
        for k in range(8): a = 2*PI*k/8+PI/8; p.ell(.5+r*.86*np.cos(a), y+r*.53*np.sin(a), .026, .013, (AM, RU)[k % 2], 5)
        p.ell(.5, y, .10, .050, AM, 7); [p.poly([(.5, y), (.5+.10*np.cos(a-.35), y+.05*np.sin(a-.35)), (.5+.10*np.cos(a+.35), y+.05*np.sin(a+.35))], (GR, CR)[k % 2], 4) for k, a in enumerate(np.arange(8)*PI/4)]
    for x0 in (.06, .53): p.poly([(x0+.41*u, .955+.022*np.sin(PI*u)) for u in np.linspace(0, 1, 13)]+[(x0+.41*u, .935+.012*np.sin(PI*u)) for u in np.linspace(1, 0, 13)], GR, 5)
    p.border((.90, .78, .48), CR, .05, 20); return p.done()
def dial(N=1024, S=3):                                                 # clock face without hands: the shader draws those from the ship's time
    from gen_prints import font
    i = Image.new('RGB', (N*S, N*S), (236, 230, 212)); d = ImageDraw.Draw(i); c = N*S/2; P = lambda r, a: (c+r*c*np.sin(a), c-r*c*np.cos(a)); [d.ellipse([c-r*c, c-r*c, c+r*c, c+r*c], outline=(20, 18, 16), width=w*S) for r, w in ((.985, 5), (.92, 3), (.60, 2))]
    for k in range(60): a = 2*PI*k/60; d.line([P(.925, a), P(.98, a)], fill=(20, 18, 16), width=(9 if k % 5 == 0 else 3)*S)
    F = font(118*S, True)
    for k, t in enumerate(('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')):
        b = F.getbbox(t); w = int(b[2]-b[0]+20*S); h = int(b[3]-b[1]+20*S); g = Image.new('L', (w, h), 0); ImageDraw.Draw(g).text((10*S-b[0], 10*S-b[1]), t, fill=255, font=F); g = g.resize((int(w*min(1, 190*S/w)), h)).rotate(-30*k, expand=True, resample=Image.BICUBIC); x, y = P(.76, 2*PI*k/12); i.paste((20, 18, 16), (int(x-g.width/2), int(y-g.height/2)), g)
    i.resize((N, N), Image.LANCZOS).save(O/'clockface.png'); print('clockface.png')
dial()
A = Image.new('RGB', (4096, 2048)); [A.paste(f(), (1024*i, 0)) for i, f in enumerate((quarries, ship, flowers, ovals))]; A.save(O/'glasswin.png'); print('glasswin.png', A.size)
