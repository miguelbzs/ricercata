"""Detecta solapamientos en las figuras SVG: texto sobre trazos y texto sobre texto.

Uso: python3 tools/revisar_figuras.py <carpeta con fig-*.svg> [--png <carpeta>]
Para cada figura:
  1. la dibuja en Chrome sin cabeza a 900 px de ancho y mide la caja de cada <text>;
  2. la vuelve a dibujar con los textos ocultos y busca tinta dentro de cada caja (texto sobre trazo);
  3. compara las cajas entre sí (texto sobre texto).
Devuelve código 1 si encuentra algún solapamiento. Requiere google-chrome (o chromium) y Pillow, y las fuentes de la web en ~/.fonts (o RICERCATA_FONTS):
  npm pack @fontsource/noto-serif @fontsource/noto-music @fontsource/noto-sans  y copiar sus files/*.woff2.
Los textos con class="clef" (claves, que van sobre el pentagrama a propósito) no se comprueban.
Cada carácter se mide con su caja (con 1 px de margen a los lados), así que también cuenta el roce.
"""
import glob, json, os, re, shutil, subprocess, sys, tempfile
from PIL import Image

FONTS = os.environ.get("RICERCATA_FONTS", os.path.expanduser("~/.fonts"))


def font_css():
    """@font-face con las Noto de la web (paquetes @fontsource de npm), para medir con las mismas fuentes."""
    css = ""
    for fam, pre in (("Noto Serif", "noto-serif"), ("Noto Music", "noto-music"), ("Noto Sans", "noto-sans")):
        for f in sorted(glob.glob(os.path.join(FONTS, pre + "-*.woff2"))):
            st = "italic" if "-italic" in f else "normal"
            wt = re.search(r"-(\d00)-", f).group(1)
            css += f"@font-face{{font-family:'{fam}';src:url('file://{f}') format('woff2');font-style:{st};font-weight:{wt}}}"
    return css


CHROME = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
W = 900


def page(svg, hide):
    svg = re.sub(r'\sstyle="width:[^"]*"', "", svg, count=1)
    svg = svg.replace("<svg ", f'<svg id="f" style="width:{W}px;height:auto;display:block" ', 1)
    css = "text{visibility:hidden}" if hide else ""
    # una caja por carácter (getExtentOfChar), para que el texto curvo o girado no dé falsos positivos
    js = ("" if hide else
          "<script>window.onload=()=>{const out=[];document.querySelectorAll('#f text:not(.clef)').forEach((t,ti)=>{"
          "const n=t.getNumberOfChars(),m=t.getScreenCTM(),s=t.textContent;if(!m)return;"
          "for(let i=0;i<n;i++){let r;try{r=t.getExtentOfChar(i)}catch(e){continue}if(!(r.width>0&&r.height>0))continue;"
          "const P=[[r.x,r.y],[r.x+r.width,r.y],[r.x,r.y+r.height],[r.x+r.width,r.y+r.height]].map(([x,y])=>{"
          "const p=new DOMPoint(x,y).matrixTransform(m);return [p.x,p.y]});"
          "const xs=P.map(p=>p[0]),ys=P.map(p=>p[1]);"
          "out.push([Math.min(...xs),Math.min(...ys),Math.max(...xs)-Math.min(...xs),Math.max(...ys)-Math.min(...ys),ti,s.trim()])}});"
          "document.getElementById('o').textContent=JSON.stringify(out)}</script>")
    return (f'<html><head><style>{font_css()}body{{margin:0;background:#fff;color:#000}}{css}</style></head><body>'
            f'{svg}<pre id="o"></pre>{js}</body></html>')


def run(args):
    return subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                           "--virtual-time-budget=4000", "--allow-file-access-from-files"] + args, capture_output=True, text=True, timeout=90)


def check(path, tmp, png_dir=None):
    svg = open(path).read()
    a, b = os.path.join(tmp, "a.html"), os.path.join(tmp, "b.html")
    open(a, "w").write(page(svg, False))
    open(b, "w").write(page(svg, True))
    dom = run(["--dump-dom", "file://" + a]).stdout
    m = re.search(r'<pre id="o">(.*?)</pre>', dom, re.S)
    boxes = json.loads(m.group(1).replace("&quot;", '"').replace("&amp;", "&")) if m and m.group(1).strip() else []
    shot = os.path.join(tmp, "b.png")
    run([f"--window-size={W},2400", f"--screenshot={shot}", "file://" + b])
    im = Image.open(shot).convert("L")
    px = im.load()
    problems = []
    hit = {}
    for x, y, w, h, ti, t in boxes:
        x0, x1 = int(x - 1), int(x + w + 1)
        y0, y1 = int(y + h * .2), int(y + h * .85)
        ink = sum(1 for i in range(max(x0, 0), min(x1, im.width)) for j in range(max(y0, 0), min(y1, im.height))
                  if px[i, j] < 140)
        if ink >= 3:
            hit.setdefault((ti, t), 0)
            hit[(ti, t)] += 1
    for (ti, t), n in hit.items():
        problems.append(f"texto sobre trazo: «{t}» ({n} caracteres)")
    seen = set()
    for i in range(len(boxes)):
        for k in range(i + 1, len(boxes)):
            ax, ay, aw, ah, ai, at = boxes[i]
            bx, by, bw, bh, bi, bt = boxes[k]
            if ai == bi or (ai, bi) in seen:
                continue
            ox = min(ax + aw * .85, bx + bw * .85) - max(ax + aw * .15, bx + bw * .15)
            oy = min(ay + ah * .75, by + bh * .75) - max(ay + ah * .3, by + bh * .3)
            if ox > 0 and oy > 0:
                seen.add((ai, bi))
                problems.append(f"texto sobre texto: «{at}» / «{bt}»")
    if png_dir:
        run([f"--window-size={W},2400", "--screenshot=" + os.path.join(png_dir, os.path.basename(path) + ".png"), "file://" + a])
    return problems


if __name__ == "__main__":
    d = sys.argv[1]
    png_dir = sys.argv[sys.argv.index("--png") + 1] if "--png" in sys.argv else None
    if png_dir:
        os.makedirs(png_dir, exist_ok=True)
    tmp = tempfile.mkdtemp()
    bad = 0
    for f in sorted(glob.glob(os.path.join(d, "fig-*.svg")), key=lambda f: [int(n) if n.isdigit() else n for n in re.split(r"(\d+)", f)]):
        p = check(f, tmp, png_dir)
        if p:
            bad += 1
            print(os.path.basename(f))
            for x in p:
                print("   ", x)
    print("sin solapamientos" if not bad else f"{bad} figuras con solapamientos")
    sys.exit(1 if bad else 0)
