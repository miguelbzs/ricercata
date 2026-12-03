"""Monta sintesis/index.html de un libro: la síntesis ordenada de su contenido.

Uso: python3 tools/build_sintesis.py <carpeta del libro>
Lee:  <libro>/sintesis/sintesis.html (fuente, en/es), <libro>/texto/index.html (cabecera y estilos),
      conceptos/<id>.json, conceptos/figuras/fig-*.svg, <libro>/sintesis/figuras/fig-*.svg, bibliografia.json
Escribe: <libro>/sintesis/index.html
Resuelve las marcas de la fuente (véase su comentario inicial) y se detiene si una remisión no existe:
párrafo del texto base, concepto, figura del tratado, figura o estudio citado (que debe tener enlace).
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
book = sys.argv[1].rstrip("/")
bid = os.path.basename(book)
src = open(f"{book}/sintesis/sintesis.html").read()
base = open(f"{book}/texto/index.html").read()
bib = json.load(open(f"{ROOT}/bibliografia.json"))
md = json.load(open(f"{book}/metadata.json"))
errs = []

ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX"]
pids = set(re.findall(r'\bid="([^"]+)"', base))

src = re.sub(r"<!--.*?-->", "", src, flags=re.S)


def para(m):
    pid = m.group(1)
    if pid not in pids:
        errs.append(f"párrafo inexistente: {pid}")
    mm = re.fullmatch(r"ch-(\d+)-p(\d+)", pid)
    lab = f"{ROMAN[int(mm.group(1))]}.{mm.group(2)}" if mm else pid
    return (f'<a class="pr" href="../texto/#{pid}" title="{pid}">{lab}</a>')


src = re.sub(r'<a data-p="([^"]+)"></a>', para, src)


def concept(m):
    c = m.group(1)
    if not os.path.exists(f"{ROOT}/conceptos/{c}.json"):
        errs.append(f"concepto inexistente: {c}")
    elif bid not in json.load(open(f"{ROOT}/conceptos/{c}.json"))["authors"]:
        errs.append(f"el concepto {c} no tiene sección de {bid}")
    return f'<a class="cn" href="../anotaciones/?c={c}"'


src = re.sub(r'<a data-c="([^"]+)"', concept, src)


def tfig(m):
    n = m.group(1)
    if f"fig-{n}" not in pids:
        errs.append(f"figura del tratado inexistente: {n}")
    return f'<a class="fr" href="../texto/#fig-{n}"'


src = re.sub(r'<a data-f="([^"]+)"', tfig, src)

used = []


def study(m):
    k = m.group(1)
    if k not in bib:
        errs.append(f"estudio sin entrada en bibliografia.json: {k}")
    elif not bib[k].get("url"):
        errs.append(f"estudio sin enlace (no se cita): {k}")
    if k not in used:
        used.append(k)
    return f'<a class="sr" href="#src-{k}"'


src = re.sub(r'<a data-s="([^"]+)"', study, src)


def figure(m):
    kind, name, rest = m.group(1), m.group(2), m.group(3)
    path = (f"{ROOT}/conceptos/figuras/fig-{name}.svg" if kind == "cfig"
            else f"{book}/sintesis/figuras/fig-{name}.svg")
    if not os.path.exists(path):
        errs.append(f"figura inexistente: {path}")
        return ""
    s = open(path).read().replace("#9e1b24", "var(--acc)")
    return f'<figure class="sf" id="f-{name}">{s}{rest}</figure>'


src = re.sub(r'<figure data-(cfig|sfig)="([^"]+)">(.*?)</figure>', figure, src, flags=re.S)

if errs:
    sys.exit("\n".join(errs))

# ---------------------------------------------------------------- índice de secciones
toc = []
for sid, h in re.findall(r'<section id="([^"]+)"[^>]*>\s*<h2>(.*?)</h2>', src, re.S):
    toc.append(f'<a href="#{sid}">{h}</a>')
toc.append('<a href="#sources"><span class="en">Sources</span><span class="es" lang="es">Fuentes</span></a>')

ICON = ('<svg viewBox="0 0 16 16" width="13" height="13" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" '
        'stroke-linecap="round" stroke-linejoin="round"><path d="M9.5 2.5h4v4M13.5 2.5 7.5 8.5M11.5 9.5v3a1 1 0 0 1-1 1h-7a1 1 0 0 1-1-1v-7a1 1 0 0 1 1-1h3"/></svg>')
srcs = "".join(
    f'<li id="src-{k}">{bib[k]["full"]} <a class="src" href="{html.escape(bib[k]["url"])}" target="_blank" rel="noopener" '
    f'aria-label="Open source" title="{html.escape(bib[k]["url"])}">{ICON}</a></li>'
    for k in sorted(used, key=lambda k: re.sub(r"<[^>]+>", "", bib[k]["short"]).lower()))

SOURCES = f"""<section id="sources">
<h2><span class="en">Sources</span><span class="es" lang="es">Fuentes</span></h2>
<ol class="srcs">{srcs}</ol>
</section>"""

ED = """<section class="ed" id="edition">
<h2><span class="en">About this synthesis</span><span class="es" lang="es">Sobre esta síntesis</span></h2>
<div class="en">
<p>The synthesis is the third stage of the method: it gathers what the annotations extract from chapters I–XIII and orders it for reading, without the original text alongside. Where it helps the argument, material is moved from where Descartes first mentions it to where it is needed (the asymmetries between grave and acute, for instance, come together in section 4), and some content is set out as tables and diagrams that do not appear in the treatise. Nothing is added to Descartes’s doctrine; interpretations are those of the studies cited, named in each case. William Brouncker’s <i>Animadversions</i>, printed with the 1653 translation, are not covered.</p>
<p>References such as <span class="pr">VI.7</span> point to chapter VI, paragraph 7 of the base text; underlined terms open the concept in the annotations, with its full explanation; “fig. N” refers to the treatise’s own figures in the base text. Ratios are written, as in the treatise, as fractions of the string that sounds (the octave is 1/2). The diagrams are new drawings made to explain the text, not reproductions.</p>
</div>
<div class="es" lang="es">
<p>La síntesis es la tercera etapa del método: reúne lo que las anotaciones extraen de los capítulos I–XIII y lo ordena para leerlo de corrido, sin el texto original al lado. Donde ayuda al argumento, el contenido se traslada desde donde Descartes lo menciona por primera vez hasta donde hace falta (las asimetrías entre grave y agudo, por ejemplo, se reúnen en la sección 4), y parte se presenta en tablas y esquemas que no están en el tratado. No se añade nada a la doctrina de Descartes; las interpretaciones son las de los estudios citados, nombrados en cada caso. No se tratan las <i>Animadversions</i> de William Brouncker, impresas con la traducción de 1653.</p>
<p>Las remisiones como <span class="pr">VI.7</span> llevan al capítulo VI, párrafo 7, del texto base; los términos subrayados abren el concepto en las anotaciones, con su explicación completa; «fig. N» remite a las figuras del propio tratado en el texto base. Las razones se escriben, como en el tratado, como fracciones de la cuerda que suena (la octava es 1/2). Los esquemas son dibujos nuevos hechos para explicar el texto, no reproducciones.</p>
</div>
</section>"""

CSS = """
/* síntesis */
.lead ol.keys{padding-left:1.4em;margin:0 0 1.2em}.lead ol.keys li{margin:0 0 .55em}
p.ch{font:600 14px/1.3 var(--sans);font-stretch:75%;color:var(--mute);margin:-12px 0 18px;letter-spacing:.02em}
h3{margin:1.8em 0 .7em}
a.pr,span.pr{display:inline-block;font:600 11.5px/1.5 var(--sans);font-stretch:75%;color:var(--acc);text-decoration:none;border:1px solid color-mix(in srgb,var(--acc) 35%,transparent);border-radius:var(--r-pill);padding:0 6px;vertical-align:.12em;white-space:nowrap}
a.pr:hover{background:var(--acc);color:var(--bg)}
a.cn{color:inherit;text-decoration:underline;text-decoration-color:color-mix(in srgb,var(--acc) 55%,transparent);text-decoration-thickness:1.5px;text-underline-offset:3px}
a.cn:hover{color:var(--acc);text-decoration-color:var(--acc)}
a.fr,a.sr{color:var(--acc);text-decoration:none}a.fr:hover,a.sr:hover{text-decoration:underline}
figure.sf{margin:1.6em 0 2em;padding:18px 16px 14px;background:var(--card);border-radius:var(--r-lg)}
figure.sf>svg{display:block;width:100%;max-width:640px;height:auto;margin:0 auto}
figure.sf figcaption{font-size:14px;color:var(--mute);margin-top:12px;line-height:1.55}
.tw{margin:1em 0 1.6em}
table.syn{width:100%;font-size:14.5px;line-height:1.5}
table.syn th{font:600 12.5px/1.3 var(--sans);font-stretch:75%;color:var(--mute);text-align:left;vertical-align:bottom;border-bottom:1.5px solid var(--ink);padding:6px 12px 6px 0}
table.syn td{padding:8px 12px 8px 0}
table.syn td:first-child{font-family:var(--sans);font-stretch:75%;font-weight:600;white-space:nowrap}
table.syn td.n,table.num td{font-family:var(--sans);font-variant-numeric:tabular-nums;white-space:nowrap}
table.num td:not(:first-child){text-align:center}table.num th:not(:first-child){text-align:center}
table.syn tr.grp td{font:600 12.5px/1.3 var(--sans);font-stretch:75%;color:var(--acc);letter-spacing:.06em;text-transform:uppercase;padding-top:16px;border-bottom:0}
table.syn a.cn{text-decoration-thickness:1px}
p.calc{background:var(--card);border-radius:var(--r-md);padding:14px 18px;font-size:16px;text-align:center;margin:1.2em 0 1.6em}
ol.srcs{font-size:14.5px;padding-left:1.4em;color:var(--mute)}ol.srcs li{margin:0 0 6px}ol.srcs li:target{color:var(--ink)}
ol.srcs a.src{color:var(--acc);display:inline-flex;vertical-align:-1px;margin-left:2px}
@media(max-width:640px){table.syn{font-size:13.5px}table.syn:not(.num){min-width:600px}.tw{margin-inline:-4px;padding-bottom:6px}}
"""

# ---------------------------------------------------------------- página
head, rest = base.split("</header>", 1)
head = head.replace("</style>", CSS + "</style>", 1)
title = md["work"]["title"]
head = re.sub(r"<title>.*?</title>", f"<title>{md['author']['name'].split()[-1]}, {title} · Synthesis · Ricercata</title>", head, count=1)
head = head.replace('data-st="text" aria-current="page"', 'data-st="text"', 1)
head = re.sub(r'<a href="../sintesis/" data-st="synthesis">', '<a href="../sintesis/" data-st="synthesis" aria-current="page">', head, count=1)
if 'data-st="synthesis" aria-current' not in head:
    sys.exit("falta el enlace a la síntesis en la navegación de etapas del texto base")
foot = re.search(r'<footer class="lic">.*?</footer>', rest, re.S).group(0)

SCRIPT = """<script>
{
let lang='en';try{lang=localStorage.getItem('lang')||'en'}catch(e){}
function setLang(l){lang=l==='es'?'es':'en';document.documentElement.dataset.lang=lang;document.querySelectorAll('.lang button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.l===lang)));try{localStorage.setItem('lang',lang)}catch(e){}}
setLang(lang);
document.addEventListener('click',e=>{const b=e.target.closest('.lang button');if(b)setLang(b.dataset.l)});
}
</script>"""

out = (head + "</header>\n"
       + f'<nav aria-label="Sections">{"".join(toc)}</nav>\n'
       + f'<article id="sintesis">\n{src.strip()}\n{SOURCES}\n</article>\n'
       + ED + "\n" + foot + "\n</main>\n" + SCRIPT + "\n</body>\n</html>\n")
os.makedirs(f"{book}/sintesis", exist_ok=True)
open(f"{book}/sintesis/index.html", "w").write(out)
print(f"{book}/sintesis/index.html", f"{len(out)//1024} KB,", len(used), "estudios")
