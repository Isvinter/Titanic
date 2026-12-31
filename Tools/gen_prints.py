"""Atlases for enamel signs (signs.png) and framed pictures (prints.png). Paintings are painted here by program; the deck plans are the public-domain plates in docs/research."""
import pathlib, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter as gf
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import signs as SG
ROOT = pathlib.Path(__file__).resolve().parent.parent; O = ROOT/'Assets/gen'; O.mkdir(parents=True, exist_ok=True); q = np.random.default_rng(1912)
def font(sz, bold=True):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf', '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'):
        if pathlib.Path(p).exists(): return ImageFont.truetype(p, sz)
    return ImageFont.load_default(sz)
def fit(d, box, txt, sz, col, bold=True):
    x0, y0, x1, y1 = box
    while sz > 8 and d.textlength(txt, font(sz, bold)) > (x1-x0): sz -= 1
    d.text(((x0+x1)/2, (y0+y1)/2), txt, col, font(sz, bold), anchor='mm')
S = Image.new('RGB', (2048, 2048), (228, 225, 212)); d = ImageDraw.Draw(S); W, H = 512, 2048/18
for i, (k, t) in enumerate(SG.SIGNS.items()):
    x, y = (i % 4)*W, (i//4)*H; blue = k in ('first', 'bridge', 'crew', 'engineers', 'wtd', 'smoking'); bg, fg = ((24, 34, 66), (232, 228, 214)) if blue else ((229, 226, 213), (22, 22, 26)); d.rectangle((x, y, x+W, y+H), fill=bg); d.rounded_rectangle((x+12, y+11, x+W-13, y+H-12), 9, outline=fg, width=3); fit(d, (x+30, y, x+W-30, y+H), t, 52, fg)
S.save(O/'signs.png')
# ---- pictures
def field(h, w, *s): return sum(gf(q.standard_normal((h, w)), k)/a for k, a in s)
def n1(a): return (a-a.mean())/a.std()
def lerp(a, b, t): return np.asarray(a, float)*(1-t[..., None])+np.asarray(b, float)*t[..., None]
def brush(a, k=9, warm=1):                                             # varnished oil: strokes, slight craquelure, warm glaze
    im = Image.fromarray((np.clip(a, 0, 1)*255).astype('u1')).filter(ImageFilter.ModeFilter(k)); a = np.asarray(im)/255.; h, w = a.shape[:2]; s = n1(gf(q.standard_normal((h, w)), (1.2, 7)))*.022+n1(gf(q.standard_normal((h, w)), (5, 1.4)))*.012; a = (a+s[..., None])*np.array([1.0, .93, .78])**warm
    yy, xx = np.mgrid[-1:1:h*1j, -1:1:w*1j]; return np.clip(a*(1-.28*(xx**2+yy**2)[..., None]), 0, 1)
def canvas_(w, h): return np.mgrid[0:1:h*1j, 0:w/h:w*1j]
def sky(yy, w, h, top, low, cl, amt=.35, sc=1): c = n1(gf(q.standard_normal((h, w)), (14*sc, 55*sc))+.5*gf(q.standard_normal((h, w)), (5*sc, 16*sc))*.4); a = lerp(top, low, np.clip(yy/.6, 0, 1)); return lerp(np.zeros(3), np.ones(3), np.zeros_like(yy)) if 0 else a*(1-np.clip(c, 0, 2)[..., None]*amt*.5)+np.asarray(cl)*np.clip(c, 0, 2)[..., None]*amt*.5
def sea(yy, xx, hz, dark, light, w, h, rough=1.):
    t = np.clip((yy-hz)/(1-hz), 0, 1); n = np.zeros((h, w))
    for k in range(1, 6): n += np.sin((xx*(26/k**.7)+3*n1(gf(q.standard_normal((h, w)), (6*k, 24*k))))+yy*200/(1+6*t)/k)*.25
    n += n1(gf(q.standard_normal((h, w)), (1.6, 9)))*.6; return lerp(dark, light, np.clip(.32+.25*n*rough+(.35-t*.35), 0, 1))
def poly(a, P, col, blur=1.0): h, w = a.shape[:2]; m = Image.new('L', (w, h)); ImageDraw.Draw(m).polygon([(x*h, y*h) for x, y in P], fill=255); k = np.asarray(m.filter(ImageFilter.GaussianBlur(blur)))/255.; a[:] = lerp(a, np.broadcast_to(np.asarray(col, float), a.shape), k); return a
def ell(a, cx, cy, rx, ry, col, blur=2.): h, w = a.shape[:2]; m = Image.new('L', (w, h)); ImageDraw.Draw(m).ellipse([(cx-rx)*h, (cy-ry)*h, (cx+rx)*h, (cy+ry)*h], fill=255); k = np.asarray(m.filter(ImageFilter.GaussianBlur(blur)))/255.; a[:] = lerp(a, np.broadcast_to(np.asarray(col, float), a.shape), k); return a
def liner(a, x, y, s, funnels=2, col=(.05, .05, .06)):
    P = lambda *p: [(x+u*s, y+v*s) for u, v in p]; poly(a, P((-1, -.10), (1.02, -.13), (.93, 0), (-.90, 0)), col); poly(a, P((-.62, -.17), (.55, -.17), (.55, -.09), (-.62, -.09)), (.75, .71, .62)); poly(a, P((-.95, -.105), (1.0, -.135), (.99, -.118), (-.95, -.09)), (.6, .5, .3), .6)
    for k in range(funnels): u = -.3+.55*k/max(1, funnels-1); poly(a, P((u, -.36), (u+.09, -.36), (u+.11, -.16), (u+.02, -.16)), (.62, .38, .16)); poly(a, P((u-.004, -.38), (u+.088, -.38), (u+.095, -.31), (u+.003, -.31)), (.06, .05, .05)); [ell(a, x+(u-.1-.16*j)*s, y-(.43+.05*j)*s, (.06+.035*j)*s, (.035+.02*j)*s, (.33, .31, .30), 8) for j in range(5)]
    [poly(a, P((u, -.62), (u+.012, -.62), (u+.016, -.1), (u, -.1)), (.25, .17, .1), .6) for u in (-.75, .75)]
def sails(a, x, y, s, col=(.74, .66, .50)):
    P = lambda *p: [(x+u*s, y+v*s) for u, v in p]; poly(a, P((-.55, -.10), (.7, -.12), (.52, .02), (-.45, .02)), (.13, .08, .05))
    for u, h in ((-.32, .85), (.02, 1.0), (.34, .8)): poly(a, P((u-.01, -h), (u+.01, -h), (u+.01, 0), (u-.01, 0)), (.18, .11, .07), .6); [poly(a, P((u-.13+.02*j, -h+.05+.24*j*h), (u+.13-.0*j, -h+.06+.24*j*h), (u+.17, -h+.26+.24*j*h), (u-.12, -h+.27+.24*j*h)), np.array(col)*(1-.08*j)) for j in range(3)]
    poly(a, P((.36, -.75), (.95, -.17), (.42, -.2)), np.array(col)*.9)
def hills(a, y0, amp, col, xx, yy, sd): r = np.random.default_rng(sd); w = a.shape[1]; l = y0+amp*n1(gf(r.standard_normal(w+400), 60)+.18*gf(r.standard_normal(w+400), 9))[200:200+w]; m = np.clip((yy-l[None])*140, 0, 1); tex = 1+.16*n1(gf(q.standard_normal(yy.shape), (4, 7)))[..., None]; a[:] = a*(1-m[..., None])+np.clip(np.asarray(col)*tex, 0, 1)*m[..., None]; return l
def tree(a, x, y, s, col):
    poly(a, [(x-.02*s, y), (x+.02*s, y), (x+.012*s, y-.5*s), (x-.012*s, y-.5*s)], (.12, .08, .05), 1.5)
    for _ in range(70): u, v = q.normal(0, .19), q.normal(0, .17); ell(a, x+u*s, y-(.72+v)*s, q.uniform(.03, .075)*s, q.uniform(.025, .06)*s, np.array(col)*q.uniform(.6, 1.5)*(1.15-.6*(v < 0)), 2)
def scene(i, w, h):
    yy, xx = canvas_(w, h); R = w/h
    if i in (0, 1, 3, 7):
        hz = .58 if i != 7 else .5; T = {0: ((.30, .33, .42), (.88, .62, .36), (.95, .75, .5)), 1: ((.38, .50, .60), (.80, .78, .66), (.93, .90, .82)), 3: ((.45, .52, .55), (.86, .80, .62), (.95, .92, .82)), 7: ((.15, .18, .20), (.42, .44, .42), (.62, .62, .58))}[i]; a = sky(yy, w, h, *T, .6 if i != 7 else 1.1)
        if i == 0: ell(a, R*.3, hz-.06, .035, .035, (1, .86, .55), 5)
        if i == 3: hills(a, hz-.10, .03, (.40, .42, .38), xx, yy, 5); hills(a, hz-.03, .015, (.30, .30, .22), xx, yy, 8); [poly(a, [(x, hz-.02), (x+.05, hz-.02), (x+.05, hz-.06-t), (x+.025, hz-.085-t), (x, hz-.06-t)], np.array((.62, .52, .42))*q.uniform(.6, 1.1)) for x in np.arange(.05, R, .055) for t in [q.uniform(0, .04)]]
        S_ = sea(yy, xx, hz, (.05, .10, .12) if i != 1 else (.06, .18, .20), {0: (.62, .45, .30), 1: (.45, .56, .52), 3: (.55, .55, .45), 7: (.42, .47, .46)}[i], w, h, 1.5 if i == 7 else 1); m = np.clip((yy-hz)*200, 0, 1); a = a*(1-m[..., None])+S_*m[..., None]
        if i == 0: liner(a, R*.62, hz+.10, .33, 4)
        elif i == 1: sails(a, R*.40, hz+.14, .46); sails(a, R*.82, hz+.03, .15); sails(a, R*.10, hz+.02, .11)
        elif i == 3: sails(a, R*.72, hz+.18, .34, (.62, .40, .25)); liner(a, R*.30, hz+.08, .22, 2); sails(a, R*.52, hz+.04, .10)
        else: sails(a, R*.55, hz+.12, .36, (.55, .52, .45)); [ell(a, q.uniform(0, R), q.uniform(hz+.05, 1), q.uniform(.02, .09), q.uniform(.004, .012), (.82, .84, .80), 3) for _ in range(46)]
    elif i in (2, 4, 6):
        a = sky(yy, w, h, (.42, .54, .66), (.90, .82, .66), (.97, .94, .86), .6)
        if i == 2: hills(a, .36, .09, (.45, .50, .58), xx, yy, 21); hills(a, .48, .05, (.28, .36, .34), xx, yy, 22); hz = .60; m = np.clip((yy-hz)*200, 0, 1)[..., None]; a = a*(1-m)+(a[::-1][np.clip((h*(1-2*hz)+np.arange(h)).astype(int), 0, h-1)]*.75+.05)*m; hills(a, .90, .035, (.20, .24, .11), xx, yy, 23); [tree(a, x, y, s, (.18, .27, .10)) for x, y, s in ((.14, .95, .62), (.34, .93, .42), (R-.12, .96, .7))]
        elif i == 4: hills(a, .46, .03, (.45, .52, .50), xx, yy, 31); hills(a, .56, .03, (.42, .46, .24), xx, yy, 32); hills(a, .72, .03, (.55, .52, .22), xx, yy, 33); [tree(a, x, y, s, (.22, .30, .10)) for x, y, s in ((.2, .80, .5), (.42, .74, .3), (.58, .72, .22), (R-.25, .86, .66))]; poly(a, [(R*.44, 1), (R*.62, 1), (R*.53, .72), (R*.515, .72)], (.70, .60, .42), 5); [ell(a, x, y, .022, .013, (.50, .32, .20), 1.5) for x, y in ((R*.68, .80), (R*.73, .83), (R*.65, .85))]
        else:
            hz = .5; m = np.clip((yy-hz)*200, 0, 1)[..., None]; a = a*(1-m)+sea(yy, xx, hz, (.10, .25, .30), (.55, .68, .66), w, h)*m
            for k, (x, t) in enumerate(((R*.62, .33), (R*.78, .24), (R*.92, .15))): poly(a, [(x, hz+.08+.05*k), (x+.05, t), (R+.1, t-.03), (R+.1, hz+.2+.08*k)], np.array((.80, .77, .68))*(1-.10*k), 2); poly(a, [(x+.03, t+.01), (x+.05, t-.015), (R+.1, t-.05), (R+.1, t+.01)], (.36, .42, .18), 2)
            sails(a, R*.25, hz+.06, .14); hills(a, .93, .03, (.72, .62, .44), xx, yy, 44)
    elif i == 5:
        a = lerp((.16, .10, .06), (.30, .20, .11), np.clip(1.2-xx/R-yy*.4, 0, 1)); poly(a, [(0, .72), (R, .66), (R, 1), (0, 1)], (.34, .18, .09), 4); poly(a, [(.25, .72), (R-.2, .69), (R-.35, .98), (.42, 1)], (.74, .70, .60), 5); ell(a, R*.50, .70, .27, .085, (.30, .36, .42), 3); ell(a, R*.50, .665, .27, .05, (.55, .60, .62), 2)
        for x, y, r, c in ((.40, .58, .085, (.72, .16, .08)), (.52, .55, .09, (.80, .52, .12)), (.61, .60, .075, (.55, .60, .14)), (.47, .64, .07, (.62, .12, .10)), (.57, .66, .06, (.84, .60, .18)), (.74, .77, .075, (.80, .50, .10))): ell(a, R*x, y, r, r*.95, np.array(c)*.55, 3); ell(a, R*x-.012, y-.012, r*.84, r*.8, c, 7); ell(a, R*x-.03, y-.035, r*.24, r*.2, (.95, .88, .7), 5)
        [ell(a, R*.30+q.normal(0, .035), .74+q.normal(0, .035), .019, .019, np.array((.22, .08, .20))*q.uniform(.7, 1.6), 1.5) for _ in range(46)]; poly(a, [(R*.84, .30), (R*.87, .30), (R*.875, .44), (R*.905, .50), (R*.905, .78), (R*.805, .78), (R*.805, .50), (R*.835, .44)], (.07, .11, .06), 2)
    elif i in (8, 9):
        a = lerp((.10, .07, .05), (.30, .22, .14), np.clip(1.1-1.6*np.hypot(xx-R*.42, yy-.36), 0, 1)); f = i == 9; cx, cy = R*.5, .36; dress = (.36, .10, .09) if f else (.045, .045, .055)
        poly(a, [(cx-.33, 1.05), (cx-.27, .70), (cx-.11, .585), (cx+.11, .585), (cx+.27, .70), (cx+.33, 1.05)], dress, 6); poly(a, [(cx-.055, .47), (cx+.055, .47), (cx+.07, .62), (cx, .68 if f else .64), (cx-.07, .62)], (.70, .50, .37), 4)
        if not f: poly(a, [(cx-.06, .585), (cx+.06, .585), (cx+.02, .74), (cx-.02, .74)], (.85, .82, .75), 2); poly(a, [(cx-.05, .60), (cx+.05, .60), (cx+.05, .63), (cx-.05, .63)], (.05, .05, .05), 1.5)
        else: [ell(a, cx+.075*np.sin(t), .60+.05*np.cos(t), .0075, .0075, (.90, .88, .80), 1) for t in np.linspace(-1.5, 1.5, 15)]
        ell(a, cx, cy-.035, .125 if f else .108, .145, (.14, .08, .05), 5); ell(a, cx+.004, cy+.012, .083, .118, (.74, .54, .41), 4); ell(a, cx-.028, cy+.02, .042, .085, (.84, .65, .51), 9); ell(a, cx+.055, cy+.03, .032, .085, (.55, .36, .26), 9)
        for s in (-1, 1): ell(a, cx+s*.031, cy-.004, .013, .006, (.86, .82, .76), 1); ell(a, cx+s*.031, cy-.004, .0062, .0062, (.10, .07, .05), .8); poly(a, [(cx+s*.014, cy-.024), (cx+s*.050, cy-.026), (cx+s*.050, cy-.020), (cx+s*.014, cy-.017)], (.22, .13, .08), 1.2)
        poly(a, [(cx-.004, cy), (cx+.006, cy), (cx+.014, cy+.044), (cx-.008, cy+.046)], (.60, .40, .29), 2.5); ell(a, cx+.002, cy+.072, .024, .0065, (.62, .25, .20) if f else (.55, .30, .24), 1.5)
        if not f: ell(a, cx+.002, cy+.056, .040, .011, (.20, .12, .07), 2)
        ell(a, cx, cy-.13, .115 if f else .10, .062, (.13, .075, .045), 5)
    return brush(a, 9 if i not in (8, 9) else 5)
def cell(i):
    w, h = (900, 1200) if i in SG.TALL else (2000, 800) if i in SG.WIDE else (1150, 860)
    if i < 10: return Image.fromarray((scene(i, w, h)*255).astype('u1'))
    im = Image.new('RGB', (w, h), (222, 208, 172)); d = ImageDraw.Draw(im)
    if i == 10:
        a = canvas_(w, h)[0]; a = lerp((.22, .36, .50), (.88, .74, .50), np.clip(a/.62, 0, 1)); yy, xx = canvas_(w, h); m = np.clip((yy-.62)*300, 0, 1)[..., None]; a = a*(1-m)+sea(yy, xx, .62, (.05, .16, .24), (.35, .52, .55), w, h)*m; liner(a, .37, .70, .34, 4); im = Image.fromarray((np.clip(a, 0, 1)*255).astype('u1')); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 190), fill=(150, 28, 24)); fit(d, (40, 20, w-40, 180), 'WHITE STAR LINE', 110, (240, 226, 190)); d.rectangle((0, h-250, w, h), fill=(26, 30, 48)); fit(d, (40, h-245, w-40, h-130), '"OLYMPIC" & "TITANIC"', 90, (240, 226, 190)); fit(d, (40, h-130, w-40, h-20), 'SOUTHAMPTON - CHERBOURG - QUEENSTOWN - NEW YORK', 44, (240, 226, 190), False)
    elif i in (11, 15):
        T = [('WHITE STAR LINE', 74), ('R.M.S. "TITANIC"', 58), ('', 20), *([('MAILS AND SAILINGS', 48), ('Southampton - Wed. 10th April, Noon', 34), ('Cherbourg - Wed. 10th April, 6.30 p.m.', 34), ('Queenstown - Thurs. 11th April, Noon', 34), ('New York - Wed. 17th April', 34), ('', 20), ('LETTERS for the Mail should be', 34), ("posted in the Enquiry Office.", 34), ('', 20), ('MEALS', 48), ('Breakfast from 8 till 10', 34), ('Luncheon 1 o\'clock', 34), ('Dinner 6 o\'clock', 34)] if i == 11 else [('NOTICE TO PASSENGERS', 56), ('Life Belts will be found under the Berths', 38), ('and in the Wardrobes of every Stateroom.', 38), ('Smoking is not permitted between Decks.', 38), ('Lights are extinguished in the Public Rooms at 11.30 p.m.', 34), ('BY ORDER', 40)])]; d.rectangle((24, 24, w-24, h-24), outline=(60, 40, 30), width=5); y = 60
        for t, s in T: fit(d, (60, y, w-60, y+s*1.45), t, s, (44, 30, 24), s > 40); y += s*1.45*(1 if i == 11 else 1.12)
    elif i in (12, 13):
        p = Image.open(ROOT/f"docs/research/plates/shipbuilder1911_plate_{5 if i == 12 else 4}.png").convert('L'); a = np.asarray(p); k = p.crop((int(p.width*.03), int(p.height*.06), int(p.width*.97), int(p.height*.94))).resize((w-80, h-150)); g = np.asarray(k)/255.; g = np.clip((g-.35)/.45, 0, 1); im.paste(Image.fromarray((np.stack([g*.87, g*.81, g*.67], -1)*255).astype('u1')), (40, 110)); fit(d, (40, 15, w-40, 105), 'R.M.S. "TITANIC"  -  PLAN OF DECKS', 64, (44, 30, 24))
    else:                                                              # chart of the North Atlantic with the outward track
        im.paste((196, 206, 196), (0, 0, w, h)); lon = lambda l: (l+80)/82*w; lat = lambda b: (58-b)/26*h; land = (214, 196, 150)
        NA = [(-80, 58), (-62, 58), (-56, 52), (-55.5, 50), (-53, 47.5), (-56, 46.8), (-60, 47), (-61, 45.5), (-66, 43.6), (-67, 45), (-70, 43.5), (-70, 41.7), (-74, 40.5), (-76, 37), (-76, 35), (-80, 32)]; EU = [(2, 51), (-1.5, 50.7), (-5.5, 50.1), (-3, 51.4), (-5.2, 51.8), (-4.5, 53.3), (-3, 54), (-5, 55), (-6, 57), (-5, 58), (2, 58)]; FR = [(2, 51), (1.5, 50.2), (-1.2, 49.5), (-1.8, 48.7), (-4.7, 48.4), (-2, 47), (-1.2, 44), (-1.8, 43.4), (-8.5, 43.6), (-9.3, 39), (-8.8, 37), (-6, 36.6), (-2, 36.7), (2, 40)]; IR = [(-6, 52.2), (-10, 51.6), (-10, 54), (-8, 55.2), (-5.7, 54.6)]
        [d.polygon([(lon(x), lat(y)) for x, y in P], fill=land, outline=(80, 66, 44), width=4) for P in (NA, EU, FR, IR)]; [d.line([(lon(l), 0), (lon(l), h)], fill=(150, 160, 150), width=2) for l in range(-80, 3, 10)]; [d.line([(0, lat(b)), (w, lat(b))], fill=(150, 160, 150), width=2) for b in range(35, 59, 5)]
        d.line([(lon(x), lat(y)) for x, y in ((-1.4, 50.7), (-1.6, 49.7), (-5, 49.6), (-8.2, 51.7), (-10, 51.2), (-20, 50.2), (-30, 47.8), (-40, 44), (-47, 42), (-60, 41.3), (-69, 40.6), (-73.8, 40.5))], fill=(140, 24, 20), width=6); fit(d, (w*.3, 20, w*.75, 100), 'NORTH ATLANTIC OCEAN', 54, (60, 50, 40)); [d.text((lon(x), lat(y)), t, (40, 30, 24), font(28), anchor=an) for x, y, t, an in ((-74, 41.2, 'New York', 'rb'), (-1.0, 51.5, 'Southampton', 'rb'), (-8, 52.6, 'Queenstown', 'rb'), (-54, 47.2, 'Cape Race', 'lt'))]
    return im
if __name__ == '__main__':
    import concurrent.futures as cf
    A = Image.new('RGB', (4096, 4096))
    with cf.ProcessPoolExecutor(8) as X:
        for i, im in enumerate(X.map(cell, range(16))): A.paste(im.resize((1024, 1024), Image.LANCZOS), ((i % 4)*1024, (i//4)*1024))
    A.save(O/'prints.png'); print('signs', len(SG.SIGNS), 'pictures 16')
