"""Atlases for enamel signs (signs.png), printed matter in frames (prints.png) and paintings (paintings.png, CC0 photographs of the Cleveland Museum of Art, see fetch_assets.py); the deck plans are the public-domain plates in docs/research."""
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
def n1(a): return (a-a.mean())/a.std()
def lerp(a, b, t): return np.asarray(a, float)*(1-t[..., None])+np.asarray(b, float)*t[..., None]
def canvas_(w, h): return np.mgrid[0:1:h*1j, 0:w/h:w*1j]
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
def cell(i):
    w, h = (900, 1200) if i in SG.TALL else (2000, 800) if i in SG.WIDE else (1150, 860)
    if i < 10: return Image.new('RGB', (64, 64))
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
def painting(k, size=(1024, 1024)):                                                       # cut to the frame, edges of the stretcher removed, a little of the varnish of a dark panelled room
    import fetch_assets as FA
    im = Image.open(ROOT/f'Assets/paintings/{list(FA.PAINTINGS)[k]}.jpg').convert('RGB'); w, h = im.size; im = im.crop((int(w*.03), int(h*.03), int(w*.97), int(h*.97))); w, h = im.size; r = 1.40 if k < 12 else .71 if k < 16 else 1.857
    cw, ch = (w, w/r) if w/h < r else (h*r, h); y = (h-ch)*(.5 if k < 12 else .22 if k < 16 else .6); im = im.crop((int((w-cw)/2), int(y), int((w+cw)/2), int(y+ch))).resize(size, Image.LANCZOS); a = np.asarray(im)/255.; return Image.fromarray((np.clip(a*(1.0, .97, .90), 0, 1)*255).astype('u1'))
if __name__ == '__main__':
    import concurrent.futures as cf
    A = Image.new('RGB', (4096, 4096))
    with cf.ProcessPoolExecutor(8) as X:
        for i, im in enumerate(X.map(cell, range(16))): A.paste(im.resize((1024, 1024), Image.LANCZOS), ((i % 4)*1024, (i//4)*1024))
        C = Image.new('RGB', (4096, 4096))
        for i, im in enumerate(X.map(painting, range(16))): C.paste(im, ((i % 4)*1024, (i//4)*1024))
    painting(16, (2048, 1024)).save(O/'painting.png'); C.save(O/'paintings.png'); A.save(O/'prints.png'); print('signs', len(SG.SIGNS), 'prints 6 paintings 16')
