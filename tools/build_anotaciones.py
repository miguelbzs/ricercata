"""Monta anotaciones/index.html: el texto base duplicado con las marcas de anotación y el panel de conceptos.

Uso: python3 tools/build_anotaciones.py <carpeta del libro>
Lee:  <libro>/texto/index.html (texto base ya montado), <libro>/anotaciones/anotaciones.json,
      conceptos/<id>.json (sección del libro), bibliografia.json, conceptos/figuras/fig-*.svg
Escribe: <libro>/anotaciones/index.html
Comprueba que cada cita de anotaciones.json aparece en su párrafo (con su número de aparición)
y que cada término está dentro de su cita; si no, se detiene.
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
book = sys.argv[1].rstrip("/")
bid = os.path.basename(book)
src = open(f"{book}/texto/index.html").read()
ann = json.load(open(f"{book}/anotaciones/anotaciones.json"))
bib = json.load(open(f"{ROOT}/bibliografia.json"))

# ---------------------------------------------------------------- comprobación de citas
def para_text(pid):
    m = re.search(r'<(p|div)\b[^>]*\bid="%s"[^>]*>(.*?)</\1>' % re.escape(pid), src, re.S)
    if not m:
        sys.exit(f"falta el párrafo {pid}")
    t = m.group(2)
    for pat in (r"<svg\b.*?</svg>", r"<style\b.*?</style>", r'<sup class="fn">.*?</sup>', r"<figcaption\b.*?</figcaption>", r"<template\b.*?</template>"):
        t = re.sub(pat, "", t, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", "", t))

errs = []
for i, mk in enumerate(ann["marks"]):
    t = para_text(mk["para"])
    n = t.count(mk["quote"])
    if n < mk.get("occ", 1):
        errs.append(f"[{i}] {mk['para']}: no aparece «{mk['quote']}» (x{mk.get('occ',1)})")
    if mk.get("term") and mk["term"] not in mk["quote"]:
        errs.append(f"[{i}] término «{mk['term']}» fuera de la cita")
if errs:
    sys.exit("\n".join(errs))

# ---------------------------------------------------------------- datos
cids = sorted({mk["concept"] for mk in ann["marks"]})
concepts = {}
figs_needed = set()
for c in cids:
    d = json.load(open(f"{ROOT}/conceptos/{c}.json"))
    sec = d["authors"][bid]
    concepts[c] = {"label": d["label"], **sec}
    for blk in sec["body"]:
        if "fig" in blk:
            figs_needed.add(blk["fig"])
    for r in sec.get("related", []):
        if not os.path.exists(f"{ROOT}/conceptos/{r}.json"):
            sys.exit(f"concepto relacionado inexistente: {r}")
figs = {}
for f in sorted(figs_needed):
    s = open(f"{ROOT}/conceptos/figuras/fig-{f}.svg").read()
    figs[f] = s.replace("#9e1b24", "var(--acc)")
data = {"marks": ann["marks"], "concepts": concepts, "bib": bib, "figs": figs}
js_data = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")

# ---------------------------------------------------------------- página
out = src
out = out.replace("<title>Descartes, Musicae Compendium · Ricercata</title>",
                  "<title>Descartes, Musicae Compendium · Annotations · Ricercata</title>", 1)
out = out.replace('src="facsimil/', 'src="../texto/facsimil/').replace("src=\"facsimil/fig-${n}.jpg\"", "src=\"../texto/facsimil/fig-${n}.jpg\"")
out = out.replace("`<span class=\"lab\">${u('orig')}</span><img src=\"facsimil/", "`<span class=\"lab\">${u('orig')}</span><img src=\"../texto/facsimil/")
assert "../texto/facsimil/" in out, "no se encontró la ruta del facsímil"

TABS = ('<p class="stg" aria-label="Stages"><a href="../texto/"><span class="en">Base text</span><span class="es" lang="es">Texto base</span></a>'
        '<a aria-current="page"><span class="en">Annotation</span><span class="es" lang="es">Anotación</span> '
        f'<small>{ann["scope"]["en"]}</small></a></p>')
out = re.sub(r"(<h1>.*?</h1>)", lambda m: m.group(1) + TABS, out, count=1, flags=re.S)

LEGEND = """<aside class="leg" id="legend">
<div class="en"><p><b>How to read the annotations.</b> <span class="hl">Highlighted</span> words name a central concept; <span class="ul">underlined</span> passages define or explain a concept, or relate it to another. Hover for a preview; click to open the concept in the side panel, where the arrows follow the concept to the later passages that develop it. Marked figures open the same panel.</p>
<p class="sm">Annotated so far: chapters I–IV. Each panel ends with its sources: expert studies and the Latin original. Kinds of mark: definition, axiom, proposition, relation, example.</p></div>
<div class="es" lang="es"><p><b>Cómo leer las anotaciones.</b> Las palabras <span class="hl">resaltadas</span> nombran un concepto central; los pasajes <span class="ul">subrayados</span> definen o explican un concepto, o lo relacionan con otro. Pasa el ratón para ver un avance; haz clic para abrir el concepto en el panel lateral, cuyas flechas siguen el concepto hasta los pasajes posteriores que lo desarrollan. Las figuras marcadas abren el mismo panel.</p>
<p class="sm">Anotado por ahora: capítulos I–IV. Cada panel termina con sus fuentes: estudios especializados y el original latino. Clases de marca: definición, axioma, proposición, relación, ejemplo.</p></div>
</aside>"""
out = out.replace('<article id="texto">', LEGEND + '\n<article id="texto">', 1)

ED = """<section class="ed" id="edition">
<h2><span class="en">About these annotations</span><span class="es" lang="es">Sobre estas anotaciones</span></h2>
<div class="en">
<p>The text is the base text of this edition (see <a href="../texto/#edition">its editorial principles</a>), unchanged; paragraph identifiers are the same. Only substantive occurrences are marked, not every mention of a term.</p>
<p>The explanation in each panel is the Descartes section of the concept’s entry (<code>conceptos/&lt;id&gt;.json</code> in the repository), so that the annotation and the future concept page say the same thing. Explanations follow the text closely and rely, for interpretation, on published studies, cited at the end of each panel. Figures in the panels are new drawings made to explain the concept, not reproductions of the original figures.</p>
<p>Concept identifiers are in present-day English; each panel also gives the term used by the 1653 translation and the Latin original.</p>
</div>
<div class="es" lang="es">
<p>El texto es el texto base de esta edición (véanse <a href="../texto/#edition">sus criterios</a>), sin cambios; los identificadores de párrafo son los mismos. Solo se marcan las apariciones sustantivas, no cada mención de un término.</p>
<p>La explicación de cada panel es la sección de Descartes de la ficha del concepto (<code>conceptos/&lt;id&gt;.json</code> en el repositorio), de modo que la anotación y la futura página del concepto dicen lo mismo. Las explicaciones siguen de cerca el texto y se apoyan, para la interpretación, en estudios publicados, citados al final de cada panel. Las figuras de los paneles son dibujos nuevos hechos para explicar el concepto, no reproducciones de las figuras originales.</p>
<p>Los identificadores de los conceptos están en inglés actual; cada panel da también el término de la traducción de 1653 y el del original latino.</p>
</div>
</section>"""
out = re.sub(r'<section class="ed" id="edition">.*?</section>', lambda m: ED, out, count=1, flags=re.S)

CSS = open(os.path.join(ROOT, "tools", "anotaciones.css")).read()
JS = open(os.path.join(ROOT, "tools", "anotaciones.js")).read()
out = out.replace("</style>", CSS + "\n</style>", 1)
PANEL = ('<aside id="pnl" aria-label="Concept" hidden><div class="pg" aria-hidden="true"></div><div id="pnlIn"></div></aside>'
         '<div id="tip" role="tooltip" hidden></div>')
out = out.replace("</body>", PANEL + f"\n<script>\nconst A={js_data};\n{JS}\n</script>\n</body>", 1)
os.makedirs(f"{book}/anotaciones", exist_ok=True)
open(f"{book}/anotaciones/index.html", "w").write(out)
print("ok:", len(ann["marks"]), "marcas,", len(concepts), "conceptos,", len(figs), "figuras →", f"{book}/anotaciones/index.html")
