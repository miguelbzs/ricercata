"""python3 zf.py N [part y0 y1 en fracción]  → /tmp/rp/zN.png a 300 ppp"""
import json, sys, subprocess, os
from PIL import Image
n = sys.argv[1]
c = json.load(open('/home/claude/ricercata/rameau-traite-1722/figuras/recortes.json'))
p, b = c[n]
f = f'/tmp/rp/h{p}.png'
if not os.path.exists(f):
    subprocess.run(['pdftoppm', '-f', str(p), '-l', str(p), '-r', '300', '-gray', '-png', '-singlefile', '/home/claude/src/rameau/rameau.pdf', f[:-4]], check=True)
im = Image.open(f)
k = 300 / 93
box = [int(v * k) for v in b]
if len(sys.argv) > 3:
    y0, y1 = float(sys.argv[2]), float(sys.argv[3])
    h = box[3] - box[1]
    box = [box[0], box[1] + int(h * y0), box[2], box[1] + int(h * y1)]
im = im.crop(box)
if im.width > 1500:
    im = im.resize((1500, int(im.height * 1500 / im.width)))
im.save(f'/tmp/rp/z{n}.png')
print(im.size)
