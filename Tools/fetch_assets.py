"""Download the CC0 textures (ambientcg.com) and CC0 photographs of paintings (Cleveland Museum of Art, Open Access) listed below into Assets/tex and Assets/paintings. Checksums are pinned in Data/assets.lock.json."""
import concurrent.futures as cf, hashlib, io, json, pathlib, re, urllib.request, zipfile
ROOT = pathlib.Path(__file__).resolve().parent.parent; OUT = ROOT/'Assets/tex'; LOCK = ROOT/'Data/assets.lock.json'
SETS = '''Wood058 Wood066 Wood060 Wood095 WoodFloor039 WoodFloor070 Wallpaper001A Metal038 Metal062C Metal046B MetalPlates003 DiamondPlate009 Metal048C Metal025
Tiles107 Tiles133A Tiles131 Tiles074 Tiles132A Marble012 Marble016 Fabric026 Fabric022 Fabric028 Fabric082A Fabric062 Leather011 Leather031 Wicker008A Rope001 Snow006 Ice003 Tiles093 Fabric045'''.split()
# accession number: painter, title; the order is that of the atlas cells in gen_prints.py (twelve landscapes, marines and still lifes, then four portraits, last the overmantel of the smoking room)
PAINTINGS = {'2004.35': 'Fitz Henry Lane, Harbor of Boston, with the City in the Distance', '1986.73': 'Eugene Boudin, View of Bordeaux, from the Quai des Chartrons', '1967.63': 'Jacob van Ruisdael, Low Waterfall in a Wooded Landscape', '1973.2': 'Salomon van Ruysdael, Castle on a River',
    '1994.106': 'Alvan Fisher, A Calm Watering Place', '1915.723': 'Emilie Preyer, Still Life with Fruit', '1915.717': 'Jordanus Hoorn, View of the Village of Eemnes', '1948.461': 'Julius Caesar Ibbetson, A Storm Behind the Isle of Wight',
    '1984.59': 'Thomas Gainsborough, Rocky, Wooded Landscape with a Dell and Weir', '1980.251': 'Antoine-Claude Ponthus-Cinier, Chateauvieux-sur-Suran', '1927.388': 'George Inness, A Winter Sky', '1915.690': 'Hendrik Dirk Kruseman van Elten, Landscape near Granby, Connecticut',
    '1947.206': 'Samuel Lovett Waldo, Portrait of a Man', '1920.514': 'Joshua Reynolds, Portrait of Mrs. George Collier', '1993.237': '?, Portrait of a Man', '1920.3919': 'John Smibert, Portrait of a Woman (Judith Colman Bulfinch?)', '1965.234': 'William Bradford, Labrador Coast'}
KEEP = ('Color', 'NormalDX', 'Roughness', 'Metalness', 'AmbientOcclusion', 'Displacement', 'Opacity')
def one(n):
    d = OUT/n
    if d.exists() and any(d.glob('*_Color.jpg')): return n, None
    q = urllib.request.Request(f'https://ambientcg.com/get?file={n}_2K-JPG.zip', headers={'User-Agent': 'asset-fetch/1.0'})
    b = urllib.request.urlopen(q, timeout=120).read(); h = hashlib.sha256(b).hexdigest(); d.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        for m in z.namelist():
            k = m.rsplit('_', 1)[-1]
            if '/' not in m and k.endswith('.jpg') and k[:-4] in KEEP: (d/f'{n}_{k}').write_bytes(z.read(m))
    return n, h
def painting(n):
    f = ROOT/f'Assets/paintings/{n}.jpg'; f.parent.mkdir(parents=True, exist_ok=True)
    if f.exists(): return 'painting '+n, None
    b = urllib.request.urlopen(urllib.request.Request(f'https://openaccess-cdn.clevelandart.org/{n}/{n}_print.jpg', headers={'User-Agent': 'asset-fetch/1.0'}), timeout=120).read(); f.write_bytes(b); return 'painting '+n, hashlib.sha256(b).hexdigest()
# Body data of the MakeHuman project: base mesh, shape targets, skeleton, skin weights, eyes. CC0 (LICENSE.md of the project, section C); only data files, none of its program code (AGPL).
MH = 'https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/'; MHLIST = ROOT/'Data/makehuman.txt'
def human(p):
    f = ROOT/'Assets/mh'/p; f.parent.mkdir(parents=True, exist_ok=True)
    if f.exists(): return 'mh '+p, None
    b = urllib.request.urlopen(urllib.request.Request(MH+p, headers={'User-Agent': 'asset-fetch/1.0'}), timeout=120).read(); f.write_bytes(b); return 'mh '+p, hashlib.sha256(b).hexdigest()
# Faces, hair, brows, lashes, eyes and shoes from the system assets pack of the same project (every file in it marked CC0). Only the members needed are read out of the 280 MB archive.
PACK = 'https://files2.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip'
WANT = r'skins/(young|middleage|old)_caucasian_(male|female)2?/.*diffuse\d?\.png|skins/(young|middleage)_asian_(male|female)/.*png|hair/(short0[1-4]|ponytail01|bob01|long01)/.*(obj|mhclo|diffuse\.png)|eyebrows/eyebrow0(01|02|05|06|09|10|12)/.*(obj|mhclo|png)|eyelashes/eyelashes0[12]/.*(obj|mhclo|png)|eyes/high-poly/.*(obj|mhclo)|eyes/materials/(blue|brown|grey|green|brownlight)_eye\.png|clothes/shoes0[134]/.*(obj|mhclo|diffuse\.png)'
class Remote(io.RawIOBase):                                            # a file on the web server, read piecewise
    def __init__(s, url): s.url, s.p = url, 0; r = s.get('bytes=0-0'); s.n = int(r.headers['Content-Range'].split('/')[1])
    def get(s, rng): return urllib.request.urlopen(urllib.request.Request(s.url, headers={'User-Agent': 'asset-fetch/1.0', 'Range': rng}), timeout=120)
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s, o, w=0): s.p = o if w == 0 else s.p+o if w == 1 else s.n+o; return s.p
    def readinto(s, b):
        n = min(len(b), s.n-s.p)
        if n <= 0: return 0
        d = s.get(f'bytes={s.p}-{s.p+n-1}').read(); b[:len(d)] = d; s.p += len(d); return len(d)
def pack():
    O = ROOT/'Assets/mhs'; done = O/'done.txt'
    if done.exists() and done.read_text() == WANT: return 'mh pack', None
    h = hashlib.sha256()
    with zipfile.ZipFile(io.BufferedReader(Remote(PACK), 1 << 20)) as z:
        for m in sorted(z.namelist()):
            if re.fullmatch(WANT, m) and '..' not in m: f = O/m; f.parent.mkdir(parents=True, exist_ok=True); b = z.read(m); h.update(m.encode()+b); f.write_bytes(b)
    done.write_text(WANT); return 'mh pack', h.hexdigest()
if __name__ == '__main__':
    lock = json.loads(LOCK.read_text()) if LOCK.exists() else {}
    with cf.ThreadPoolExecutor(6) as ex:
        for n, h in [*ex.map(one, SETS), *ex.map(painting, PAINTINGS), *ex.map(human, MHLIST.read_text().split()), pack()]:
            if h and lock.setdefault(n, h) != h: print('CHECKSUM CHANGED', n)
    LOCK.write_text(json.dumps(lock, indent=1, sort_keys=True)+'\n'); print(len(list(OUT.glob('*/*_Color.jpg'))), 'of', len(SETS), 'sets,', len(list((ROOT/'Assets/paintings').glob('*.jpg'))), 'of', len(PAINTINGS), 'paintings,', sum(f.is_file() for f in (ROOT/'Assets/mh').rglob('*')), 'body data files')
