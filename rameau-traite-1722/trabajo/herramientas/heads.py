"""Detección aproximada de cabezas de nota (rombos) en un recorte a 300 ppp.

python3 heads.py N [clave1 clave2 …]
Imprime, por pentagrama, las cabezas (x, paso diatónico respecto a la línea inferior) y, si se da la
clave, la altura (p. ej. G2 → la línea inferior es mi4). También escribe /tmp/rp/hd{N}.png con las
detecciones marcadas para revisarlas.
"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

n = sys.argv[1]
clefs = sys.argv[2:]
c = json.load(open('/home/claude/ricercata/rameau-traite-1722/figuras/recortes.json'))
p, b = c[n]
im = Image.open(f'/tmp/rp/h{p}.png').convert('L')
k = 300 / 93
box = [int(v * k) for v in b]
g = np.array(im.crop(box))
dark = g < 128
h, w = dark.shape

# líneas: filas con muchos píxeles oscuros en tramos largos
prof = dark.mean(axis=1)
rows = [y for y in range(h) if prof[y] > 0.35]
L = []
for y in rows:
    if L and y - L[-1][-1] <= 2:
        L[-1].append(y)
    else:
        L.append([y])
lines = [(sum(l) / len(l), len(l)) for l in L]
# agrupar en pentagramas de 5 líneas equidistantes
staves = []
i = 0
ys = [y for y, _ in lines]
while i + 4 < len(ys):
    grp = ys[i:i + 5]
    d = np.diff(grp)
    if d.min() > 12 and d.max() < 1.35 * d.min():
        staves.append(grp)
        i += 5
    else:
        i += 1

# quitar líneas del pentagrama
m = dark.copy()
for y, t in lines:
    y0 = int(y - t / 2 - 1); y1 = int(y + t / 2 + 2)
    band = m[y0:y1]
    # conserva píxeles que tienen tinta justo encima y debajo (cabezas cruzadas por la línea)
    above = dark[max(0, y0 - 2)]
    below = dark[min(h - 1, y1 + 1)]
    keep = above & below
    m[y0:y1] = band & keep
m = ndimage.binary_opening(m, structure=np.ones((3, 3)))
lab, nl = ndimage.label(m)
objs = ndimage.find_objects(lab)
NAMES = "cdefgab"
CLEF = {"G2": ("e", 4), "G1": ("g", 4), "C1": ("c", 4), "C2": ("a", 3), "C3": ("f", 3), "C4": ("d", 3),
        "F3": ("b", 2), "F4": ("g", 2), "F5": ("e", 2)}


def pitch(step, clef):
    base, octv = CLEF[clef]
    idx = NAMES.index(base) + octv * 7 + step
    return f"{NAMES[idx % 7]}{idx // 7}"


out = {s: [] for s in range(len(staves))}
dr = ImageDraw.Draw(im := Image.fromarray(np.uint8(255 - dark * 200)).convert('RGB'))
for j, sl in enumerate(objs):
    hh = sl[0].stop - sl[0].start
    ww = sl[1].stop - sl[1].start
    if not (14 <= hh <= 34 and 12 <= ww <= 34):
        continue
    area = (lab[sl] == j + 1).sum()
    if area < 0.25 * hh * ww:
        continue
    cy = (sl[0].start + sl[0].stop) / 2
    cx = (sl[1].start + sl[1].stop) / 2
    # pentagrama más cercano
    best = None
    for si, st in enumerate(staves):
        gap = (st[-1] - st[0]) / 4
        if st[0] - 3.5 * gap <= cy <= st[-1] + 3.5 * gap:
            best = si
    if best is None:
        continue
    st = staves[best]
    gap = (st[-1] - st[0]) / 4
    step = round((st[-1] - cy) / (gap / 2))
    out[best].append((int(cx), step, area / (hh * ww)))
    dr.rectangle([sl[1].start, sl[0].start, sl[1].stop, sl[0].stop], outline=(255, 0, 0))
    dr.text((sl[1].stop + 1, sl[0].start), str(step), fill=(0, 0, 255))
for si in out:
    lst = sorted(out[si])
    cl = clefs[si] if si < len(clefs) else None
    print(f"staff {si + 1}:", " ".join(f"{x}:{pitch(s, cl) if cl else s}{'*' if f > 0.62 else ''}" for x, s, f in lst))
im.save(f'/tmp/rp/hd{n}.png')
