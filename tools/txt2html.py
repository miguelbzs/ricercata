"""Convierte una transcripción revisada (formato de texto de Ricercata) en el fragmento HTML de build_texto.py.

Uso: python3 tools/txt2html.py <carpeta del libro>
Lee <libro>/transcripcion/*.txt (en orden) y escribe <libro>/texto/_fragmento.html y <libro>/texto/figuras.json.

Formato (una línea en blanco separa párrafos; un párrafo puede seguir tras @pb sin línea en blanco):
  @sec <id> <clase>            abre una sección (los identificadores no cambian nunca)
  @h <texto>                   título de la sección (h2); @h2 <texto>: subtítulo (h2.sub)
  @art <n> <texto>             título de artículo (h3, id <sec>-art-<n>)
  @pb <n>                      página del PDF (para figuras y erratas; no se muestra)
  @note <signo> <texto>        nota del autor; se enlaza con la llamada [<signo>] del párrafo
  @fig [<título>|<subtítulo>]  figura en bloque (con su rótulo impreso, si lo tiene)
  {fig} / {figb}               figura dentro del párrafo (en línea / en bloque)
  @ftit <texto>                rótulo impreso de una tabla
  @html … @endhtml             HTML literal (tablas); %%T%% → identificador de tabla
  @list … @endlist             lista de líneas
  @end <texto>                 colofón de la sección
  @tocbook <n> <título>|<sub>  índice: libro;  @toc <cap>|<título>|<pág.>;  @tocart <cap>.<art>|<título>|<pág.>
  @toch <texto>  @tocp <texto> índice: rótulo de artículos y párrafo suelto
"""
import glob, json, os, re, sys

ROMAN = "I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII XXIV XXV XXVI XXVII " \
        "XXVIII XXIX XXX XXXI XXXII XXXIII XXXIV XXXV XXXVI XXXVII XXXVIII XXXIX XL XLI XLII XLIII XLIV".split()

book = sys.argv[1]
st = {"sec": None, "pc": {}, "figs": [], "pdf": None, "book": None}
out = []
para = []          # líneas del párrafo en curso
pnotes = []        # notas del autor pendientes
opened = False


def nid(kind):
    k = f"{st['sec']}-{kind}"
    st["pc"][k] = st["pc"].get(k, 0) + 1
    return f"{k}{st['pc'][k]}"


def fig(title="", pdf=None):
    n = len(st["figs"]) + 1
    st["figs"].append({"n": n, "pdf": pdf or st["pdf"], "sec": st["sec"], "title": re.sub(r"<[^>]+>", "", title)})
    return f"%%FIG{n}%%"


def head(t):
    """«CHAPITRE III. De l’origine…»: el número en una línea y el título debajo, como en el impreso."""
    m = re.match(r"((?:CHAPITRE|ARTICLE) [^.<]+\.)\s+(.*)", t)
    return f'{m.group(1)}<br><span class="hsub">{m.group(2)}</span>' if m else t


def join_lines(lines):
    s = ""
    for l in lines:
        if s.endswith("-") and l[:1].islower():
            s = s[:-1] + l
        else:
            s = (s + " " + l) if s else l
    return s


def flush():
    """Cierra el párrafo en curso y coloca después las notas del autor que llama."""
    global para
    if not para:
        return
    text = join_lines(para)
    para = []
    block = "{figb" in text
    text = re.sub(r"\{figb?:(\d+)\}", lambda m: fig(pdf=int(m.group(1))), text)
    pid = nid("p")
    marks = re.findall(r"\[([*a-zA-Z])\]", text)
    notes = []
    for i, m in enumerate(marks):
        if not pnotes:
            raise SystemExit(f"{pid}: llamada [{m}] sin nota: {text[:80]}")
        sign, body = pnotes.pop(0)
        if sign != m:
            raise SystemExit(f"{pid}: la llamada [{m}] no coincide con la nota «{sign}»")
        notes.append((f"{pid}-n{i + 1}", sign, body))
    for nid_, sign, _ in notes:
        text = text.replace(f"[{sign}]", f'<sup class="am"><a href="#{nid_}" id="r-{nid_}">{sign}</a></sup>', 1)
    tag = "div" if block else "p"
    cls = ' class="p"' if block else ""
    out.append(f'<{tag}{cls} id="{pid}">{text}</{tag}>')
    for nid_, sign, body in notes:
        out.append(f'<p class="anote" id="{nid_}"><a class="am" href="#r-{nid_}">{sign}</a> {body}</p>')


def close_sec():
    global opened
    flush()
    if pnotes:
        raise SystemExit(f"{st['sec']}: notas sin llamada: {pnotes}")
    if opened:
        out.append("</section>")
    opened = False


toc = {"open": False}


def toc_row(cells, cls=""):
    if not toc["open"]:
        out.append('<div class="tw"><table class="toc">')
        toc["open"] = True
    c = f' class="{cls}"' if cls else ""
    out.append(f"<tr{c}>" + "".join(cells) + "</tr>")


def toc_close():
    if toc["open"]:
        out.append("</table></div>")
        toc["open"] = False


files = sorted(glob.glob(f"{book}/transcripcion/*.txt"))
for f in files:
    lines = open(f).read().split("\n")
    i = 0
    while i < len(lines):
        l = lines[i].rstrip()
        i += 1
        if l.startswith("@"):
            cmd, _, arg = l.partition(" ")
            if cmd == "@pb":
                st["pdf"] = int(arg)
            elif cmd == "@note":
                sign, _, body = arg.partition(" ")
                pnotes.append((sign, body))
            elif cmd == "@sec":
                toc_close()
                close_sec()
                sid, _, cls = arg.partition(" ")
                st["sec"] = sid
                out.append(f'<section id="{sid}" class="{cls}">')
                opened = True
            elif cmd in ("@h", "@h2"):
                flush()
                out.append(f'<h2{" class=\"sub\"" if cmd == "@h2" else ""}>{head(arg)}</h2>')
            elif cmd == "@art":
                flush()
                n, _, t = arg.partition(" ")
                out.append(f'<h3 id="{st["sec"]}-art-{n}">{head(t)}</h3>')
            elif cmd == "@fig":
                flush()
                if arg:
                    t, _, sub = arg.partition("|")
                    out.append(f'<div class="ftit">{t}' + (f"<br><span>{sub}</span>" if sub else "") + "</div>")
                out.append(fig(arg.replace("|", " ")))
            elif cmd == "@ftit":
                flush()
                out.append(f'<div class="ftit">{arg}</div>')
            elif cmd == "@html":
                flush()
                h = []
                while not lines[i].startswith("@endhtml"):
                    h.append(lines[i])
                    i += 1
                i += 1
                out.append("\n".join(h).replace("%%T%%", nid("t")))
            elif cmd == "@list":
                flush()
                h = []
                while not lines[i].startswith("@endlist"):
                    h.append(f"<li>{lines[i]}</li>")
                    i += 1
                i += 1
                out.append(f'<ul class="plain" id="{nid("l")}">' + "".join(h) + "</ul>")
            elif cmd == "@end":
                flush()
                out.append(f'<p class="trailer" id="{nid("e")}">{arg}</p>')
            elif cmd == "@tocbook":
                toc_close()
                n, _, t = arg.partition(" ")
                st["book"] = n
                t, _, sub = t.partition("|")
                out.append(f'<h3 class="tocb">{t}<br><span>{sub}</span></h3>')
            elif cmd == "@toc":
                c, t, p = arg.split("|")
                toc_row([f'<td class="tl">CHAP. {ROMAN[int(c) - 1]}.</td>',
                         f'<td><a data-target="b{st["book"]}-ch-{c}">{t}</a></td>', f'<td class="pg">{p}</td>'])
            elif cmd == "@tocart":
                c, t, p = arg.split("|")
                ch, art = c.split(".")
                toc_row(['<td></td>', f'<td class="art">{ROMAN[int(art) - 1]}. '
                         f'<a data-target="b{st["book"]}-ch-{ch}-art-{art}">{t}</a></td>', f'<td class="pg">{p}</td>'])
            elif cmd == "@toch":
                toc_row([f'<td colspan="3" class="th">{arg}</td>'])
            elif cmd == "@tocp":
                toc_row([f'<td colspan="3" class="tp">{arg}</td>'])
            else:
                raise SystemExit(f"{f}: orden desconocida {cmd}")
        elif not l.strip():
            flush()
        else:
            para.append(re.sub(r"\{(figb?)\}", lambda m: "{%s:%s}" % (m.group(1), st["pdf"]), l.strip()))
    flush()
toc_close()
close_sec()

html = "\n".join(out)
ids = set(re.findall(r'id="([^"]+)"', html))


def link(m):
    t, body = m.group(1), m.group(2)
    return f'<a href="#{t}">{body}</a>' if t in ids else body


html = re.sub(r'<a data-target="([^"]+)">(.*?)</a>', link, html)
os.makedirs(f"{book}/texto", exist_ok=True)
open(f"{book}/texto/_fragmento.html", "w").write(html)
json.dump(st["figs"], open(f"{book}/texto/figuras.json", "w"), ensure_ascii=False, indent=1)
print(len(st["figs"]), "figuras;", len(re.findall(r' id="[^"]*-p\d+"', html)), "párrafos")
