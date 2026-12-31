"""gallery.py name ...: contact pictures of single fittings under neutral light -> build/gallery/g<n>.png (six per picture)."""
import os, pathlib, subprocess, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT/'Tools')); import props, details, details2, details3, details4, details5, details6, machines, people, exterior; LIB = {**people.LIB, **props.LIB, **exterior.LIB, **details.LIB, **details2.LIB, **details3.LIB, **details4.LIB, **details5.LIB, **details6.LIB, **machines.LIB}
O = ROOT/'build/gallery'; O.mkdir(parents=True, exist_ok=True); N = [n for a in sys.argv[1:] for n in ([a] if a in LIB else [k for k in LIB if k.startswith(a)])]; K = int(os.environ.get('K', 6)); P, S = [], []
for g in range(0, len(N), K):
    x = 300+(g//K)*30; y = 0
    for n in N[g:g+K]:
        V = LIB[n][0]().arrays()[0].reshape(-1, 3); lo, hi = V.min(0), V.max(0); w = max(hi[1]-lo[1], .12); hang = lo[2] < -.05; k = 1/max(w, hi[2]-lo[2], (hi[0]-lo[0])*.8); y += .62; z = 120-(lo[2] if hang else 0)*1
        P.append(f'{n} {x} {y*3/k/3 if 0 else 0} {z} 0'); y += .62; S.append((g//K, n, (lo+hi)/2, max(w, hi[2]-lo[2], (hi[0]-lo[0])*.9), z))
L, G, i = [], [], 0
for j, (g, n, c, s, z) in enumerate(S):                                 # every piece gets its own place, camera at a distance that fits it
    x = 300+j*12; G += [f'{n} {x} 0 {z} 0', f'light {x+2.2*s} {1.6*s} {z+c[2]+1.8*s} {26*s*s}', f'light {x+1.6*s} {-2.2*s} {z+c[2]+.9*s} {12*s*s}', f'panel_floor {x} 0 {z+(c[2]-s if c[2] < 0 else 0)} 0']
    d = 1.75*s; a = np.radians(28); L.append(f'{j:02d}_{n} 0 {x+c[0]+d*np.cos(a):.3f} {d*np.sin(a):.3f} {z+c[2]+.55*s:.3f} {np.degrees(a)+180:.0f} {-np.degrees(np.arctan2(.55*s, d)):.0f} 42')
(O/'g.txt').write_text('\n'.join(G)); (O/'s.txt').write_text('\n'.join(L)); [f.unlink() for f in O.glob('[0-9]*.png')]
subprocess.run([str(ROOT/'Tools/shots.sh'), str(O/'s.txt'), f'-gallery={O}/g.txt', '-lit'], env={**os.environ, 'RX': '480', 'RY': '480', 'LIMIT': os.environ.get('LIMIT', '110'), 'N': '4', 'LOG': str(ROOT/'build/gallery.log')})
subprocess.run([sys.executable, str(ROOT/'Tools/sheet.py'), str(O/'sheet.jpg'), os.environ.get('C', str(min(8, len(L)))), *[str(O/(l.split()[0]+'.png')) for l in L]])
