"""Monta texto/index.html de un libro: fragmento del texto + figuras SVG + facsímiles + erratas + cabecera.

Uso: python3 build_texto.py <carpeta del libro> <plantilla>
Lo propio de cada libro está en su carpeta:
  metadata.json   ficha bibliográfica (cabecera)
  build.json      secciones omitidas, figuras omitidas o remitidas, navegación, origen de las erratas…
  criterios.html  criterios de edición (en/es), al pie de la página
  erratas.json    erratas aplicadas, con nota
"""
import json, re, sys, html

E = html.escape
book, tpl_p = sys.argv[1:3]
cfg = json.load(open(f"{book}/build.json"))
md = json.load(open(f"{book}/metadata.json"))
frag = open(f"{book}/texto/_fragmento.html").read()
meta = json.load(open(f"{book}/figuras/svg/meta.json"))
caps = json.load(open(f"{book}/figuras/leyendas.json"))


def svgfile(n):
    s = open(f"{book}/figuras/svg/fig-{n}.svg").read()
    if cfg.get("fig_scale"):
        # tamaño de lectura: 1 unidad del dibujo = fig_scale px, sin pasar del ancho de la columna
        w = float(re.search(r'viewBox="0 0 ([\d.]+)', s).group(1)) * cfg["fig_scale"]
        s = s.replace('<svg class="fig"', f'<svg class="fig sz" style="max-width:{w:.0f}px"', 1)
    return s


def bi(k):
    c = caps[str(k)]
    return f'<span class="en">{c["en"]}</span><span class="es" lang="es">{c["es"]}</span>'


OMIT = set(cfg.get("omit_figs", []))
REFS = cfg.get("fig_refs", {})


def fig_html(n):
    n = str(n)
    if n in OMIT:
        return ""
    if n in REFS:
        return f'<a class="ref" href="#fig-{REFS[n]}" data-fig="{REFS[n]}">(fig. {REFS[n]})</a>'
    m = meta[n]
    if m["mode"] == "inline":
        return f'<span class="fi" id="fig-{n}" data-fig="{n}" tabindex="0" role="button" aria-label="Fig. {n}">{svgfile(n)}</span>'
    extra = m.get("html", "")
    return (f'<figure class="fg" id="fig-{n}" data-fig="{n}" tabindex="0">{extra}{svgfile(n)}'
            f'<figcaption><b>Fig. {n}.</b> {bi(n)}</figcaption></figure>')


for sid in cfg.get("drop_sections", []):
    frag = re.sub(rf'<section id="{sid}".*?</section>\s*', "", frag, flags=re.S)

# --- erratas, con nota al pie
erratas = json.load(open(f"{book}/erratas.json"))
notes = []


def para_span(pid):
    if pid == "*":
        return 0, len(frag)
    m = re.search(rf'id="{re.escape(pid)}"', frag)
    if not m:
        raise SystemExit(f"errata: no encuentro {pid}")
    end = frag.find("</section>", m.end()) if re.fullmatch(r"(b\d-)?ch-\d+", pid) else \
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
    notes.append((k, e, n))

if cfg.get("strip_bracket_refs"):
    frag = re.sub(r"\s?\[\d{1,2}\](?=[^<]*(?:<|$))", "", frag)

src = cfg["errata_source"]
year = md["edition"]["year"]


def note_html(k, e, n):
    times = f" ({n}×)" if n > 1 else ""
    where_en = f'{year} edition, p. {e["page"]}' + (f', l. {e["line"]}' if e.get("line") else "")
    where_es = f'Edición de {year}, p. {e["page"]}' + (f', l. {e.get("line_es", e["line"])}' if e.get("line") else "")
    if e.get("note_en"):
        en, es = f'{where_en}: {e["note_en"]}', f'{where_es}: {e["note_es"]}'
    else:
        oe = E(e.get("original", e["find"]))
        os_ = E(e.get("original_es", e.get("original", e["find"])))
        oe, os_ = re.sub(r"&lt;(/?)i&gt;", r"<\1i>", oe), re.sub(r"&lt;(/?)i&gt;", r"<\1i>", os_)
        en = f'{where_en}: <i>{oe}</i>{times}; {src["en"]}.'
        es = f'{where_es}: <i>{os_}</i>{times}; {src["es"]}.'
    return (f'<li id="fn-{k}"><span class="en">{en}</span><span class="es" lang="es">{es}</span>'
            f' <a class="back" href="#fnref-{k}" aria-label="Back to text / Volver al texto">↑</a></li>')


frag += (f'<section id="notes" class="notes"><h2><span class="en">Notes</span><span class="es" lang="es">Notas</span></h2>'
         f'<ol>{"".join(note_html(*x) for x in notes)}</ol></section>')

frag = re.sub(r"%%FIG(\d+)%%", lambda m: fig_html(m.group(1)), frag)
frag += "".join(f'<template id="mod-{k}">{open(f"{book}/figuras/svg/fig-{k}.moderno.svg").read()}</template>'
                for k, v in meta.items() if v.get("modern"))

if cfg.get("mensural_notes"):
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


def lab(t):
    en, es = t.split("|")
    return en if en == es else f'<span class="en">{en}</span><span class="es" lang="es">{es}</span>'


nav = "".join(f'<a href="#{i}">{lab(t)}</a>' for i, t in cfg["nav"] if f'id="{i}"' in frag)
groups = {}
for k, v in cfg.get("groups", {}).items():
    groups[k] = v
for k, v in list(groups.items()):
    if isinstance(v, str):
        groups[k] = groups[v]
data = {"caps": caps, "groups": groups}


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
gt = cfg.get("greek_translation", {"en": "Translation", "es": "Traducción"})
short = md.get("short_title", md["work"]["title"])
import os
SYNTH = ('<a href="../sintesis/" data-st="synthesis"><span class="en">Synthesis</span><span class="es" lang="es">Síntesis</span></a>'
         if os.path.exists(f"{book}/sintesis/sintesis.html") else
         '<a data-st="synthesis" aria-disabled="true"><span class="en">Synthesis</span><span class="es" lang="es">Síntesis</span> '
         '<small><span class="en">soon</span><span class="es" lang="es">pronto</span></small></a>')
out = open(tpl_p).read().replace("%%SYNTH%%", SYNTH).replace("%%BIB%%", bib).replace("%%AUTHOR%%", f'{E(md["author"]["name"])} ({E(md["author"]["dates"])})').replace(
    "%%TITLE%%", E(ed["title"])).replace("%%PAGETITLE%%", E(f'{md["author"]["name"].split()[-1]}, {short}')).replace("%%NAV%%", nav).replace(
    "%%EDITORIAL%%", open(f"{book}/criterios.html").read().strip()).replace("%%YEAR%%", E(year)).replace(
    "%%GRT_EN%%", gt["en"]).replace("%%GRT_ES%%", gt["es"]).replace("%%TEXT%%", frag).replace(
    "%%DATA%%", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
# un <p> no puede contener <figure>: el navegador cerraría el párrafo antes de la figura
out = re.sub(r'<p id="([^"]+)">((?:(?!</p>).)*?<figure\b.*?)</p>',
             lambda m: f'<div class="p" id="{m.group(1)}">{m.group(2)}</div>', out, flags=re.S)
if "%%" in re.sub(r"<script>.*?</script>", "", out, flags=re.S):
    raise SystemExit("quedan marcadores %%…%% en la página")
open(f"{book}/texto/index.html", "w").write(out)
print("ok", len(out), "erratas:", len(notes))
