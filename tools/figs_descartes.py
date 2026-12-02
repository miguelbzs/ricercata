"""Figuras del Compendium of Musick (1653) redibujadas en SVG.

Cada figura se dibuja a partir de la lectura del facsímil (Wellcome b30338293).
Las posiciones que en el original son medidas (divisiones de cuerda, escalas)
se calculan a partir de los números que el propio libro da.
Uso: python3 figs_descartes.py <carpeta_salida>
"""
import math, os, sys, json

FONT = "Noto Serif, Noto Music, serif"
OUT = sys.argv[1] if len(sys.argv) > 1 else "svg"
os.makedirs(OUT, exist_ok=True)
META = {}


def svg(w, h, body, cls="fig", label=""):
    size = f' style="width:{w / 15:.2f}em;height:{h / 15:.2f}em"' if "inl" in cls else ""
    return (f'<svg class="{cls}"{size} viewBox="0 0 {w:g} {h:g}" role="img" aria-label="{label}" '
            f'xmlns="http://www.w3.org/2000/svg" font-family="{FONT}" fill="none" stroke="currentColor" '
            f'stroke-width="1.4" stroke-linecap="round">{body}</svg>')


def T(x, y, s, size=13, anchor="middle", italic=False, rot=None, weight=None, extra=""):
    st = ' font-style="italic"' if italic else ''
    wt = f' font-weight="{weight}"' if weight else ''
    r = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ''
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="currentColor" '
            f'stroke="none"{st}{wt}{r}{extra}>{s}</text>')


def L(x1, y1, x2, y2, dash=None, w=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    sw = f' stroke-width="{w}"' if w else ''
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"{d}{sw}/>'


def save(n, s, mode="block", caption="", alt=""):
    open(os.path.join(OUT, f"fig-{n}.svg"), "w").write(s)
    META[str(n)] = {"mode": mode, "caption": caption, "alt": alt}


# ---------------------------------------------------------------- líneas divididas
def seg_line(points, total, W=620, above=True, letters=True):
    """points: (pos, número_arriba, letra_abajo)."""
    x0, x1, y = 20, W - 20, 34
    k = (x1 - x0) / total
    b = L(x0, y, x1, y, w=2)
    for p, num, let in points:
        x = x0 + p * k
        b += L(x, y - 6, x, y + 6)
        if num != "":
            b += T(x, y - 12, num, 14)
        if let:
            b += T(x, y + 24, let, 14, weight=600)
    return svg(W, 66, b)


save(13, seg_line([(0, "0", "A"), (2, "2", "D"), (3, "3", "C"), (4, "4", "E"), (6, "6", "B")], 6),
     caption="La cuerda AB dividida en 2, 3 y 4 partes iguales (D, C, E).",
     alt="Línea AB con divisiones en D=2, C=3, E=4 sobre 6")
save(14, seg_line([(0, "0", "A"), (1, "1", "C"), (2, "2", "D"), (3, "3", "B")], 3),
     caption="AB dividida en tres partes iguales: AC es una octava de AB; AD, AB una quinta.",
     alt="Línea AB dividida en tres partes por C y D")
save(15, seg_line([(0, "0", "A"), (4, "4", "C"), (4.5, "", "F"), (5, "5", "E"), (6, "6", "D"), (8, "8", "B")], 8),
     caption="La octava CB dividida en D (quinta y cuarta) y CD en E (terceras); F según el texto.",
     alt="Línea AB con los puntos C=4, F, E=5, D=6, B=8")


def multi_lines(rows, total, W=560, label_w=40):
    """rows: (etiqueta_izq, longitud, [(pos, etiqueta)], etiqueta_der, punteada)."""
    k = (W - label_w - 50) / total
    h = 30 * len(rows) + 20
    b = ""
    for i, (lab, ln, ticks, rlab, dash) in enumerate(rows):
        y = 26 + i * 30
        x0 = label_w
        b += T(x0 - 14, y + 5, lab, 14, weight=600)
        b += L(x0, y, x0 + ln * k, y, dash="6 4" if dash else None, w=1.8)
        b += L(x0, y - 5, x0, y + 5) + L(x0 + ln * k, y - 5, x0 + ln * k, y + 5)
        for p, t in ticks:
            b += L(x0 + p * k, y - 5, x0 + p * k, y + 5)
            if t:
                b += T(x0 + p * k, y + 20, t, 13, italic=True)
        if rlab:
            b += T(x0 + ln * k + 14, y + 5, rlab, 14, weight=600)
    return svg(W, h, b)


save(17, multi_lines([("A", 6, [(3, "")], "C  6", False), ("D", 4, [], "B  4", False), ("E", 3, [], "F  3", True)], 6),
     caption="AC (6), DB (4) y su resonancia EF (3), una octava más aguda: EF dista de DB una cuarta.",
     alt="Tres líneas: AC de 6 partes, DB de 4, EF punteada de 3")
save(18, multi_lines([("A", 1, [(0.5, "")], "B", False),
                      ("C", 5, [(1, "e"), (2, "f"), (3, "g"), (4, "h")], "D", False)], 5),
     caption="AB (1) cabe exactamente cinco veces en CD (5): e, f, g, h.",
     alt="Línea AB de una unidad y CD de cinco con divisiones e, f, g, h")
# corrección: el '1' bajo AB y el '5' bajo CD, como en el original
s = open(os.path.join(OUT, "fig-18.svg")).read().replace("</svg>",
    T(40 + 98 / 2, 46, "I", 13) + T(40 + 98 * 2.5, 76, "5", 13) + "</svg>")
open(os.path.join(OUT, "fig-18.svg"), "w").write(s)


# ---------------------------------------------------------------- líneas en línea (praeconsiderable 6)
def mini_line(total, ticks, labels=None, unit=14):
    w = total * unit + 8
    b = L(4, 9, 4 + total * unit, 9, w=1.6) + L(4, 5, 4, 13) + L(4 + total * unit, 5, 4 + total * unit, 13)
    for t in ticks:
        b += L(4 + t * unit, 6, 4 + t * unit, 12)
    h = 18
    if labels:
        h = 18
        for p, s in labels:
            b += T(4 + p * unit, -1, s, 9, italic=True)
        return svg(w, h + 10, f'<g transform="translate(0 10)">{b}</g>', cls="fig inl")
    return svg(w, h, b, cls="fig inl")


cap6a = "Proporción aritmética: líneas de 2, 3 y 4 unidades."
cap6g = "Proporción geométrica: 2, √8 y 4; a, b, c marcan 2, √8 y 4 sobre la última."
save(5, mini_line(2, [1]), "inline", cap6a, "Línea de 2 unidades")
save(6, mini_line(3, [1, 2]), "inline", cap6a, "Línea de 3 unidades")
save(7, mini_line(4, [1, 2, 3]), "inline", cap6a, "Línea de 4 unidades")
save(8, mini_line(2, [1]), "inline", cap6g, "Línea de 2 unidades")
save(9, mini_line(math.sqrt(8), [1, 2]), "inline", cap6g, "Línea de raíz de 8 unidades")
save(10, mini_line(4, [1, 2, math.sqrt(8), 3.0 + 0.0], [(2, "a"), (math.sqrt(8), "b"), (4, "c")]), "inline", cap6g,
     "Línea de 4 unidades con a, b, c")


# ---------------------------------------------------------------- pentagramas
def staff(x0, x1, top, sp=8, lines=5):
    return "".join(L(x0, top + i * sp, x1, top + i * sp, w=1) for i in range(lines))


def note(x, y, kind="sb", stem=None, sp=8, dot=False):
    """kind: sb (semibreve, rombo blanco), m (mínima), sm (semimínima, rombo negro)."""
    r = sp * 0.62
    fill = "currentColor" if kind == "sm" else "none"
    b = f'<path d="M{x - r:.1f} {y:.1f} L{x:.1f} {y - r * 1.25:.1f} L{x + r:.1f} {y:.1f} L{x:.1f} {y + r * 1.25:.1f} Z" fill="{fill}" stroke-width="1.3"/>'
    if kind in ("m", "sm"):
        if stem == "up":
            b += L(x, y - r * 1.25, x, y - sp * 3.6)
        else:
            b += L(x, y + r * 1.25, x, y + sp * 3.6)
    if dot:
        b += f'<circle cx="{x + r + 4:.1f}" cy="{y - 2:.1f}" r="1.4" fill="currentColor" stroke="none"/>'
    return b


def pos(top, step, sp=8):
    """step 0 = línea superior; cada paso medio espacio hacia abajo."""
    return top + step * sp / 2


def barline(x, top, sp=8, lines=5, ext=0, w=1.2, dash=None):
    return L(x, top - ext, x, top + (lines - 1) * sp + ext, w=w, dash=dash)


# fig 11 y 12: en el texto, pentagramas pequeños
def tiny(notes, w):
    top, sp = 6, 6
    b = staff(2, w - 2, top, sp) + barline(4, top, sp) + barline(w - 4, top, sp)
    for x, step, kind, stem in notes:
        b += note(x, pos(top, step, sp), kind, stem, sp)
    return svg(w, 6 + 4 * sp + 26, b, cls="fig inl staff")


save(11, tiny([(20, 2, "sb", None), (48, 2, "sm", "down")], 64), "inline",
     "Una semibreve contra una semimínima: la segunda es la cuarta parte de la primera.",
     "Pentagrama con una semibreve y una semimínima")
save(12, tiny([(18, 2, "sb", None), (40, 2, "sm", "down"), (60, 2, "sm", "down")], 76), "inline",
     "Semibreve seguida de dos semimínimas: sólo se multiplica la proporción doble.",
     "Pentagrama con una semibreve y dos semimínimas")

# fig 19 (y 20): dos pentagramas con las voces cruzadas
sp = 10
t1, t2 = 20, 110
b = staff(10, 330, t1, sp) + staff(10, 330, t2, sp) + barline(120, t1, sp, ext=8) + barline(120, t2, sp, ext=8)
b += note(40, pos(t1, 4, sp), "m", "down", sp) + T(30, pos(t1, 2, sp) - 2, "B", 13, weight=600)
b += note(80, pos(t1, 3, sp), "m", "down", sp) + T(72, pos(t1, 1, sp) - 4, "C", 13, weight=600)
ex, gx = 175, 255
b += note(ex, pos(t1, 4, sp), "m", "up", sp) + T(ex - 18, pos(t1, 6, sp) + 4, "E", 13, weight=600)
b += note(gx, pos(t1, 5, sp), "m", "up", sp) + T(gx + 18, pos(t1, 7, sp) + 2, "G", 13, weight=600)
b += note(55, pos(t2, 4, sp), "sb", None, sp) + T(38, pos(t2, 4, sp) + 4, "A", 13, weight=600)
b += note(ex, pos(t2, 4, sp), "m", "down", sp) + T(ex - 16, pos(t2, 7, sp) + 6, "D", 13, weight=600)
b += note(gx, pos(t2, 3, sp), "m", "down", sp) + T(gx + 18, pos(t2, 4, sp) + 4, "F", 13, weight=600)
b += L(ex, pos(t1, 4, sp) + 8, gx, pos(t2, 3, sp) - 8) + L(gx, pos(t1, 5, sp) + 8, ex, pos(t2, 4, sp) - 8)
save(19, svg(340, 170, b), "block",
     "De A a B una quinta, de A a C una sexta menor; de B a C, su diferencia. Las líneas cruzadas unen D–G y F–E.",
     "Dos pentagramas: arriba B, C | E, G; abajo A | D, F, con líneas cruzadas")

# fig 21
top, sp = 14, 10
b = staff(10, 300, top, sp)
for x, step, lab in [(90, 6, "A"), (160, 5, "C"), (230, 4, "B")]:
    b += note(x, pos(top, step, sp), "sb", None, sp) + T(x - 16, pos(top, step, sp) - 6, lab, 13, weight=600)
save(21, svg(310, 70, b), "block", "Para subir de A a B se intercala C, un grado, que modera la desigualdad.",
     "Pentagrama con tres semibreves A, C, B")


# ---------------------------------------------------------------- círculos por sectores
def pie(points, sectors, R=150, extra=""):
    """points: (ángulo°, etiqueta, discontinua). sectors: (ángulo° del centro, texto multilínea, radio relativo, tamaño)."""
    W = H = 2 * R + 150
    cx = cy = W / 2
    b = f'<circle cx="{cx}" cy="{cy}" r="{R}" stroke-width="2"/>'
    for pt in points:
        ang, lab, dash = pt[:3]
        la = pt[3] if len(pt) > 3 else ang
        a = math.radians(ang)
        x, y = cx + R * math.cos(a), cy + R * math.sin(a)
        b += L(cx, cy, x, y, dash="5 4" if dash else None)
        a = math.radians(la)
        lx, ly = cx + (R + 30) * math.cos(a), cy + (R + 30) * math.sin(a)
        for j, part in enumerate(lab.split("|")):
            b += T(lx, ly + 4 + (j - (lab.count("|")) / 2) * 15, part, 13)
    for ang, txt, rr, size in sectors:
        a = math.radians(ang)
        x, y = cx + R * rr * math.cos(a), cy + R * rr * math.sin(a)
        parts = txt.split("|")
        if size <= 10 and len(parts) == 1:
            rot = ang if -90 <= ang <= 90 else ang - 180
            b += T(x, y + 3, txt, size, italic=True, rot=rot)
            continue
        for j, part in enumerate(parts):
            b += T(x, y + 4 + (j - (len(parts) - 1) / 2) * (size + 2), part, size, italic=True)
    return svg(W, H, b + extra)


def mid(a, b2):
    return (a + b2) / 2


# fig 22: primera figura del capítulo X (ángulos según el original)
P = [(-90, "C|360", 0), (-43, "324 D", 0), (0, "288|576 E", 0), (45, "540 F", 0), (108, "486", 0, 101), (113, "G 480", 0, 121),
     (180, "A 432", 0), (-135, "b 405", 0)]
S = [(mid(-90, -43), "Tone|minor", .62, 13), (mid(-43, 0), "Tone|major", .62, 13), (mid(0, 45), "Semitone|major", .62, 13),
     (mid(45, 108), "Tone|minor", .62, 13), (110.5, "Schisme", .72, 10), (mid(113, 180), "Tone|minor", .62, 13),
     (mid(180, 225), "Semitone|major", .62, 13), (mid(-135, -90), "Tone|major", .62, 13)]
s = pie(P, S)
s = s.replace('font-size="9" text-anchor="middle" fill="currentColor" stroke="none" font-style="italic"',
              'font-size="9" text-anchor="middle" fill="currentColor" stroke="none" font-style="italic" transform="rotate(-70 {} {})"'.format(0, 0), 1)
save(22, pie(P, S), "block",
     "La octava (288–576) en círculo: C 360, D 324, E 288/576, F 540, G 486/480, A 432, b 405. El cisma separa G 486 de G 480.",
     "Círculo dividido en tonos mayores, menores, semitonos y un cisma")

P = [(-90, "C|360", 0), (-45, "324 D", 0), (0, "288|576 E", 0), (45, "540 F", 0), (115, "G 480", 0), (180, "A 432", 0),
     (-150, "b 405", 0), (-118, "♮ 384|B", 0)]
S = [(mid(-90, -45), "Tone|minor", .62, 13), (mid(-45, 0), "Tone|major", .62, 13), (mid(0, 45), "Semitone|major", .62, 13),
     (mid(45, 115), "Tone|major", .62, 13), (mid(115, 180), "Tone|minor", .62, 13), (mid(180, 210), "Semitone|major", .66, 11),
     (mid(-150, -118), "Semitone|minor|+ Schisme", .62, 10), (mid(-118, -90), "Semi-|tone|ma.", .7, 10)]
save(23, pie(P, S), "block",
     "Segunda división: el semitono entre A 432 y C 360 pasa por b 405 y ♮ 384 (semitono menor + cisma).",
     "Círculo con la octava dividida incluyendo b 405 y ♮ 384")

# Animadversions 51, 54, 55
P = [(-90, "360|E", 0), (-40, "324", 1), (0, "C 288|B 576", 0), (40, "540", 1), (115, "480", 1), (180, "432 D", 0), (-150, "405", 1)]
S = [(mid(-90, -40), "Tone|minor", .62, 13), (mid(-40, 0), "Tone|major", .62, 13), (mid(0, 40), "Semitone|major", .62, 13),
     (mid(40, 115), "Tone|major", .6, 13), (mid(115, 180), "Tone|minor", .6, 13), (mid(180, 210), "Semitone|major", .62, 12),
     (mid(-150, -90), "Tone|major", .6, 13)]
save(35, pie(P, S), "block", "Anim. 51: la octava CB dividida en D y E y luego subdividida (pp. 14 y 27).",
     "Círculo con tonos y semitonos; radios discontinuos en 324, 540, 480, 405")
P = [(-90, "360", 1), (-40, "320", 1), (0, "C 288|b 576", 0), (40, "540", 1), (115, "480", 0), (180, "432", 1), (-115, "384", 0)]
S = [(mid(-90, -40), "Tone|major", .62, 13), (mid(-40, 0), "Tone|minor", .62, 13), (mid(0, 40), "Semitone|major", .62, 13),
     (mid(40, 115), "Tone|major", .6, 13), (mid(115, 180), "Tone|minor", .6, 13), (mid(180, 245), "Tone|major", .6, 13),
     (mid(-115, -90), "Semit:|majus", .66, 12)]
save(36, pie(P, S, extra=""), "block",
     "Anim. 54: la octava dividida primero en tres partes iguales y luego subdividida; empieza una cuarta más allá que la anterior.",
     "Círculo con radios en 360, 320, 288/576, 540, 480, 432, 384")
P = [(-90, "C|360", 0), (-38, "324 b", 1, -44), (-33, "320", 1, -27), (0, "288 E|576", 0), (40, "540 F", 0), (115, "G 480", 0),
     (180, "A 432", 0), (-115, "♮ 384", 0)]
S = [(mid(-90, -38), "Tone|minor", .62, 13), (-35.5, "Schisme", .62, 10), (mid(-33, 0), "Tone|minor", .66, 12),
     (mid(0, 40), "Semitone|majus", .62, 13), (mid(40, 115), "Tone|major", .6, 13), (mid(115, 180), "Tone|minor", .6, 13),
     (mid(180, 245), "Tone|major", .6, 13), (mid(-115, -90), "Semit.|majus", .66, 12)]
save(37, pie(P, S), "block", "Anim. 55: la misma figura girada sobre su centro; el cisma queda entre 324 y 320.",
     "Círculo con el cisma entre 324 y 320")


# ---------------------------------------------------------------- tercera figura (círculos concéntricos)
def arc_path(cx, cy, r, a0, a1, sweep=1):
    x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
    span = (a1 - a0) % 360 if sweep else (a0 - a1) % 360
    large = 1 if span > 180 else 0
    return f"M{x0:.1f} {y0:.1f} A{r} {r} 0 {large} {sweep} {x1:.1f} {y1:.1f}"


def text_on_arc(idn, cx, cy, r, a0, a1, txt, size=13, rev=False):
    d = arc_path(cx, cy, r, a1, a0, 0) if rev else arc_path(cx, cy, r, a0, a1)
    return (f'<path id="{idn}" d="{d}" stroke="none"/><text font-size="{size}" fill="currentColor" stroke="none" '
            f'font-style="italic"><textPath href="#{idn}" startOffset="50%" text-anchor="middle">{txt}</textPath></text>')


cx = cy = 220
R = [55, 105, 155, 200]
b = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke-width="1.6"/>' for r in R)
b += L(cx, cy, cx, cy + R[3], w=1.6) + L(cx, cy - R[1], cx, cy - R[0]) + L(cx, cy - R[3], cx, cy - R[2])
b += L(cx - R[3], cy, cx - R[2], cy)
for r, lab in zip(R, ["1", "2", "4", "8"]):
    b += T(cx + 10, cy + r - 4, lab, 12)
b += T(cx + 10, cy - R[1] + 14, "3", 12) + T(cx + 10, cy - R[2] + 14, "6", 12) + T(cx - R[2] + 12, cy - 4, "5", 12)
b += T(cx - R[3] + 12, cy - 4, "10", 12) + T(cx - R[3] - 12, cy + 5, "E", 13, weight=600)
b += T(cx, cy - R[3] - 8, "D", 13, weight=600) + T(cx, cy + R[3] + 20, "C B", 13, weight=600)
b += text_on_arc("t16a", cx, cy, R[0] - 14, 150, 390, "Diapason, or Eighth", 12)
b += text_on_arc("t16b", cx, cy, R[1] - 14, 95, 265, "Diapente, or Fifth", 12)
b += text_on_arc("t16c", cx, cy, R[1] - 14, -85, 85, "Diatessaron, or Fourth", 12)
b += text_on_arc("t16d", cx, cy, R[2] - 14, 95, 175, "Ditone, or Third major", 12)
b += text_on_arc("t16e", cx, cy, R[3] - 14, 185, 265, "Third minor", 12)
b += text_on_arc("t16f", cx, cy, R[2] - 14, 190, 440, "Hexachordon minus, or Sixth minor", 12)
b += text_on_arc("t16g", cx, cy, R[3] - 14, -85, 85, "Hexachordon majus, or Sixth major", 12)
save(16, svg(440, 450, b), "block",
     "Tercera figura: la octava como círculo. Cada arco entre dos divisiones de la cuerda (1, 2, 3, 4, 5, 6, 8, 10) es una consonancia.",
     "Círculos concéntricos con los nombres de las consonancias sobre los arcos")


# ---------------------------------------------------------------- figura sexta (hexacordos)
cx = cy = 230
R = [60, 105, 150, 195]
b = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke-width="1.6"/>' for r in R)
ANG = {"C": -90, "D": -40, "E": 3, "F": 40, "G": 118, "A": 180, "b": -145, "B": -112}
rings = {2: [("F", "ut"), ("G", "re"), ("A", "mi"), ("b", "fa"), ("C", "sol"), ("D", "la")],   # exterior: voz en b
         1: [("C", "ut"), ("D", "re"), ("E", "mi"), ("F", "fa"), ("G", "sol"), ("A", "la")],   # media: natural
         0: [("G", "ut"), ("A", "re"), ("B", "mi"), ("C", "fa"), ("D", "sol"), ("E", "la")]}   # interior: ♮
for ring, items in rings.items():
    r0, r1 = R[ring], R[ring + 1]
    for letter, syl in items:
        a = math.radians(ANG[letter])
        b += L(cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + r1 * math.cos(a), cy + r1 * math.sin(a))
        rm = (r0 + r1) / 2
        b += T(cx + rm * math.cos(a + .13), cy + rm * math.sin(a + .13) + 4, syl, 12, italic=True)
for letter, lab in [("C", "C 360"), ("D", "324 D|320"), ("E", "288|576 E"), ("F", "540"), ("G", "G 480|486"),
                    ("A", "A 432"), ("b", "b 405"), ("B", "♮ 384")]:
    a = math.radians(ANG[letter])
    lx, ly = cx + (R[3] + 28) * math.cos(a), cy + (R[3] + 28) * math.sin(a)
    parts = lab.split("|")
    for j, p in enumerate(parts):
        b += T(lx, ly + 4 + (j - (len(parts) - 1) / 2) * 14, p, 12)
b += text_on_arc("t24a", cx, cy, (R[1] + R[2]) / 2 - 4, 195, 260, "Voice naturall", 13)
b += text_on_arc("t24b", cx, cy, (R[2] + R[3]) / 2 - 4, -30, 35, "Voice in b flat", 13)
b += text_on_arc("t24c", cx, cy, (R[0] + R[1]) / 2 + 4, 55, 125, "Voice in ♮", 13, rev=True)
save(24, svg(520, 470, f'<g transform="translate(30 0)">{b}</g>'), "block",
     "Figura sexta: los tres hexacordos (voz en b, natural y en ♮) sobre la octava, con las sílabas ut re mi fa sol la.",
     "Tres anillos concéntricos con las sílabas de los hexacordos")


# ---------------------------------------------------------------- figura de la mano (p. 38): escala logarítmica
def ylog(v, y0=30, H=420, lo=270, hi=540):
    return y0 + H * math.log(v / lo) / math.log(hi / lo)


rows = [(270, "270"), (288, "288"), (303.75, "303¾"), (322, "320|324"), (362, "360|364½"), (384, "384"), (405, "405"),
        (429, "426⅔|432"), (483, "480|486"), (512, "512"), (540, "540")]
colx = [70, 120, 170, 220, 270, 320, 370, 420]
b = L(20, 20, 20, 470) + "".join(L(x, 20, x, 470) for x in colx)
for v, lab in rows:
    parts = lab.split("|")
    for j, p in enumerate(parts):
        b += T(45, ylog(v) + 4 + (j - (len(parts) - 1) / 2) * 11, p, 10)
cells = {0: [(303.75, "fa"), (322, "mi"), (362, "re"), (405, "ut"), (483, "la"), (540, "sol")],
         1: [(322, "la"), (362, "sol"), (405, "fa"), (429, "mi"), (483, "re"), (540, "ut")],
         2: [(288, "mi"), (322, "re"), (362, "ut"), (429, "la"), (483, "sol"), (540, "fa")],
         3: [(288, "la"), (322, "sol"), (362, "fa"), (384, "mi"), (429, "re"), (483, "ut")],
         4: [(288, "re"), (322, "ut"), (384, "la"), (429, "sol"), (483, "fa"), (512, "mi")]}
for c, items in cells.items():
    for v, syl in items:
        y = ylog(v)
        b += L(colx[c], y, colx[c + 1], y, w=1) + T((colx[c] + colx[c + 1]) / 2, y - 3, syl, 12, italic=True)
for v, x1 in [(322, 420), (384, 420), (429, 470), (512, 470)]:
    b += L(colx[5], ylog(v), x1, ylog(v), w=1)
b += L(colx[0], ylog(270), colx[3], ylog(270), dash="4 3")
b += T(145, ylog(296), "b", 16, italic=True) + T(245, ylog(500), "♮", 16)
b += T(195, ylog(388), "Voice", 11, italic=True) + T(195, ylog(400), "natu-", 11, italic=True) + T(195, ylog(412), "rall", 11, italic=True)
b += T(490, ylog(429) + 4, "8va", 12, italic=True)
save(25, svg(510, 490, b), "block",
     "Los cambios de una sola voz en tres órdenes (voz en b, natural, en ♮). Las alturas siguen la escala logarítmica de la cuerda, como en el original.",
     "Cuadrícula de sílabas por columnas y alturas numeradas")


# ---------------------------------------------------------------- figura de los tres órdenes (p. 41)
R26 = [("e", 72), ("d", 81), ("c", 90), ("b", 96), ("A", 108), ("G", 120), ("F", 135), ("E", 144), ("D", 162), ("C", 180),
       ("B", 192), ("A", 216), ("G", 240), ("F", 270), ("E", 288), ("D", 324), ("C", 360), ("B", 384), ("A", 432), ("G", 486),
       ("F", 540)]
rnum = {72: "72", 81: "80 or 81", 90: "90", 96: "96", 108: "108", 120: "120", 135: "135", 144: "144", 162: "160 or 162",
        180: "180", 192: "192", 216: "216", 240: "240", 270: "270", 288: "288", 324: "320 or 324", 360: "360", 384: "384",
        432: "432", 486: "480", 540: "540"}


def y26(v):
    return 50 + 560 * math.log(v / 72) / math.log(540 / 72)


b = T(160, 26, "b flat", 15, italic=True) + T(430, 26, "♮ sharpe", 15, italic=True)
b += L(300, 34, 300, 620, w=1.6)
for let, v in R26:
    y = y26(v)
    b += T(24, y + 4, let, 13, weight=600) + L(40, y, 560, y, w=1)
    b += T(520, y - 3, rnum[v], 11)
left = {162: "la", 180: "sol", 192: "fa", 216: "mi", 240: "re", 270: "ut"}
mids = {108: "la", 120: "sol", 135: "fa", 144: "mi", 162: "re", 180: "ut"}
right = {72: "la", 81: "sol", 90: "fa", 96: "mi", 108: "re"}
for d, x in [(left, 220), (mids, 300), (right, 380)]:
    for v, s in d.items():
        b += f'<rect x="{x - 14}" y="{y26(v) - 12}" width="28" height="13" fill="var(--bg, #F2F0EF)" stroke="none"/>' + T(x, y26(v) - 2, s, 12, italic=True)
for v, lab in [(384, "&amp;c. 405"), (432, "432"), (486, "480 or 486"), (540, "540")]:
    b += f'<rect x="196" y="{y26(v) - 12}" width="68" height="13" fill="var(--bg, #F2F0EF)" stroke="none"/>' + T(230, y26(v) - 2, lab, 11)
b += T(80, y26(120) + 5, "G", 15, italic=True, weight=600) + T(340, y26(120) - 2, "G ut", 12, italic=True)
for x in (80, 340):
    b += f'<path d="M{x - 4} {y26(180) - 8} v16 M{x + 4} {y26(180) - 8} v16 M{x - 4} {y26(180) - 3} h8 M{x - 4} {y26(180) + 3} h8" stroke-width="1.3"/>'
for x, v in [(80, 270), (360, 270), (360, 540)]:
    b += T(x, y26(v) + 6, "𝄢", 20)
for x, v in [(150, 96), (150, 192), (150, 384)]:
    b += T(x, y26(v) - 1, "♭", 16)
for x, v in [(430, 96), (430, 192), (430, 384)]:
    b += T(x, y26(v) - 1, "♮", 15)
save(26, svg(580, 630, b), "block",
     "Los tres órdenes de la escala en tres octavas (72–540), con las claves de sol, do y fa, y las voces en b y en ♮.",
     "Tabla de líneas con letras de notas, números y sílabas")


# ---------------------------------------------------------------- Superius, Tenor, Contratenor, Bassus (p. 42)
def voice_staff(x0, title, lines, spaces, letters_side, clef=None, below=None):
    sp = 34
    top = 40
    w = 260
    b = T(x0 + w / 2, 18, title, 13, weight=600, extra=' letter-spacing="2"')
    for i, (let, num) in enumerate(lines):
        y = top + i * sp
        b += L(x0 + 24, y, x0 + w - 24, y, w=1.1)
        b += T(x0 + w * .42, y - 4, num, 12)
        lx = x0 + 10 if letters_side == "L" else x0 + w - 10
        b += T(lx, y + 4, let, 12, weight=600)
    for i, (let, num) in enumerate(spaces):
        y = top + i * sp + sp / 2
        b += T(x0 + w * .6, y + 5, num, 12)
        lx = x0 + 18 if letters_side == "L" else x0 + w - 18
        b += T(lx, y + 4, let, 12, weight=600)
    if clef == "C":
        b += f'<path d="M{x0 + 30} {top} v{sp * 4} M{x0 + 40} {top} v{sp * 4} M{x0 + 30} {top + sp} h10 M{x0 + 30} {top + sp * 2} h10 M{x0 + 30} {top + sp * 3} h10" stroke-width="1.2"/>'
    if clef == "Clow":
        b += f'<path d="M{x0 + 30} {top + sp * 2} v{sp * 2} M{x0 + 40} {top + sp * 2} v{sp * 2} M{x0 + 30} {top + sp * 3} h10" stroke-width="1.2"/>'
    if clef == "G":
        b += T(x0 + 34, top + sp * 3 + 5, "G", 14, italic=True, weight=600)
    if clef == "F":
        b += T(x0 + 34, top + sp * 1 + 7, "𝄢", 20)
    return b


s27 = voice_staff(0, "SUPERIUS", [("F", "67½"), ("D", "80 or 81"), ("B", "96"), ("G", "120"), ("E", "144")],
                  [("E", "72"), ("C", "90"), ("A", "108"), ("F", "135")], "L", "G")
s27 += voice_staff(280, "TENOR", [("E", "144"), ("C", "180"), ("A", "216"), ("F", "270"), ("D", "320 or 324")],
                   [("D", "160 or 162"), ("B", "192"), ("G", "240"), ("E", "288")], "R", "C")
save(27, svg(540, 190, s27), "block", "Superius y Tenor: cada línea y espacio con su letra y su número de cuerda.",
     "Dos pentagramas con letras y números")
s28 = voice_staff(0, "CONTRA TENOR", [("B", "96"), ("G", "120"), ("E", "144"), ("C", "180"), ("A", "216")],
                  [("A", "108"), ("F", "135"), ("D", "160 or 162"), ("B", "192")], "L", "Clow")
s28 += voice_staff(280, "BASSUS", [("A", "216"), ("F", "270"), ("D", "320 or 324"), ("B", "384"), ("G", "480")],
                   [("G", "240"), ("E", "288"), ("C", "360"), ("A", "432")], "R", "F")
s28 += T(280 + 260 * .6, 40 + 34 * 4 + 22, "540", 12) + T(530, 40 + 34 * 4 + 22, "F", 12, weight=600)
save(28, svg(540, 215, s28), "block", "Contratenor y Bassus.", "Dos pentagramas con letras y números")


# ---------------------------------------------------------------- disminución y síncopa (p. 53)
sp = 10
t1, t2 = 40, 140
b = T(60, 22, "Superius.", 13, italic=True) + T(500, 22, "Syncopa", 13, italic=True)
b += staff(10, 600, t1, sp) + staff(10, 600, t2, sp)
b += T(26, pos(t1, 6, sp) + 6, "G", 16, italic=True, weight=600) + T(26, pos(t2, 2, sp) + 10, "𝄢", 24)
bars = [50, 140, 230, 320, 410]
for x in bars:
    b += barline(x, t1, sp) + barline(x, t2, sp)
mel = [[2, 3, 4, 5], [4, 3, 2, 1], [-1, 2, 1, -1], [1, 3, 2, 1]]   # pasos desde la línea superior
for i, bar in enumerate(mel):
    xs = [bars[i] + 16 + j * 20 for j in range(4)]
    for j, st in enumerate(bar):
        kind = "m" if (i == 2 and j == 1) else "sm"
        b += note(xs[j], pos(t1, st, sp), kind, "down", sp)
    b += L(xs[0], pos(t1, bar[0], sp) + 34, xs[3], pos(t1, bar[3], sp) + 34, w=1)
bass = [7, 7, 7, 6]
for i, st in enumerate(bass):
    x = bars[i] + 40
    b += note(x, pos(t2, st, sp), "m", "up", sp)
    b += L(bars[i] + 16, t1 + 4 * sp + 8, bars[i] + 16, t2 - 6, dash="2 3", w=1)
b += T(385, pos(t1, 3, sp) + 4, "etc.", 12, italic=True) + T(385, pos(t2, 3, sp) + 4, "etc.", 12, italic=True)
b += barline(418, t1, sp, w=1) + barline(422, t1, sp, w=1) + barline(418, t2, sp, w=1) + barline(422, t2, sp, w=1)
# síncopa
b += T(436, pos(t1, 4, sp) - 6, "3", 13) + T(440, pos(t1, 6, sp) + 6, "G", 16, italic=True, weight=600)
b += note(458, pos(t1, 4, sp), "sb", None, sp) + note(480, pos(t1, 3, sp), "m", "down", sp)
b += barline(497, t1, sp) + f'<path d="M482 {t1 + 6} Q497 {t1 - 6} 512 {t1 + 6}" stroke-width="1.1"/>'
b += note(514, pos(t1, 3, sp), "m", "down", sp) + note(536, pos(t1, 4, sp), "sb", None, sp)
b += barline(552, t1, sp) + note(576, pos(t1, 3, sp), "sb", None, sp, dot=False)
b += f'<circle cx="563" cy="{pos(t1, 3, sp)}" r="1.4" fill="currentColor" stroke="none"/>'
b += T(497, t1 - 8, "B", 12, weight=600) + T(514, t1 + 6, "D", 12, weight=600) + T(576, t1 - 4, "F", 12, weight=600)
b += barline(596, t1, sp) + barline(600, t1, sp)
b += T(520, t2 - 14, "Exemplum.", 13, italic=True)
b += T(440, pos(t2, 2, sp) + 10, "𝄢", 22) + T(458, pos(t2, 2, sp) - 6, "3", 12)
b += note(470, pos(t2, 3, sp), "sb", None, sp) + T(470, t2 - 2, "A", 12, weight=600)
b += barline(497, t2, sp) + note(522, pos(t2, 4, sp), "sb", None, sp, dot=True) + T(522, t2 - 2, "C", 12, weight=600)
b += barline(552, t2, sp) + note(572, pos(t2, 5, sp), "sb", None, sp, dot=True) + T(572, t2 + 4, "E", 12, weight=600)
b += barline(596, t2, sp) + barline(600, t2, sp)
for x in (497, 552):
    b += L(x, t1 + 4 * sp + 6, x, t2 - 16, dash="2 3", w=1)
save(29, svg(612, 200, b), "block",
     "Disminución: contra cada nota del bajo, cuatro del superius; la primera consonante, la segunda puede disonar si va por grado. Síncopa: el final de una nota suena con el comienzo de otra en la voz contraria.",
     "Ejemplo a dos voces de disminución y síncopa")


# ---------------------------------------------------------------- Animadversions
# fig 31: contar exclusiva e inclusivamente
cx0, k, y = 40, 40, 90
b = ""
for i in range(8):
    x = cx0 + i * k
    if i in (0, 4, 7):
        b += T(x, y + 5, str(i + 1), 15)
    else:
        b += f'<circle cx="{x}" cy="{y}" r="2" fill="currentColor" stroke="none"/>'
xa, xb, xc = cx0, cx0 + 4 * k, cx0 + 7 * k
b += f'<path d="M{xa} {y - 12} Q{(xa + xc) / 2} {y - 80} {xc} {y - 12}"/>' + T((xa + xc) / 2, y - 52, "8", 14)
b += f'<path d="M{xa} {y - 12} Q{(xa + xb) / 2} {y - 55} {xb} {y - 12}"/>' + T((xa + xb) / 2, y - 36, "5", 14)
b += T((xa + xb) / 2, y - 18, "1 + 4", 13) + T((xb + xc) / 2, y - 18, "+ 3", 13)
b += f'<path d="M{xa} {y + 12} Q{(xa + xc) / 2} {y + 80} {xc} {y + 12}"/>' + T((xa + xc) / 2, y + 62, "8th", 13, italic=True)
b += f'<path d="M{xa} {y + 12} Q{(xa + xb) / 2} {y + 50} {xb} {y + 12}"/>' + T((xa + xb) / 2, y + 40, "5th", 13, italic=True)
b += f'<path d="M{xb} {y + 12} Q{(xb + xc) / 2} {y + 46} {xc} {y + 12}"/>' + T((xb + xc) / 2, y + 40, "4th", 13, italic=True)
b += T(xc + 20, y - 46, "Exclusively", 13, italic=True, anchor="start") + T(xc + 20, y + 52, "Inclusively", 13, italic=True, anchor="start")
save(31, svg(440, 180, b), "block",
     "Contando exclusivamente, la quinta está 4 notas por encima (1 + 4) y la octava 7; contando inclusivamente, quinta + cuarta = octava.",
     "Ocho puntos con arcos exclusivos arriba e inclusivos abajo")

# fig 32: la cuerda AB dividida en 2, 3, 4, 5, 6 partes (An. 10)
W, x0, row = 520, 40, 22
NAMES = {2: [[(2, 1, "Eighth")]],
         3: [[(3, 2, "Fifth"), (2, 1, "Eighth")], [(3, 1, "Twelfth")]],
         4: [[(4, 3, "Fourth"), (3, 2, "Fifth"), (2, 1, "Eighth")], [(4, 2, "Eighth")], [(4, 1, "Fifteenth")]],
         5: [[(5, 4, "Third ma."), (4, 3, "Fourth"), (3, 2, "Fifth"), (2, 1, "Eighth")], [(5, 3, "Sixth major")],
             [(5, 2, "Tenth major")], [(5, 1, "Seventeenth major")]],
         6: [[(6, 5, "Third mi."), (5, 4, "Third ma."), (4, 3, "Fourth"), (3, 2, "Fifth"), (2, 1, "Eighth")],
             [(6, 4, "Fifth")], [(6, 3, "Eighth")], [(6, 2, "Twelfth")], [(6, 1, "Nineteenth")]]}
b = ""
y = 10
X = lambda f: x0 + f * W
for n in range(2, 7):
    y_start = y
    for line in NAMES[n]:
        for m1, m2, name in line:
            a, c = X(1 - m1 / n), X(1 - m2 / n)
            b += f'<rect x="{a:.1f}" y="{y}" width="{c - a:.1f}" height="{row}" stroke-width="1"/>'
            b += T((a + c) / 2, y + 15, name, 11, italic=True)
        y += row
    for m in range(n, 0, -1):
        b += T(X(1 - m / n) + (3 if m == n else 0), y_start + 2, str(m), 10, anchor="start" if m == n else "middle")
scale = [(540, "C"), (450, "D"), (432, "E"), (405, "F"), (360, "G"), (324, "H"), (270, "I"), (216, "K"), (180, "L"),
         (135, "M"), (108, "N"), (90, "O")]
for v, let in scale:
    xx = X((540 - v) / 540)
    b += L(xx, 10, xx, y, dash="2 3", w=.8)
    b += T(xx, y + 14, str(v), 10) + T(xx, y + 28, let, 11, weight=600)
steps = ["Third mi.", "Semit. mi.", "Semit. ma.", "Tone ma.", "Tone mi.", "Third mi.", "Third ma.", "Third mi.", "Fourth",
         "Third ma.", "Third mi."]
for i, name in enumerate(steps):
    xa, xb2 = X((540 - scale[i][0]) / 540), X((540 - scale[i + 1][0]) / 540)
    b += T((xa + xb2) / 2 + 4, y + 40, name, 10, italic=True, anchor="start", rot=90)
b += T(16, (10 + y) / 2, "A", 18, italic=True) + T(x0 + W + 18, (10 + y) / 2, "B", 18, italic=True)
b += L(x0, y, x0 + W, y, w=1.6)
save(32, svg(W + 80, y + 120, b), "block",
     "Anim. 10: el espacio AB dividido realmente en 2, 3, 4, 5 y 6 partes iguales; debajo, las longitudes de cuerda (sobre 540) y los intervalos entre ellas.",
     "Diagrama de cajas: divisiones de una cuerda con los nombres de las consonancias")


# fig 33: suma y resta de razones (An. 11)
def frac(a, b2):
    return f'<span class="fr"><sup>{a}</sup><sub>{b2}</sub></span>'


def chord(y, mark, labels, left, right):
    """cuerda de 12 partes; mark: [(pos, etiqueta)]"""
    k = 22
    x0 = 30
    s = T(x0 - 14, y + 5, left, 13, italic=True) + T(x0 + 12 * k + 16, y + 5, right, 13, italic=True)
    s += L(x0, y, x0 + 12 * k, y, w=1.6)
    for i in range(13):
        s += L(x0 + i * k, y - 4, x0 + i * k, y + 4, w=.9)
    for p, lab in mark:
        s += L(x0 + p * k, y - 9, x0 + p * k, y + 9, w=1.8) + T(x0 + p * k, y - 13, lab, 12)
    return s


b = ""
b += chord(30, [(6, "6"), (9, "9"), (12, "12")], None, "B", "N")
b += chord(85, [(0, "12"), (3, "9"), (6, "6")], None, "N", "B")
b += chord(140, [(6, "6"), (8, "8"), (9, "9")], None, "B", "N")
b += chord(195, [(0, "12"), (3, "9"), (4, "8")], None, "N", "B")
save(33, svg(340, 215, b), "block",
     "Las cuatro cuerdas de 12 partes que acompañan a los ejemplos: ¾ · ⅔ = ½ (cuarta + quinta = octava), y ⅔ : ¾ = 8/9 (quinta − cuarta = tono mayor). Ver las ecuaciones en el texto.",
     "Cuatro cuerdas de 12 partes con las divisiones 12, 9, 8 y 6")
META["33"]["html"] = (
    '<div class="eqs">'
    f'<p>{frac(3, 4)} + {frac(2, 3)} = {frac(6, 12)} = {frac(1, 2)}, i.e. ▽4 + ▽5 = ▽8.</p>'
    f'<p>{frac(4, 3)} + {frac(3, 2)} = {frac(12, 6)} = {frac(2, 1)}, i.e. △4 + △5 = △8.</p>'
    f'<p>{frac(2, 3)} − {frac(3, 4)} = {frac(8, 9)}, i.e. ▽5 − ▽4 = ▽2 Major.</p>'
    f'<p>{frac(3, 2)} − {frac(4, 3)} = {frac(9, 8)}, i.e. △5 − △4 = △2 Major.</p></div>')

# fig 34: círculo de la octava 6–3 (An. 17)
cx = cy = 210
R = [50, 95, 140, 185]
b = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke-width="1.6"/>' for r in R)
for ang, lab in [(-150, "4"), (-30, "5"), (90, "3·6")]:
    a = math.radians(ang)
    b += L(cx, cy, cx + R[3] * math.cos(a), cy + R[3] * math.sin(a))
    b += T(cx + (R[3] + 16) * math.cos(a), cy + (R[3] + 16) * math.sin(a) + 5, lab, 14)
b += f'<circle cx="{cx}" cy="{cy}" r="3" fill="currentColor" stroke="none"/>'
for ang, lab in [(-90, "G"), (-30, "M"), (30, "F"), (90, "H"), (150, "K"), (-150, "I")]:
    a = math.radians(ang)
    b += T(cx + (R[0] - 12) * math.cos(a), cy + (R[0] - 12) * math.sin(a) + 5, lab, 12, italic=True)
b += text_on_arc("t34a", cx, cy, R[3] - 12, -140, -40, "Third major", 12)
b += text_on_arc("t34b", cx, cy, R[2] - 12, -148, -95, "Sixth major", 12)
b += text_on_arc("t34c", cx, cy, R[1] - 12, -60, -10, "Fifth", 12)
b += text_on_arc("t34d", cx, cy, R[3] + 4, 20, 80, "Third minor", 12, rev=True)
b += text_on_arc("t34e", cx, cy, R[3] - 12, 140, 200, "Fourth", 12)
b += text_on_arc("t34f", cx, cy, R[1] + 16, 60, 120, "Sixth minor", 12, rev=True)
save(34, svg(420, 430, b), "block",
     "Anim. 17: la octava de 6 a 3 convertida en círculo y dividida en tres partes iguales en 4 y 5.",
     "Círculos concéntricos con tres radios en 4, 5 y 3·6")

# fig 38
def logline(x0, w, top, bot, ticks_top, title):
    s = T(x0 + w / 2, 16, title, 13, italic=True) + L(x0, 40, x0 + w, 40, w=1.6)
    lo, hi = top[0], top[-1]
    for i, v in enumerate(top):
        x = x0 + w * math.log(v / lo) / math.log(hi / lo)
        s += L(x, 34, x, 46) + T(x, 30, str(v), 12) + T(x, 62, bot[i], 12)
    return s


b = logline(20, 240, [288, 360, 432, 576], ["270", "337½", "405", "540"], None, "The First")
b += logline(300, 240, [288, 384, 480, 576], ["270", "360", "450", "540"], None, "The Second")
save(38, svg(560, 72, b), "block",
     "Anim. 56: dos octavas, divididas como CB (p. 14) y como CI (An. 10); las posiciones, en escala logarítmica.",
     "Dos líneas divididas con números arriba y abajo")

# fig 44: razón extrema y media
Z, S_, A_ = 20, 220, 560
ratio = (1 + math.sqrt(5)) / 2 + 1  # ZA/ZS = 2.618...
k = (A_ - Z) / ratio
xs = {"S": Z + k}
for semis, let in [(5, "N"), (9, "I"), (12, "F"), (17, "A")]:
    xs[let] = Z + k * ratio ** (semis / 17)
b = L(Z, 30, xs["A"], 30, w=1.8) + T(Z, 22, "Z", 14, italic=True, weight=600)
for let, x in xs.items():
    b += L(x, 25, x, 35) + T(x, 20, let, 14, italic=True, weight=600)
b += T((xs["S"] + xs["A"]) / 2, 48, "17", 12)


def span(a, c, y, lab, style):
    d = {"solid": None, "dash": "6 4", "dot": "1.5 3"}[style]
    return L(xs[a], y, xs[c], y, dash=d) + L(xs[a], y - 4, xs[a], y + 4) + L(xs[c], y - 4, xs[c], y + 4) + T((xs[a] + xs[c]) / 2, y + 15, lab, 12)


b += span("S", "N", 62, "5", "solid") + span("N", "A", 62, "12", "dash")
b += span("N", "I", 92, "4", "solid") + span("I", "A", 92, "8", "dash")
b += span("S", "I", 122, "9", "dot") + span("I", "F", 122, "3", "solid") + span("F", "A", 122, "5", "dash")
b += span("N", "F", 152, "7", "dot")
save(44, svg(580, 175, b), "block",
     "SA dividida en 17 semitonos iguales (posiciones geométricas desde Z): SN 5, NI 4, IF 3, FA 5; NA 12, IA 8, SI 9, NF 7.",
     "Línea ZA con puntos S, N, I, F, A y segmentos medidos en semitonos")

json.dump(META, open(os.path.join(OUT, "meta.json"), "w"), ensure_ascii=False, indent=1)
print(len(META), "figuras")
