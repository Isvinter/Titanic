"""eye.py dir ...: brightness over time of a series name~frames (Tools/shots.sh, 30 frames a second) after a step between two places: how long the eye takes."""
import pathlib, sys
import numpy as np
from PIL import Image
for d in sys.argv[1:]:
    d = pathlib.Path(d); t = 0; last = None; print(d.name)
    for l in (d/'l.txt').read_text().splitlines():
        n, _, *p = l.split(); t = 0 if p != last else t; t += int(n.split('~')[1]); last = p; a = np.asarray(Image.open(d/(n+'.png')).convert('L')).astype(float); print(f'  {n:8} {t/30:5.2f} s  mean {a.mean():6.1f}  median {np.median(a):4.0f}  burnt out {100*(a > 250).mean():5.1f} %')
