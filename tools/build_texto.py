"""Monta texto/index.html del Compendium: texto TCP + figuras SVG + facsímiles + griego.

Uso: python3 build_texto.py <carpeta del libro> <plantilla>
"""
import json, re, sys, os, html
E = html.escape

book, tpl_p = sys.argv[1:3]
frag = open(f"{book}/texto/_fragmento.html").read()
figs = {str(f["n"]): f for f in json.load(open(f"{book}/texto/figuras.json"))}
meta = json.load(open(f"{book}/figuras/svg/meta.json"))
greek = json.load(open(f"{book}/figuras/griego.json"))
caps = json.load(open(f"{book}/figuras/leyendas.json"))
formulas = json.load(open(f"{book}/figuras/formulas.json"))


def svgfile(n):
    s = open(f"{book}/figuras/svg/fig-{n}.svg").read()
    return re.sub(r'id="(t\d+\w)"', lambda m: f'id="{m.group(1)}"', s)


def fac(n):
    return f"facsimil/fig-{n}.jpg"


WOODCUT = {"1", "30"}


def bi(k):
    c = caps[str(k)]
    return f'<span class="en">{c["en"]}</span><span class="es" lang="es">{c["es"]}</span>'


OMIT = {"1"}  # ilustraciones superfluas (grabado decorativo de la portada)


def fig_html(n):
    n = str(n)
    if n in OMIT:
        return ""
    if n in WOODCUT:
        return (f'<figure class="fg wood" id="fig-{n}" data-fig="{n}" tabindex="0"><img src="{fac(n)}" alt="{html.escape(caps[n]["en"])}" loading="lazy">'
                f'<figcaption><b>Fig. {n}.</b> {bi(n)}</figcaption></figure>')
    if n == "20":
        return '<a class="ref" href="#fig-19" data-fig="19">(fig. 19)</a>'
    if n in formulas:
        return f'<span class="fm" id="fig-{n}" data-fig="{n}" tabindex="0" role="button">{formulas[n]}</span>'
    m = meta[n]
    if m["mode"] == "inline":
        return f'<span class="fi" id="fig-{n}" data-fig="{n}" tabindex="0" role="button" aria-label="Fig. {n}">{svgfile(n)}</span>'
    extra = m.get("html", "")
    return (f'<figure class="fg" id="fig-{n}" data-fig="{n}" tabindex="0">{extra}{svgfile(n)}'
            f'<figcaption><b>Fig. {n}.</b> {bi(n)}</figcaption></figure>')


# --- texto de Descartes: fuera el prólogo del editor, las Animadversions de Brouncker y la fe de erratas
DROP = ("reader", "title-anim", "animadversions", "errata")
for sid in DROP:
    frag = re.sub(rf'<section id="{sid}".*?</section>\s*', "", frag, flags=re.S)

# --- erratas de la edición de 1653 (lista del impresor), con nota al pie
erratas = json.load(open(f"{book}/erratas.json"))
notes = []


def para_span(pid):
    if pid == "*":
        return 0, len(frag)
    m = re.search(rf'id="{re.escape(pid)}"', frag)
    if not m:
        raise SystemExit(f"errata: no encuentro {pid}")
    end = frag.find("</section>", m.end()) if pid.startswith("ch-") and pid.count("-") == 1 else \
        min(x for x in (frag.find("</p>", m.end()), frag.find("</div>", m.end()), frag.find("</ul>", m.end())) if x > 0)
    return m.start(), end


for e in erratas:
    a, b = para_span(e["para"])
    seg = frag[a:b]
    n = e.get("count", 1)
    if seg.count(e["find"]) < n:
        raise SystemExit(f"errata: '{e['find']}' no aparece {n} veces en {e['para']}")
    k = len(notes) + 1
    ref = f'<sup class="fn"><a href="#fn-{k}" id="fnref-{k}">{k}</a></sup>'
    seg = seg.replace(e["find"], e["replace"] + "%%REF%%", n)
    seg = seg.replace("%%REF%%", "", n - 1).replace("%%REF%%", ref)
    if e.get("after"):
        seg = seg.replace(e["after"], e["after_replace"], 1)
    frag = frag[:a] + seg + frag[b:]
    orig_en = e.get("original", e["find"])
    orig_es = e.get("original_es", orig_en)
    times = f" ({n}×)" if n > 1 else ""
    notes.append((k, e["page"], e["line"], orig_en, orig_es, times))

# --- llamadas a las Animadversions: ya no tienen destino
frag = re.sub(r"\s?\[\d{1,2}\](?=[^<]*(?:<|$))", "", frag)

notes_html = "".join(
    f'<li id="fn-{k}"><span class="en">1653 edition, p. {pg}, l. {ln}: <i>{E(oe)}</i>{t}; corrected from the printer’s errata.</span>'
    f'<span class="es" lang="es">Edición de 1653, p. {pg}, l. {ln}: <i>{E(os_)}</i>{t}; corregido según la fe de erratas del impresor.</span>'
    f' <a href="#fnref-{k}" aria-label="back">↩</a></li>' for k, pg, ln, oe, os_, t in notes)
frag += (f'<section id="notes" class="notes"><h2><span class="en">Notes</span><span class="es" lang="es">Notas</span></h2>'
         f'<ol>{notes_html}</ol></section>')

frag = re.sub(r"%%FIG(\d+)%%", lambda m: fig_html(m.group(1)), frag)
modern = "".join(f'<template id="mod-{k}">{open(f"{book}/figuras/svg/fig-{k}.moderno.svg").read()}</template>'
                 for k, v in meta.items() if v.get("modern"))
frag += modern
frag = re.sub(r"%%GREEK(\d+)%%", lambda m: (f'<button type="button" class="gr" data-gr="{m.group(1)}" lang="grc">'
                                             f'{greek[m.group(1)]["word"]}</button>'), frag)


def mensural(kind):
    # notas de la tabla de valores (Anim. 7), según el grabado: cuadradas las mayores, rombos las menores
    P = {"large": '<rect x="3" y="7" width="16" height="7" fill="currentColor"/><path d="M19 7v14"/>',
         "long": '<rect x="5" y="7" width="9" height="7" fill="currentColor"/><path d="M14 7v14"/>',
         "breve": '<rect x="5" y="7" width="9" height="7"/><path d="M5 5v11M14 5v11"/>',
         "semibreve": '<path d="M9.5 6L14 10.5L9.5 15L5 10.5Z"/>',
         "minim": '<path d="M9.5 6L14 10.5L9.5 15L5 10.5Z M9.5 6V0"/>',
         "crotchet": '<path d="M9.5 6L14 10.5L9.5 15L5 10.5Z M9.5 6V0" fill="currentColor"/>',
         "quaver": '<path d="M9.5 6L14 10.5L9.5 15L5 10.5Z" fill="currentColor"/><path d="M9.5 6V0Q13 2 14 5"/>',
         "semiquaver": '<path d="M9.5 6L14 10.5L9.5 15L5 10.5Z" fill="currentColor"/><path d="M9.5 6V0Q13 2 14 5M9.5 3Q13 5 14 8"/>'}
    return (f'<svg class="mn" viewBox="0 -2 22 24" role="img" aria-label="{kind}"><g fill="none" stroke="currentColor" '
            f'stroke-width="1.3">{P.get(kind, "")}</g></svg>')


frag = re.sub(r"%%NOTE-(\w+)%%", lambda m: mensural(m.group(1)), frag)

# lámina del laúd (Anim. p. 66): la transcripción sólo recoge la tabla
LUTE = ('<figure class="fg wood" id="fig-lute" data-fig="laud" tabindex="0"><img src="facsimil/fig-lute.jpg" '
        'alt="Plate: lute with the divided string (Fig. 1) and three strings (Figs. 2–4)" loading="lazy"><figcaption>'
        f'<b><span class="en">Plate</span><span class="es">Lámina</span>.</b> {bi("laud")}</figcaption></figure>')
# (la lámina del laúd pertenece a las Animadversions: se conserva en figuras/ para cuando se estudien)

secs = [("title", "Title|Portada"), ("reader", "The Stationer to the Reader|The Stationer to the Reader"),
        ("treatise", "A Compendium of Musick|A Compendium of Musick")] + \
       [(f"ch-{i}", f"Ch. {r}|Cap. {r}") for i, r in enumerate("I II III IV V VI VII VIII IX X XI XII XIII".split(), 1)] + \
       [("contents", "Contents|Índice"), ("notes", "Notes|Notas"), ("title-anim", "Animadversions: title|Animadversions: portada"),
        ("animadversions", "Animadversions|Animadversions"), ("errata", "Errata|Erratas")]


def lab(t):
    en, es = t.split("|")
    return en if en == es else f'<span class="en">{en}</span><span class="es" lang="es">{es}</span>'


nav = "".join(f'<a href="#{i}">{lab(t)}</a>' for i, t in secs if f'id="{i}"' in frag)
data = {"greek": greek, "caps": caps, "groups": {"5": [["5", "2"], ["6", "3"], ["7", "4"]], "8": [["8", "2"], ["9", "√8"], ["10", "4"]]}}
for a, b in (("6", "5"), ("7", "5"), ("9", "8"), ("10", "8")):
    data["groups"][a] = data["groups"][b]
md = json.load(open(f"{book}/metadata.json"))
E = html.escape


def b2(en, es):
    return en if en == es else f'<span class="en">{en}</span><span class="es" lang="es">{es}</span>'


def link(o):
    t = E(f'{o.get("holder", o.get("source"))}, {o["id"]}')
    return f'<a href="{E(o["url"])}">{t}</a>' if o.get("url") else t


ed = md["edition"]
rows = [
    (b2("Work", "Obra"), f'<i>{E(md["work"]["title"])}</i> ({b2(md["work"]["language"]["en"], md["work"]["language"]["es"])})'),
    (b2("Written", "Escrita"), E(md["written"])),
    (b2("First published", "Primera edición"), f'{E(md["first_published"]["place"])}, {E(md["first_published"]["year"])}'),
    (b2("Edition used", "Edición consultada"), f'{E(ed["place"])}: {E(ed["publisher"])}, {E(ed["year"])} ({b2(ed["language"]["en"], ed["language"]["es"])})'),
]
if ed.get("translator"):
    rows.append((b2("Translator", "Traductor"), E(ed["translator"])))
rows += [(b2("Facsimile", "Facsímil"), link(md["facsimile"])),
         (b2("Transcription", "Transcripción"), link(md["transcription"])),
         (b2("Rights", "Derechos"), b2(E(md["rights"]["en"]), E(md["rights"]["es"])))]
bib = "".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in rows)
out = open(tpl_p).read().replace("%%BIB%%", bib).replace("%%AUTHOR%%", f'{E(md["author"]["name"])} ({E(md["author"]["dates"])})').replace(
    "%%TITLE%%", E(ed["title"])).replace("%%PAGETITLE%%", E(f'{md["author"]["name"].split()[-1]}, {md["work"]["title"]}')).replace("%%NAV%%", nav).replace("%%TEXT%%", frag).replace(
    "%%DATA%%", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
open(f"{book}/texto/index.html", "w").write(out)
print("ok", len(out))
