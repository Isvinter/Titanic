"""Labels, stencils and lettering with alpha (labels.png), 4 x 8 cells of 512 x 256: boat names, White Star baggage labels, hotel stickers, mail bag stamps, marks on cargo. All drawn here."""
import pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as gf
ROOT = pathlib.Path(__file__).resolve().parent.parent; O = ROOT/'Assets/gen'; O.mkdir(parents=True, exist_ok=True); r = np.random.default_rng(14); D = '/usr/share/fonts/truetype/dejavu/DejaVu'
import sys; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from labels import NAMES
def font(sz, k='Serif-Bold'): return ImageFont.truetype(f'{D}{k}.ttf', sz)
if __name__ == '__main__':
    S = Image.new('RGBA', (2048, 2048), (0, 0, 0, 0))
    def fit(d, y, t, sz, col, w=440, k='Serif-Bold', x=256):
        while sz > 8 and d.textlength(t, font(sz, k)) > w: sz -= 1
        d.text((x, y), t, col, font(sz, k), anchor='mm')
    def flag(d, x, y, s, a=255): d.polygon([(x, y), (x+2.2*s, y+.55*s), (x+1.7*s, y+.75*s), (x+2.2*s, y+.95*s), (x, y+1.5*s)], (176, 24, 22, a)); d.polygon([(x+.62*s+.32*s*(1 if i % 2 == 0 else .42)*np.sin(i*np.pi/5), y+.75*s-.32*s*(1 if i % 2 == 0 else .42)*np.cos(i*np.pi/5)) for i in range(10)], (245, 243, 235, a))
    def cell(n):
        im = Image.new('RGBA', (512, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ink, st = (18, 18, 20, 255), (26, 22, 18, 235); SA = 'Sans-Bold'
        paper = lambda c, e=None, w=4, box=(10, 10, 501, 245), rad=10: d.rounded_rectangle(box, rad, fill=(*c, 255), outline=(*(e or c), 255), width=w)
        if n == 'titanic': fit(d, 128, 'S. S.  T I T A N I C', 60, ink, 490)
        elif n == 'liverpool': fit(d, 128, 'L I V E R P O O L', 60, ink, 470)
        elif n in ('wanted', 'notwanted'):
            c = (190, 30, 26) if n == 'wanted' else (28, 60, 130); paper((236, 228, 206), c, 9); flag(d, 34, 30, 34); fit(d, 52, 'WHITE STAR LINE', 34, (*c, 255), 330, x=300); fit(d, 128, 'WANTED' if n == 'wanted' else 'NOT WANTED', 74, (*c, 255), 440); fit(d, 192, 'R.M.S. TITANIC    ROOM ......', 24, ink, 440); fit(d, 222, 'SOUTHAMPTON  –  NEW YORK', 19, ink, 420, 'Serif')
        elif n == 'cabin': paper((222, 205, 160), (90, 60, 30), 6); fit(d, 44, 'FIRST CLASS', 34, ink); fit(d, 118, f'C {r.integers(50, 120)}', 92, (30, 30, 80, 255), k='Serif'); fit(d, 200, 'BAGGAGE  –  S.S. TITANIC', 28, ink)
        elif n == 'hotel1': paper((214, 170, 60), (120, 24, 20), 12, (60, 10, 451, 245), 116); fit(d, 70, 'GRAND HOTEL', 38, (120, 24, 20, 255), 300); d.rectangle((150, 100, 361, 158), fill=(250, 240, 214, 255)); [d.rectangle((158+20*i, 108, 168+20*i, 124), fill=(120, 24, 20, 255)) for i in range(10)]; [d.rectangle((158+20*i, 134, 168+20*i, 150), fill=(120, 24, 20, 255)) for i in range(10)]; fit(d, 186, 'PARIS', 46, (120, 24, 20, 255), 300)
        elif n == 'hotel2': paper((30, 74, 92), (235, 226, 196), 8); fit(d, 60, 'HOTEL BELLEVUE', 44, (240, 232, 205, 255)); d.polygon([(90, 190), (170, 100), (215, 145), (270, 92), (380, 190)], (240, 240, 236, 255)); d.rectangle((60, 190, 452, 196), fill=(240, 232, 205, 255)); fit(d, 218, 'LUZERN', 30, (240, 232, 205, 255))
        elif n == 'hotel3': paper((238, 232, 214), (40, 90, 50), 10); fit(d, 72, 'CHERBOURG', 58, (40, 90, 50, 255)); d.line((60, 116, 452, 116), (40, 90, 50, 255), 4); fit(d, 156, 'TRAIN TRANSATLANTIQUE', 30, (150, 40, 30, 255)); fit(d, 208, '10 AVRIL 1912', 30, ink, k='Serif')
        elif n == 'royalmail': fit(d, 70, 'ROYAL MAIL', 76, st, 470); fit(d, 136, 'G      R', 62, st); d.polygon([(226, 150), (226, 122), (241, 136), (256, 114), (271, 136), (286, 122), (286, 150)], st); fit(d, 205, 'SOUTHAMPTON', 40, st, k=SA)
        elif n == 'usmail': fit(d, 90, 'U. S. MAIL', 88, st, 470); fit(d, 180, 'NEW YORK  N.Y.', 46, st, k=SA)
        elif n == 'registered': d.rectangle((40, 40, 472, 216), outline=(160, 28, 24, 235), width=9); fit(d, 104, 'REGISTERED', 62, (160, 28, 24, 235), 400); fit(d, 170, f'No. {r.integers(100, 999)}', 44, (160, 28, 24, 235))
        elif n == 'mailtag': paper((216, 200, 160), (110, 90, 60), 4); fit(d, 80, 'LONDON  E.C.', 44, ink); fit(d, 140, 'NEW YORK', 58, ink); fit(d, 200, '10 AP 12', 34, (60, 40, 90, 255), k='SansMono-Bold')
        elif n.startswith('initials'): fit(d, 128, dict(initials1='J. H. M.', initials2='E. W. C.', initials3='A. V. R.')[n], 118, (232, 222, 196, 240) if n != 'initials3' else st)
        elif n == 'number': fit(d, 128, f'{r.integers(1000, 9999)}', 150, st, k=SA)
        elif n == 'burgee': flag(d, 110, 20, 140)
        else:
            T = dict(southampton=('W. S. L.', 'SOUTHAMPTON'), newyork=('NEW YORK', 'VIA SOUTHAMPTON'), fragile=('FRAGILE', 'HANDLE WITH CARE'), sideup=('THIS SIDE UP', ''), flour=('FLOUR', '140 LBS'), coffee=('COFFEE', 'SANTOS'), tea=('CEYLON TEA', '100 LBS NETT'), rice=('RICE', '112 LBS'), sugar=('SUGAR', 'LONDON'), potatoes=('POTATOES', '1 CWT'), cotton=('COTTON', 'MANCHESTER'), books_=('BOOKS', 'NEW YORK'), wine=('BORDEAUX', '12 BOUTEILLES'), lace=('LACE', 'NOTTINGHAM'), machinery=('MACHINERY', 'BELFAST'))[n]
            fit(d, 92 if T[1] else 110, T[0], 92, st, 460, SA); T[1] and fit(d, 180, T[1], 46, st, 430, SA)
            if n == 'sideup': d.polygon([(256, 160), (300, 205), (270, 205), (270, 246), (242, 246), (242, 205), (212, 205)], st)
        a = np.asarray(im).astype(float); nz = gf(r.standard_normal((256, 512)), 1.6); nz /= nz.std(); w = gf(r.standard_normal((256, 512)), 22); w /= w.std(); paperlike = n in ('wanted', 'notwanted', 'cabin', 'hotel1', 'hotel2', 'hotel3', 'mailtag')
        if paperlike: a[..., :3] *= (1+.05*w+.025*nz)[..., None]; a[..., 3] *= 1
        elif n not in ('titanic', 'liverpool', 'burgee'): a[..., 3] *= np.clip(1.25+.45*w+.38*nz, 0, 1)      # worn stencil
        return Image.fromarray(np.clip(a, 0, 255).astype('u1'))
    for i, n in enumerate(NAMES): S.paste(cell(n), ((i % 4)*512, (i//4)*256))
    a = np.asarray(S).copy(); h = a[..., 3] < 8                        # colour bleeds under the transparent parts so that mips stay clean
    from scipy.ndimage import distance_transform_edt as edt
    j = edt(h, return_distances=False, return_indices=True); a[..., :3] = a[..., :3][tuple(j)]; Image.fromarray(a).save(O/'labels.png'); print('labels', len(NAMES))
