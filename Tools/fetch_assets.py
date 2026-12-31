"""Download the CC0 textures (ambientcg.com) listed below into Assets/tex. Checksums are pinned in Data/assets.lock.json."""
import concurrent.futures as cf, hashlib, io, json, pathlib, urllib.request, zipfile
ROOT = pathlib.Path(__file__).resolve().parent.parent; OUT = ROOT/'Assets/tex'; LOCK = ROOT/'Data/assets.lock.json'
SETS = '''Wood058 Wood066 Wood060 Wood095 WoodFloor039 WoodFloor070 Wallpaper001A Metal038 Metal062C Metal046B MetalPlates003 DiamondPlate009 Metal048C Metal025
Tiles107 Tiles133A Tiles131 Tiles074 Tiles132A Marble012 Marble016 Fabric026 Fabric022 Fabric028 Fabric082A Fabric062 Leather011 Leather031 Wicker008A Rope001 Snow006 Ice003 Tiles093 Fabric045'''.split()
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
if __name__ == '__main__':
    lock = json.loads(LOCK.read_text()) if LOCK.exists() else {}
    with cf.ThreadPoolExecutor(6) as ex:
        for n, h in ex.map(one, SETS):
            if h and lock.setdefault(n, h) != h: print('CHECKSUM CHANGED', n)
    LOCK.write_text(json.dumps(lock, indent=1, sort_keys=True)+'\n'); print(len(list(OUT.glob('*/*_Color.jpg'))), 'of', len(SETS), 'sets')
