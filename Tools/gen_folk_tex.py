"""Textures of the people -> Assets/gen/folk: skin sheets (only face, throat and hands are kept), pores, hair, eyes, brows, lashes, shoes. From the CC0 files in Assets/mhs."""
import pathlib, numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import folk
R = pathlib.Path(__file__).resolve().parent.parent; I, O = R/'Assets/mhs', R/'Assets/gen/folk'; O.mkdir(parents=True, exist_ok=True)
A_SOOT = np.array([.16, .14, .13])
SKINS = dict(m_soot='young_caucasian_male2', m_young='young_caucasian_male', m_young2='young_caucasian_male2', m_young3='young_asian_male', m_mid='middleage_caucasian_male', m_mid2='middleage_asian_male', m_old='old_caucasian_male', f_young='young_caucasian_female', f_young2='young_caucasian_female2', f_mid='middleage_caucasian_female', f_mid2='middleage_asian_female', f_old='old_caucasian_female')
def normal(h, k): gy, gx = np.gradient(h); n = np.stack([-gx*k, -gy*k, np.ones_like(h)], -1); return n/np.linalg.norm(n, axis=-1, keepdims=True)
A = np.array; TONE = dict(m_soot=(0.193, 0.132, 0.100), m_young=(0.353, 0.236, 0.173), m_young2=(0.328, 0.216, 0.158), m_young3=(0.311, 0.208, 0.154), m_mid=(0.319, 0.204, 0.146), m_mid2=(0.302, 0.200, 0.146), m_old=(0.344, 0.224, 0.166), f_young=(0.378, 0.260, 0.196), f_young2=(0.361, 0.244, 0.185), f_mid=(0.353, 0.236, 0.177), f_mid2=(0.344, 0.232, 0.173), f_old=(0.353, 0.240, 0.181))
def skins():
    V, T, F, FT, G = folk.base(); f, reg = folk.skin_faces(); mask = Image.new('L', (2048, 2048)); d = ImageDraw.Draw(mask)
    for u in T[FT[f]]: d.polygon([(a*2048, (1-b)*2048) for a, b in u], fill=255)
    hole = np.asarray(mask.filter(ImageFilter.MaxFilter(9))) > 0
    for n, src in SKINS.items():
        im = np.asarray(Image.open(next((I/'skins'/src).glob('*.png'))).convert('RGB')).astype(float)/255; mean = im[np.asarray(mask) > 0].mean(0); im = np.where(hole[..., None], im, mean); out = np.zeros((2048, 1024, 3))+mean
        for (a, b, c, e), (l, t) in folk.ATLAS.values(): x0, x1, y0, y1 = int(a*2048), int(c*2048), int((1-e)*2048), int((1-b)*2048); w, h = min(x1-x0, 1024-l), min(y1-y0, 2048-t); out[t:t+h, l:l+w] = im[y0:y0+h, x0:x0+w]
        l = np.where(out < .04045, out/12.92, ((out+.055)/1.055)**2.4); w = l[300:900, 100:600].reshape(-1, 3).mean(0); l = l*A(TONE[n])/w; y = l@[.3, .59, .11]; y = y[..., None]; l = y*(l/y)**.92           # the sheets are photographs with their own light: bring the cheek to a measured reflectance
        l[..., 0] = np.minimum(l[..., 0], l[..., 1]*1.95); l[..., 2] = np.maximum(l[..., 2], l[..., 1]*.55); out = np.clip(np.where(l < .0031308, l*12.92, 1.055*np.maximum(l, 1e-6)**(1/2.4)-.055), 0, 1)
        if n == 'm_soot': q = np.random.default_rng(8); z = sum(np.asarray(Image.fromarray(np.uint8(q.random((2048//k, 1024//k))*255)).resize((1024, 2048), Image.BICUBIC).filter(ImageFilter.GaussianBlur(k/3))).astype(float)/255*w for k, w in ((128, .42), (40, .30), (14, .18), (5, .10))); z = np.clip((z-.40)*3.4, 0, 1)[..., None]*.78; out = out*(1-z)+out*A_SOOT*z
        g = Image.fromarray((out*255).astype(np.uint8)); L = np.asarray(g.convert('L')).astype(float)/255; lo = np.asarray(g.convert('L').filter(ImageFilter.GaussianBlur(7))).astype(float)/255; hi = L-lo; q = np.random.default_rng(3); nz = np.asarray(Image.fromarray((q.random((2048, 1024))*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1))).astype(float)/255-.5
        N = normal(np.clip(hi, -.1, .1)+nz*.10, 5.); Image.fromarray(np.uint8(np.clip(N*.5+.5, 0, 1)*255)).save(O/f'skin_{n}_n.png'); g.save(O/f'skin_{n}_c.png')
def rest():
    for k in ('short01', 'short02', 'short03', 'short04', 'ponytail01', 'bob01', 'long01'):
        im = Image.open(next((I/'hair'/k).glob('*diffuse.png'))).convert('RGBA').resize((1024, 1024), Image.LANCZOS); a = np.asarray(im).astype(float)/255; L = a[..., :3]@[.3, .59, .11]; w = a[..., 3] > .5; L = np.clip(.5+(L-L[w].mean())/max(L[w].std(), 1e-3)*.14, .08, 1); Image.fromarray(np.uint8(np.stack([L, L, L, a[..., 3]], -1)*255)).save(O/f'hair_{k}.png')
    for k in ('001', '002', '005', '006', '009', '010', '012'): a = np.asarray(Image.open(I/f'eyebrows/eyebrow{k}/eyebrow{k}.png').convert('RGBA').resize((512, 512))); Image.fromarray(a).save(O/f'brow_{k}.png')
    for k in '12': Image.open(next((I/f'eyelashes/eyelashes0{k}').glob('*.png'))).convert('RGBA').save(O/f'lash_{k}.png')
    for k in ('blue', 'brown', 'grey', 'green', 'brownlight'): im = Image.open(I/f'eyes/materials/{k}_eye.png').convert('RGBA'); bg = Image.new('RGBA', im.size, (235, 228, 222, 255)); bg.alpha_composite(im); bg.convert('RGB').resize((512, 512), Image.LANCZOS).save(O/f'eye_{k}.png'); im.split()[3].resize((512, 512)).save(O/f'eyea_{k}.png')
    for k in '134': a = np.asarray(Image.open(next((I/f'clothes/shoes0{k}').glob('*diffuse.png'))).convert('RGB').resize((1024, 1024), Image.LANCZOS)).astype(float); so = np.clip((a[..., 2]-a[..., 0]*1.02)/14, 0, 1)[..., None]*(a.mean(-1, keepdims=True) > 90); Image.fromarray(np.uint8(a*(1-so)+a*.16*so)).save(O/f'shoe_0{k}.png')   # the lilac socks made black
    q = np.random.default_rng(5); s = np.repeat(q.random((1, 512)), 512, 0); s = np.asarray(Image.fromarray(np.uint8(s*255)).filter(ImageFilter.GaussianBlur(1))).astype(float)/255; Image.fromarray(np.uint8(np.clip(.28+.55*s, 0, 1)*255)).save(O/'hairknot.png')
skins(); rest(); print(len(list(O.glob('*.png'))), 'textures of people')
