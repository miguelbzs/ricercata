"""Imagen de lectura: recorte a 300 ppp binarizado, con el nombre de cada línea y espacio al margen.

python3 aid.py N clave1 clave2 … [--part a b] [--w 1500]
Escribe /tmp/rp/aN.png (o aN-<a>.png con --part, fracción horizontal a–b del recorte).
"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

args = sys.argv[1:]
n = args.pop(0)
part = None
W = 1500
if "--part" in args:
    i = args.index("--part"); part = (float(args[i + 1]), float(args[i + 2])); del args[i:i + 3]
if "--w" in args:
    i = args.index("--w"); W = int(args[i + 1]); del args[i:i + 2]
clefs = args
c = json.load(open('/home/claude/ricercata/rameau-traite-1722/figuras/recortes.json'))
p, b = c[n]
im = Image.open(f'/tmp/rp/h{p}.png').convert('L')
k = 300 / 93
box = [int(v * k) for v in b]
g = np.array(im.crop(box))
dark = g < 135
h, w = dark.shape
xa, xb = (0, w) if not part else (int(w * part[0]), int(w * part[1]))
prof = dark[:, xa:xb].mean(axis=1)
rows = [y for y in range(h) if prof[y] > 0.33]
L = []
for y in rows:
    if L and y - L[-1][-1] <= 2:
        L[-1].append(y)
    else:
        L.append([y])
ys = [sum(l) / len(l) for l in L]
staves = []
i = 0
while i + 4 < len(ys):
    grp = ys[i:i + 5]
    d = np.diff(grp)
    if d.min() > 12 and d.max() < 1.4 * d.min():
        staves.append(grp); i += 5
    else:
        i += 1
NAMES = "CDEFGAB"
CLEF = {"G2": ("E", 4), "G1": ("G", 4), "C1": ("C", 4), "C2": ("A", 3), "C3": ("F", 3), "C4": ("D", 3),
        "F3": ("B", 2), "F4": ("G", 2), "F5": ("E", 2)}
x0, x1 = (0, w) if not part else (int(w * part[0]), int(w * part[1]))
img = Image.fromarray(np.uint8(255 - dark[:, x0:x1] * 255)).convert('RGB')
M = 70
canvas = Image.new('RGB', (img.width + M, img.height), 'white')
canvas.paste(img, (M, 0))
dr = ImageDraw.Draw(canvas)
try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
except Exception:
    font = ImageFont.load_default()
for si, st in enumerate(staves):
    if si >= len(clefs) or clefs[si] == "-":
        continue
    base, octv = CLEF[clefs[si]]
    gap = (st[-1] - st[0]) / 4
    for step in range(-6, 15):
        y = st[-1] - step * gap / 2
        idx = NAMES.index(base) + octv * 7 + step
        name = f"{NAMES[idx % 7]}{idx // 7}"
        col = (200, 0, 0) if step % 2 == 0 else (0, 110, 220)
        dr.text((2 + (step % 2) * 30, y - 8), name, fill=col, font=font)
        if step % 2 == 1 or step < 0 or step > 8:
            dr.line([(M, y), (canvas.width, y)], fill=(170, 210, 255) if step % 2 else (255, 190, 190), width=1)
if canvas.width > W:
    canvas = canvas.resize((W, int(canvas.height * W / canvas.width)))
name = f'/tmp/rp/a{n}' + (f'-{part[0]}' if part else '') + '.png'
canvas.save(name)
print(name, canvas.size, len(staves), "pentagramas")
sc = canvas.width / (img.width + M)
for st in staves: print([round(v * sc) for v in st])
