"""Recortes del facsímil para la vista partida y para la portada.

Uso: python3 tools/recortes.py <carpeta del libro> <facsimil.pdf>
Lee <libro>/figuras/recortes.json: {"N": [página_pdf, [x0, y0, x1, y1]]}, con coordenadas en una
imagen de la página a 150 ppp reducida al 62 % (es decir, en píxeles de 93 ppp).
Escribe <libro>/texto/facsimil/fig-N.jpg. Si metadata.json trae "cover_crop": [página, [x0,y0,x1,y1]]
(en píxeles a 150 ppp, solo papel, sin fondo), escribe también <libro>/portada/portada.jpg.
Requiere pdftoppm (poppler) y Pillow.
"""
import json, os, subprocess, sys, tempfile
from PIL import Image

book, pdf = sys.argv[1:3]
tmp = tempfile.mkdtemp()


def page(n):
    out = os.path.join(tmp, f"p{n}")
    if not os.path.exists(out + ".png"):
        subprocess.run(["pdftoppm", "-f", str(n), "-l", str(n), "-r", "150", "-png", "-singlefile", pdf, out], check=True)
    return Image.open(out + ".png")


crops = json.load(open(f"{book}/figuras/recortes.json"))
os.makedirs(f"{book}/texto/facsimil", exist_ok=True)
for k, (p, box) in crops.items():
    page(p).crop(tuple(int(v / 0.62) for v in box)).convert("RGB").save(f"{book}/texto/facsimil/fig-{k}.jpg", quality=82)
md = json.load(open(f"{book}/metadata.json"))
if md.get("cover_crop"):
    p, box = md["cover_crop"]
    im = page(p).crop(tuple(box)).convert("RGB")
    im.thumbnail((480, 700))
    os.makedirs(f"{book}/portada", exist_ok=True)
    im.save(f"{book}/portada/portada.jpg", quality=84)
print(len(crops), "recortes")
