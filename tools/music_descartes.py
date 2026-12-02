"""Ejemplos musicales del Compendium (1653) en MEI, grabados con Verovio.

Para cada ejemplo se generan dos codificaciones:
  fig-N.mei          como en el impreso: cabezas en rombo, plicas centradas, sin claves donde el original no las tiene
  fig-N.moderno.mei  transcripción moderna: claves visibles, cabezas modernas, compás donde tiene sentido
Las alturas se leen del facsímil (posición en el pentagrama). Donde el original no trae clave, se supone
la de sol en 2.ª (y, en la fig. 19, do en 2.ª para la voz inferior, que es la que da los intervalos que el
texto describe: A–B quinta, A–C sexta menor, D–E quinta).
Uso: python3 music_descartes.py <carpeta del libro>
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from vrv_mensural import render

BOOK = sys.argv[1]
MEI_DIR = os.path.join(BOOK, "figuras", "mei")
SVG_DIR = os.path.join(BOOK, "figuras", "svg")
os.makedirs(MEI_DIR, exist_ok=True)

HEAD = ('<?xml version="1.0" encoding="UTF-8"?>\n<mei xmlns="http://www.music-encoding.org/ns/mei" meiversion="5.0">'
        '<meiHead><fileDesc><titleStmt><title>{t}</title></titleStmt><pubStmt><availability>CC0</availability></pubStmt>'
        '<sourceDesc><source><bibl>Renatus Des-Cartes Excellent Compendium of Musick, London 1653 (Wellcome b30338293)</bibl>'
        '</source></sourceDesc></fileDesc></meiHead><music><body><mdiv><score>')
TAIL = '</score></mdiv></body></music></mei>'


def N(p, o, d, i=None, stem=None, dots=0, orig=True):
    """nota: p altura, o octava, d duración MEI (1 semibreve, 2 mínima, 4 semimínima)."""
    a = f' xml:id="{i}"' if i else ''
    a += f' stem.dir="{stem}"' if stem else ''
    a += f' dots="{dots}"' if dots else ''
    a += ' head.shape="diamond"' if orig else ''
    return f'<note pname="{p}" oct="{o}" dur="{d}"{a}/>'


def staffdef(n, shape, line, visible=True, label=None):
    v = '' if visible else ' visible="false"'
    lab = f'<label>{label}</label>' if label else ''
    return f'<staffDef n="{n}" lines="5">{lab}<clef shape="{shape}" line="{line}"{v}/></staffDef>'


def score(title, staffdefs, measures, meter=None, controls=""):
    m = f' meter.count="{meter[0]}" meter.unit="{meter[1]}"' if meter else ''
    m += ' meter.form="num"' if meter and meter[2] == "num" else ''
    sd = f'<scoreDef{m}><staffGrp symbol="none" bar.thru="false">{"".join(staffdefs)}</staffGrp></scoreDef>'
    return HEAD.format(t=title) + sd + '<section>' + "".join(measures) + controls + '</section>' + TAIL


def measure(n, staves, right=None, extra=""):
    r = f' right="{right}"' if right else ''
    body = "".join(f'<staff n="{k}"><layer n="1">{v}</layer></staff>' for k, v in staves.items())
    return f'<measure n="{n}"{r}>{body}{extra}</measure>'


def dirs(items, place="above"):
    """(pentagrama, nota, texto, posición, estilo[, desplazamiento horizontal en medios espacios])"""
    out = ""
    for it in items:
        st, i, t, pl, fs = it[:5]
        ho = f' ho="{it[5]}"' if len(it) > 5 else ""
        out += f'<dir staff="{st}" startid="#{i}" place="{pl or place}"{ho}><rend fontstyle="{fs}">{t}</rend></dir>'
    return out


def drop_cautionary(svg, orig):
    """Quita la indicación de compás de cortesía al final del primer sistema (y, en el original, toda indicación previa)."""
    i = svg.find('class="system"')
    j = svg.find('class="system"', i + 10)
    if i < 0 or j < 0:
        return svg
    first = svg[i:j]
    groups = list(re.finditer(r'<g id="[^"]+" class="meterSig">.*?</g>', first, re.S))
    if not groups:
        return svg
    drop = groups if orig else groups[len(groups) // 2:] if len(groups) > 2 else []
    for g in reversed(drop):
        first = first[:g.start()] + first[g.end():]
    return svg[:i] + first + svg[j:]


def connect(svg, pairs):
    """Líneas entre cabezas de nota (las que el original dibuja a mano)."""
    pos = {}
    for m in re.finditer(r'<g id="([^"]+)" class="note[^"]*">\s*<g class="notehead">\s*<use [^>]*translate\((-?[\d.]+), (-?[\d.]+)\)', svg):
        pos[m.group(1)] = (float(m.group(2)) + 115, float(m.group(3)))
    out = ""
    for a, b, dash in pairs:
        if a in pos and b in pos:
            (x1, y1), (x2, y2) = pos[a], pos[b]
            d = ' stroke-dasharray="30 40"' if dash else ''
            off = 180 if y2 > y1 else -180
            out += f'<path d="M{x1:.0f} {y1 + off:.0f} L{x2:.0f} {y2 - off:.0f}" stroke-width="16"{d} fill="none"/>'
    if not out:
        return svg
    i = svg.rfind('</g>', 0, svg.rfind('</svg>'))
    return svg[:i] + out + svg[i:]


FIGS = {}

# fig 11 y 12 (cap. III): semibreve contra semimínima(s)
for n, extra in (("11", 1), ("12", 2)):
    def mk(orig, n=n, extra=extra):
        notes = N("d", 5, 1, orig=orig) + "".join(N("d", 5, 4, stem="down", orig=orig) for _ in range(extra))
        return score(f"Fig. {n}", [staffdef(1, "G", 2, visible=not orig)], [measure(1, {1: notes})])
    FIGS[n] = (mk(True), mk(False), [])

# fig 21 (cap. X): A, C, B
def f21(orig):
    ns = N("g", 4, 1, "a21", orig=orig) + N("a", 4, 1, "c21", orig=orig) + N("b", 4, 1, "b21", orig=orig)
    d = dirs([(1, "a21", "A", None, "normal"), (1, "c21", "C", None, "normal"), (1, "b21", "B", None, "normal")])
    return score("Fig. 21", [staffdef(1, "G", 2, visible=not orig)], [measure(1, {1: ns}, right="invis" if orig else None, extra=d)])
FIGS["21"] = (f21(True), f21(False), [])

# fig 19 (cap. X): grados; voces cruzadas
def f19(orig):
    up1 = N("b", 4, 2, "B19", "down", orig=orig) + N("c", 5, 2, "C19", "down", orig=orig)
    lo1 = N("e", 4, 1, "A19", orig=orig)
    up2 = N("b", 4, 2, "E19", "up", orig=orig) + N("a", 4, 2, "G19", "up", orig=orig)
    lo2 = N("e", 4, 2, "D19", "down", orig=orig) + N("f", 4, 2, "F19", "down", orig=orig)
    d1 = dirs([(1, "B19", "B", None, "normal"), (1, "C19", "C", None, "normal"), (2, "A19", "A", None, "normal")])
    d2 = dirs([(1, "E19", "E", "above", "normal"), (1, "G19", "G", "above", "normal"),
               (2, "D19", "D", "below", "normal", -4 if orig else 3), (2, "F19", "F", "below", "normal", -4 if orig else 3)])
    sds = [staffdef(1, "G", 2, visible=not orig), staffdef(2, "C" if orig else "G", 2 if orig else 2, visible=not orig)]
    return score("Fig. 19", sds, [measure(1, {1: up1, 2: lo1}, extra=d1), measure(2, {1: up2, 2: lo2}, right="end" if not orig else None, extra=d2)])
FIGS["19"] = (f19(True), f19(False), [("D19", "G19", False), ("F19", "E19", False)])

# fig 29 (cap. XI): disminución y síncopa
def f29(orig):
    mel = [[("e", 5), ("d", 5), ("c", 5), ("b", 4)], [("c", 5), ("d", 5), ("e", 5), ("f", 5)],
           [("g", 5), ("e", 5), ("f", 5), ("g", 5)], [("f", 5), ("d", 5), ("e", 5), ("f", 5)]]
    bass = [("c", 3), ("c", 3), ("c", 3), ("d", 3)]
    ms = []
    for k in range(4):
        up = "".join(N(p, o, 4, f"s{k}{j}", "down", orig=orig) for j, (p, o) in enumerate(mel[k]))
        lo = N(*bass[k], 2, f"b{k}", "up", orig=orig)
        extra = ""
        if k == 0:
            extra = dirs([(1, "s00", "Superius.", None, "italic"), (2, "b0", "Bassus.", "below", "italic")])
        if k == 3:
            extra = dirs([(1, "s33", "etc.", None, "italic"), (2, "b3", "etc.", "below", "italic")])
        ms.append(measure(k + 1, {1: up, 2: lo}, right="dbl" if k == 3 else None, extra=extra))
    # síncopa, en tiempo ternario
    meter = '<scoreDef meter.count="3" meter.unit="2" meter.form="num"/>' if orig else '<scoreDef meter.count="3" meter.unit="2"/>'
    ms.append('<sb/>' + meter)
    up5 = N("b", 4, 1, "y1", orig=orig) + N("c", 5, 2, "y2", "down", orig=orig)
    up6 = N("c", 5, 2, "y3", "down", orig=orig) + N("b", 4, 1, "y4", orig=orig)
    up7 = N("c", 5, 1, "y5", dots=1, orig=orig)
    lo5 = N("e", 3, 1, "x1", dots=0 if orig else 1, orig=orig)
    lo6 = N("d", 3, 1, "x2", dots=1, orig=orig)
    lo7 = N("c", 3, 1, "x3", dots=1, orig=orig)
    ms.append(measure(5, {1: up5, 2: lo5}, extra='<tie startid="#y2" endid="#y3"/>' + dirs([(1, "y1", "Syncopa", None, "italic"), (2, "x1", "Exemplum. A", None, "italic")])))
    ms.append(measure(6, {1: up6, 2: lo6}, extra=dirs([(1, "y3", "B", None, "normal"), (1, "y4", "D", None, "normal"), (2, "x2", "C", None, "normal")])))
    ms.append(measure(7, {1: up7, 2: lo7}, right="end", extra=dirs([(1, "y5", "F", None, "normal"), (2, "x3", "E", None, "normal")])))
    sds = [staffdef(1, "G", 2), staffdef(2, "F", 4)]
    m = ("2", "4", "num" if orig else "") if not orig else None
    s = score("Fig. 29", sds, ms, meter=None if orig else ("2", "4", ""), controls="")
    return s
FIGS["29"] = (f29(True), f29(False), [])  # las líneas de puntos del original (barras de compás) se omiten

meta_p = os.path.join(SVG_DIR, "meta.json")
meta = json.load(open(meta_p))
for n, (orig, mod, pairs) in FIGS.items():
    open(os.path.join(MEI_DIR, f"fig-{n}.mei"), "w").write(orig)
    open(os.path.join(MEI_DIR, f"fig-{n}.moderno.mei"), "w").write(mod)
    so = drop_cautionary(connect(render(orig, original=True), pairs), True)
    sm = drop_cautionary(render(mod, original=False), False)
    cls = "fig vrv inl" if n in ("11", "12") else "fig vrv"
    so = re.sub(r'<svg ', f'<svg class="{cls}" role="img" aria-label="Fig. {n}" ', so, count=1)
    sm = re.sub(r'<svg ', f'<svg class="fig vrv modern" role="img" aria-label="Fig. {n}, modern transcription" ', sm, count=1)
    open(os.path.join(SVG_DIR, f"fig-{n}.svg"), "w").write(so)
    open(os.path.join(SVG_DIR, f"fig-{n}.moderno.svg"), "w").write(sm)
    meta.setdefault(n, {})["mode"] = "inline" if n in ("11", "12") else "block"
    meta[n]["modern"] = True
    meta[n]["engraver"] = "verovio"
json.dump(meta, open(meta_p, "w"), ensure_ascii=False, indent=1)
print("ok", list(FIGS))
