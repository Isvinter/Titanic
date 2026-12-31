"""sheet.py out.jpg cols a.png b.png ... : contact sheet"""
import sys, pathlib
from PIL import Image, ImageDraw
o, c, f = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; W = 1900//c; T = []
for p in f: i = Image.open(p).convert('RGB'); i = i.resize((W, i.height*W//i.width), 3); ImageDraw.Draw(i).text((6, 4), pathlib.Path(p).stem, fill='yellow'); T.append(i)
H = T[0].height; S = Image.new('RGB', (W*c, H*((len(T)+c-1)//c)))
for k, i in enumerate(T): S.paste(i, (k % c*W, k//c*H))
S.save(o, quality=88)
