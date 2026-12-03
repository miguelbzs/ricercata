"""Figuras nuevas de la síntesis de un libro (esquemas para ordenar el contenido, no copias del original).

Uso: python3 tools/figs_sintesis.py   → escribe descartes-compendium-1653/sintesis/figuras/fig-<id>.svg
Mismas convenciones que figs_conceptos.py: etiquetas en/es con class="en"/"es", color de acento
#9e1b24 (la página lo cambia por var(--acc)), tinta en currentColor. Para revisar solapamientos se
escriben también las versiones de un solo idioma en /tmp/figs_sintesis_check.
"""
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figs_conceptos import svg, T, TT, L, R, ACC  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "descartes-compendium-1653", "sintesis", "figuras")


def arrow(x1, y1, x2, y2, **k):
    """Flecha recta con punta abierta."""
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    h = 7
    p1 = (x2 - h * math.cos(a - .45), y2 - h * math.sin(a - .45))
    p2 = (x2 - h * math.cos(a + .45), y2 - h * math.sin(a + .45))
    extra = "".join(f' {kk.replace("_", "-")}="{v}"' for kk, v in k.items())
    return (L(x1, y1, x2, y2, **k) +
            f'<polyline points="{p1[0]:.1f},{p1[1]:.1f} {x2:.1f},{y2:.1f} {p2[0]:.1f},{p2[1]:.1f}"{extra}/>')


def box(x, y, w, h, num, en, es, sub=(), acc=False):
    b = R(x, y, w, h, rx=14, fill="currentColor", fill_opacity=".06", stroke=ACC if acc else "currentColor",
          stroke_opacity="1" if acc else ".35")
    cx = x + w / 2
    yy = y + 22
    b += T(cx, yy, f'<tspan fill="{ACC}">{num}</tspan> · <tspan class="en">{en}</tspan>', size=14, weight=600).replace('<text ', '<text class="en" ', 1).replace('<tspan class="en">', '<tspan>')
    b += T(cx, yy, f'<tspan fill="{ACC}">{num}</tspan> · <tspan>{es}</tspan>', size=14, weight=600).replace('<text ', '<text class="es" ', 1)
    for i, (se, ss) in enumerate(sub):
        b += TT(cx, yy + 19 + i * 17, se, ss, size=12.5, fill="currentColor").replace('stroke="none"', 'stroke="none" opacity=".72"')
    return b


# ---------------------------------------------------------------- mapa del tratado
def mapa():
    b = ""
    # fila 1
    b += box(50, 10, 230, 58, "I", "Object and end", "Objeto y fin", [("sound · to delight and move", "el sonido · deleitar y mover")])
    b += box(350, 10, 230, 58, "II", "Preliminaries", "Preliminares", [("eight axioms of the senses", "ocho axiomas de los sentidos")], acc=True)
    b += arrow(282, 39, 346, 39)
    # filas 2-3: tiempo (alto) y altura
    b += box(10, 112, 170, 148, "III", "Time", "Tiempo",
             [("equal parts, or parts", "partes iguales, o"), ("double or triple", "dobles o triples"), ("two measures", "dos compases"),
              ("the beat", "la percusión"), ("members of the piece", "miembros de la pieza")])
    b += box(260, 112, 330, 58, "IV", "Pitch", "Altura", [("three ways two sounds differ", "tres maneras de diferir dos sonidos")])
    b += arrow(400, 70, 140, 108)
    b += arrow(465, 70, 430, 108)
    xs = (194, 337, 480)
    lab = (("V–IX", "Consonances", "Consonancias", ("together", "a la vez")),
           ("X", "Degrees", "Grados", ("in one voice", "en una voz")),
           ("XI", "Dissonances", "Disonancias", ("between voices", "entre voces")))
    for x, (n, en, es, sub) in zip(xs, lab):
        b += box(x, 202, 136, 58, n, en, es, [sub])
        b += arrow(425, 172, x + 68, 198)
    # filas 4-5
    b += box(110, 304, 400, 58, "XII", "Composition", "Composición",
             [("3 axioms · 6 rules · four voices · dissonance", "3 axiomas · 6 reglas · cuatro voces · disonancia")])
    b += arrow(95, 262, 160, 300)
    for x in xs:
        b += arrow(x + 68, 262, 310 + (x + 68 - 410) * .6, 300)
    b += box(200, 404, 220, 58, "XIII", "Modes", "Modos", [("twelve, from the fifth", "doce, a partir de la quinta")])
    b += arrow(310, 364, 310, 400)
    return svg(620, 472, b, "Map of the Compendium")


# ---------------------------------------------------------------- primera figura: divisiones de la cuerda
FIRST = {
    2: [(1, "Octave", "Octava")],
    3: [(1, "Twelfth", "Duodécima"), (2, "Fifth", "Quinta")],
    4: [(1, "Fifteenth", "Decimoquinta"), (2, "Octave", "Octava"), (3, "Fourth", "Cuarta")],
    5: [(1, "Maj. 17th", "17.ª mayor"), (2, "Maj. 10th", "10.ª mayor"), (3, "Maj. 6th", "6.ª mayor"), (4, "Ditone", "Dítono")],
    6: [(1, "Nineteenth", "Decimonovena"), (2, "Twelfth", "Duodécima"), (3, "Octave", "Octava"), (4, "Fifth", "Quinta"), (5, "Min. 3rd", "3.ª menor")],
}


def division():
    from math import gcd
    x0, x1 = 64, 580
    Lw = x1 - x0
    b = ""
    b += TT(x0, 16, "A", "A", size=13, weight=600)
    b += TT(x1, 16, "B", "B", size=13, weight=600)
    for r, n in enumerate(range(2, 8)):
        y = 46 + r * 64
        last = n == 7
        op = ".35" if last else "1"
        b += TT(x0 - 16, y + 5, f"÷{n}", f"÷{n}", size=14, weight=600, anchor="end").replace('stroke="none"', f'stroke="none" opacity="{op}"')
        b += L(x0, y, x1, y, stroke_width=2.2, opacity=op, **({"stroke_dasharray": "3 5"} if last else {}))
        b += L(x0, y - 7, x0, y + 7, opacity=op) + L(x1, y - 7, x1, y + 7, opacity=op)
        if last:
            for k in range(1, 7):
                xx = x0 + Lw * k / 7
                b += L(xx, y - 5, xx, y + 5, opacity=".35")
            b += TT((x0 + x1) / 2, y + 26, "no further: beyond six parts the ear labours (V.3)",
                    "no más: pasadas seis partes, el oído se fatiga (V.3)", size=12.5, italic=True).replace('stroke="none"', 'stroke="none" opacity=".7"')
            continue
        for k, en, es in FIRST[n]:
            xx = x0 + Lw * k / n
            new = gcd(k, n) == 1
            col = ACC if new else "currentColor"
            o = "1" if new else ".45"
            b += L(xx, y - 8, xx, y + 8, stroke=col, stroke_width=2 if new else 1.4, opacity=o)
            b += T(xx, y - 13, f"{k}/{n}", size=12.5, fill=col, weight=600).replace('stroke="none"', f'stroke="none" opacity="{o}"')
            b += TT(xx, y + 23, en, es, size=12.5, fill=col).replace('stroke="none"', f'stroke="none" opacity="{o}"')
    y = 46 + 6 * 64 - 8
    b += L(x0, y, x0 + 22, y, stroke=ACC, stroke_width=2.4)
    b += TT(x0 + 30, y + 4, "new consonance", "consonancia nueva", size=12.5, anchor="start")
    b += L(x0 + 190, y, x0 + 212, y, opacity=".45", stroke_width=1.6)
    b += TT(x0 + 220, y + 4, "already found (the fraction reduces)", "ya hallada (la fracción se simplifica)", size=12.5, anchor="start")
    return svg(600, y + 16, b, "The First Figure as divisions of the string")


# ---------------------------------------------------------------- genealogía de las consonancias
def genealogia():
    W, H = 104, 46
    cx = {"uni": 62, "oct": 186, "fif": 310, "fou": 310, "M3": 434, "m3": 434, "M6": 558, "m6": 558}
    cy = {"uni": 142, "oct": 142, "fif": 96, "fou": 196, "M3": 66, "m3": 146, "M6": 66, "m6": 146}
    nodes = {
        "uni": ("Unison", "Unísono", "unity", "unidad", None),
        "oct": ("Octave", "Octava", "1/2", "1/2", True),
        "fif": ("Fifth", "Quinta", "2/3", "2/3", True),
        "fou": ("Fourth", "Cuarta", "3/4", "3/4", False),
        "M3": ("Ditone", "Dítono", "4/5", "4/5", True),
        "m3": ("Minor third", "Tercera menor", "5/6", "5/6", False),
        "M6": ("Major sixth", "Sexta mayor", "3/5", "3/5", None),
        "m6": ("Minor sixth", "Sexta menor", "5/8", "5/8", None),
    }
    b = ""
    heads = ((186, "1st kind", "1.ª clase", "division of the unison", "división del unísono"),
             (310, "2nd kind", "2.ª clase", "division of the octave", "división de la octava"),
             (434, "3rd kind", "3.ª clase", "division of the fifth", "división de la quinta"),
             (558, "Sixths", "Sextas", "chapter IX", "capítulo IX"))
    for x, e1, s1, e2, s2 in heads:
        b += TT(x, 14, e1, s1, size=13, weight=600)
        b += TT(x, 30, e2, s2, size=12, italic=True).replace('stroke="none"', 'stroke="none" opacity=".7"')
    b += L(124, 22, 124, 236, stroke_dasharray="2 5", opacity=".3")

    def edge(a, z, kind):
        x1, y1 = cx[a] + W / 2, cy[a]
        x2, y2 = cx[z] - W / 2 - 2, cy[z]
        st = {"se": dict(stroke=ACC, stroke_width=2), "acc": dict(stroke_dasharray="5 4", opacity=".6"),
              "nat": dict(stroke_dasharray="1 4", stroke_width=2, opacity=".6")}[kind]
        return arrow(x1, y1, x2, y2, **st)

    b += edge("uni", "oct", "se") + edge("oct", "fif", "se") + edge("oct", "fou", "acc")
    b += edge("fif", "M3", "se") + edge("fif", "m3", "acc") + edge("M3", "M6", "nat") + edge("m3", "m6", "nat")
    for k, (en, es, re_, rs, perse) in nodes.items():
        x, y = cx[k] - W / 2, cy[k] - H / 2
        if perse:
            b += R(x, y, W, H, rx=14, fill=ACC, fill_opacity=".12", stroke=ACC, stroke_width=1.6)
        elif perse is False:
            b += R(x, y, W, H, rx=14, fill="none", stroke_dasharray="5 4", opacity=".7")
        else:
            b += R(x, y, W, H, rx=14, fill="currentColor", fill_opacity=".05", stroke_opacity=".35")
        b += TT(cx[k], cy[k] - 3, en, es, size=13, weight=600)
        b += TT(cx[k], cy[k] + 14, re_, rs, size=12).replace('stroke="none"', 'stroke="none" opacity=".7"')
    # leyenda
    y = 262
    b += R(10, y - 9, 22, 16, rx=6, fill=ACC, fill_opacity=".12", stroke=ACC)
    b += TT(40, y + 4, "consonance per se", "consonancia per se", size=12.5, anchor="start")
    b += arrow(170, y, 200, y, stroke=ACC, stroke_width=2)
    b += TT(208, y + 4, "generated by the division", "generada por la división", size=12.5, anchor="start")
    y2 = y + 26
    b += arrow(10, y2, 40, y2, stroke_dasharray="5 4", opacity=".6")
    b += TT(48, y2 + 4, "remainder, per accidens", "resto, per accidens", size=12.5, anchor="start")
    b += arrow(220, y2, 250, y2, stroke_dasharray="1 4", stroke_width=2, opacity=".6")
    b += TT(258, y2 + 4, "takes its nature from", "toma su naturaleza de", size=12.5, anchor="start")
    return svg(620, y2 + 14, b, "Genealogy of the consonances")


FIGS = {"mapa": mapa, "division": division, "genealogia": genealogia}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    chk = "/tmp/figs_sintesis_check"
    os.makedirs(chk, exist_ok=True)
    for name, fn in FIGS.items():
        s = fn()
        open(os.path.join(OUT, f"fig-{name}.svg"), "w").write(s)
        for lg, other in (("en", "es"), ("es", "en")):
            one = re.sub(rf'<text class="{other}"[^>]*>.*?</text>', "", s)
            open(os.path.join(chk, f"fig-{name}.{lg}.svg"), "w").write(one)
    print("ok", len(FIGS), "->", OUT, "| revisión:", chk)
