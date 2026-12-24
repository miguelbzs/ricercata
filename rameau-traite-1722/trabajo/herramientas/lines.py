"""python3 lines.py N [x0 x1 en fracción] → y de las líneas del pentagrama (px de zf, ancho 1500)"""
import sys, json, numpy as np
from PIL import Image
im = np.array(Image.open(f'/tmp/rp/z{sys.argv[1]}.png').convert('L')) < 120
h, w = im.shape
x0, x1 = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0.0, 1.0)
sub = im[:, int(w*x0):int(w*x1)]
prof = sub.mean(axis=1)
thr = max(0.25, prof.max()*0.45)
ys = [y for y in range(h) if prof[y] > thr]
L = []
for y in ys:
    if L and y - L[-1][-1] <= 2: L[-1].append(y)
    else: L.append([y])
print([round(sum(l)/len(l)) for l in L])
