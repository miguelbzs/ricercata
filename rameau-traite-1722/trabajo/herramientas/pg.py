"""Prepara una página para revisar: imagen recortada (view/p-NNN.png) y OCR limpio en pantalla."""
import sys, subprocess
from PIL import Image
for a in sys.argv[1:]:
    n=int(a); f=f'/home/claude/src/rameau/png/p-{n:03d}.png'
    im=Image.open(f); w,h=im.size
    c=im.crop((int(w*.04),int(h*.025),int(w*.98),int(h*.975))); c.thumbnail((1568,1568)); c.save(f'/home/claude/src/rameau/view/p-{n:03d}.png')
    t=subprocess.run(['python3','/home/claude/ricercata/tools/ocr_limpiar.py',f'/home/claude/ricercata/rameau-traite-1722/fuente/ocr/p-{n:03d}.txt'],capture_output=True,text=True).stdout
    print(f'===== {n} =====');print(t)
