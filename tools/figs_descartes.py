"""Figuras del Compendium of Musick (1653) redibujadas en SVG (las que no son música: ver music_descartes.py).

Cada figura se dibuja a partir de la lectura del facsímil (Wellcome b30338293).
Las posiciones que en el original son medidas (divisiones de cuerda, escalas)
se calculan a partir de los números que el propio libro da.
Uso: python3 figs_descartes.py <carpeta_salida>
"""
import math, os, re, sys, json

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


_SMUFL = {}


def smufl(code, x, y, space, title=""):
    """Glifo SMuFL de la fuente Leipzig de Verovio. (x, y) es el origen del glifo: para las claves, la línea
    que indican (sol: la línea de G; do: la de C; fa: la de F, que pasa entre los dos puntos)."""
    if code not in _SMUFL:
        import verovio
        d = os.path.join(os.path.dirname(verovio.__file__), "data", "Leipzig", f"{code}.xml")
        _SMUFL[code] = re.search(r' d="([^"]+)"', open(d).read()).group(1)
    k = space / 250
    t = f"<title>{title}</title>" if title else ""
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.4f} {k:.4f})" stroke="none" fill="currentColor">{t}'
            f'<path transform="scale(1,-1)" d="{_SMUFL[code]}"/></g>')


G_CLEF, C_CLEF, F_CLEF, FLAT, NATURAL = "E050", "E05C", "E062", "E260", "E261"
# extensión de cada glifo sobre y bajo su origen (unidades de la fuente, de Leipzig.xml)
EXTENT = {G_CLEF: (1083, 655), C_CLEF: (502, 502), F_CLEF: (251, 581), FLAT: (469, 175), NATURAL: (351, 351)}


def max_height(code, up, down, cap=.06, room=.42):
    """Altura máxima (en px) que puede tener el glifo sin salirse de la franja de su línea."""
    a, b = EXTENT[code]
    return min(cap, room * up / a, room * down / b) * (a + b)


def smufl_h(code, x, y, height, title=""):
    """Glifo con su origen en la línea y una altura total dada (para igualar el tamaño de las claves)."""
    a, b = EXTENT[code]
    return smufl(code, x, y, height / (a + b) * 250, title)


def smufl_fit(code, x, y, up, down, title="", cap=.06, room=.42):
    """Glifo con su origen en la línea (y), escalado para quedarse en la franja de su línea.
    En estas figuras cada línea es un «unigrama» independiente (la línea es la nota): una clave o
    una alteración pertenece solo a su línea y no puede acercarse a otra más que a la suya.
    up/down = distancia a la línea de arriba y de abajo; ocupa como mucho room de cada hueco."""
    a, b = EXTENT[code]
    k = min(cap, room * up / a, room * down / b)
    return smufl(code, x, y, k * 250, title)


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
            yy = ly + 4 + (j - (lab.count("|")) / 2) * 15
            if part.startswith("♮ "):
                part = part[2:]
                b += smufl(NATURAL, lx - len(part) * 3.6 - 9, yy - 4, 7, "natural")
            b += T(lx, yy, part, 13)
    for sec in sectors:
        ang, txt, rr, size = sec[:4]
        mode = sec[4] if len(sec) > 4 else ""
        a = math.radians(ang)
        x, y = cx + R * rr * math.cos(a), cy + R * rr * math.sin(a)
        parts = txt.split("|")
        if mode == "out":  # sector demasiado estrecho: rótulo fuera, con línea guía
            ro = R + sec[5] if len(sec) > 5 else R + 24
            x0, y0 = cx + R * .93 * math.cos(a), cy + R * .93 * math.sin(a)
            x1, y1 = cx + (ro - 10) * math.cos(a), cy + (ro - 10) * math.sin(a)
            b += L(x0, y0, x1, y1, w=.8)
            tx, ty = cx + ro * math.cos(a), cy + ro * math.sin(a)
            b += T(tx, ty + 4, txt.replace("|", " "), size, italic=True)
            continue
        if mode == "radial" or (size <= 10 and len(parts) == 1):
            rot = ang if -90 <= ang <= 90 else ang - 180
            nx, ny = -math.sin(a), math.cos(a)  # perpendicular al radio
            for j, part in enumerate(parts):
                off = (j - (len(parts) - 1) / 2) * (size + 1)
                if not (-90 <= ang <= 90):
                    off = -off
                b += T(x + nx * off, y + ny * off + 3, part, size, italic=True, rot=rot)
            continue
        for j, part in enumerate(parts):
            b += T(x, y + 4 + (j - (len(parts) - 1) / 2) * (size + 2), part, size, italic=True)
    return svg(W, H, b + extra)


def mid(a, b2):
    return (a + b2) / 2


# fig 22: primera figura del capítulo X (ángulos según el original)
P = [(-90, "C|360", 0), (-43, "324 D", 0), (0, "288|576 E", 0), (45, "540 F", 0), (108, "486", 0, 96), (113, "G 480", 0, 127),
     (180, "A 432", 0), (-135, "b 405", 0)]
S = [(mid(-90, -43), "Tone|minor", .62, 13), (mid(-43, 0), "Tone|major", .62, 13), (mid(0, 45), "Semitone|major", .62, 13),
     (mid(45, 108), "Tone|minor", .62, 13), (110.5, "Schisme", 0, 10, "out", 30), (mid(113, 180), "Tone|minor", .62, 13),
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
     (mid(45, 115), "Tone|major", .62, 13), (mid(115, 180), "Tone|minor", .62, 13), (mid(180, 210), "Semitone major", .56, 10, "radial"),
     (mid(-150, -118), "Semitone minor|+ Schisme", .64, 9.5, "radial"), (mid(-118, -90), "Semitone major", .56, 10, "radial")]
save(23, pie(P, S), "block",
     "Segunda división: el semitono entre A 432 y C 360 pasa por b 405 y ♮ 384 (semitono menor + cisma).",
     "Círculo con la octava dividida incluyendo b 405 y ♮ 384")

# ---------------------------------------------------------------- tercera figura (círculos concéntricos)
def arc_path(cx, cy, r, a0, a1, sweep=1):
    x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
    span = (a1 - a0) % 360 if sweep else (a0 - a1) % 360
    large = 1 if span > 180 else 0
    return f"M{x0:.1f} {y0:.1f} A{r} {r} 0 {large} {sweep} {x1:.1f} {y1:.1f}"


def band_text(idn, cx, cy, rin, rout, a0, a1, txt, size=12, rev=False):
    """Texto en arco centrado en el anillo [rin, rout]: hacia fuera si el arco va en sentido horario, hacia dentro si rev."""
    mid_r = (rin + rout) / 2
    r = mid_r + size * .32 if rev else mid_r - size * .32
    return text_on_arc(idn, cx, cy, r, a0, a1, txt, size, rev)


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
b += band_text("t16a", cx, cy, 0, R[0], 150, 390, "Diapason, or Eighth", 12)
b += band_text("t16b", cx, cy, R[0], R[1], 100, 260, "Diapente, or Fifth", 12)
b += band_text("t16c", cx, cy, R[0], R[1], -80, 80, "Diatessaron, or Fourth", 12)
b += band_text("t16d", cx, cy, R[1], R[2], 100, 172, "Ditone, or Third major", 12, rev=True)
b += band_text("t16e", cx, cy, R[2], R[3], 190, 262, "Third minor", 12)
b += band_text("t16f", cx, cy, R[1], R[2], 192, 436, "Hexachordon minus, or Sixth minor", 12)
b += band_text("t16g", cx, cy, R[2], R[3], -80, 80, "Hexachordon majus, or Sixth major", 12)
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
b += band_text("t24a", cx, cy, R[1], R[2], 196, 258, "Voice naturall", 13)
b += band_text("t24b", cx, cy, R[2], R[3], -30, 34, "Voice in b flat", 13)
b += band_text("t24c", cx, cy, R[0], R[1], 62, 112, "Voice in ♮", 13, rev=True)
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
    return 50 + 860 * math.log(v / 72) / math.log(540 / 72)  # filas separadas para que quepan las claves


b = T(160, 26, "b flat", 15, italic=True) + smufl(NATURAL, 402, 22, 9, "natural") + T(440, 26, "sharpe", 15, italic=True)
b += L(300, 34, 300, 920, w=1.6)
for let, v in R26:
    y = y26(v)
    b += T(24, y + 4, let, 13, weight=600) + L(40, y, 560, y, w=1)
    b += T(520, y - 3, rnum[v], 11)
left = {162: "la", 180: "sol", 192: "fa", 216: "mi", 240: "re", 270: "ut"}
mids = {108: "la", 120: "sol", 135: "fa", 144: "mi", 162: "re", 180: "ut"}
right = {72: "la", 81: "sol", 90: "fa", 96: "mi", 108: "re", 120: "ut"}
for d, x in [(left, 222), (mids, 326), (right, 412)]:
    for v, sy in d.items():
        b += T(x, y26(v) - 3, sy, 12, italic=True)
for v, lab in [(384, "&amp;c. 405"), (432, "432"), (486, "480 or 486"), (540, "540")]:
    b += T(232, y26(v) - 3, lab, 11)
ROWS = [v for _, v in R26]


def gaps(v):
    i = ROWS.index(v)
    up = y26(v) - y26(ROWS[i - 1]) if i > 0 else None
    down = y26(ROWS[i + 1]) - y26(v) if i + 1 < len(ROWS) else None
    return up or down, down or up  # en los extremos, el mismo hueco que al otro lado


def glyph26(code, x, v, title):
    return smufl_fit(code, x, y26(v), *gaps(v), title)


CLEFS26 = [(G_CLEF, 120), (C_CLEF, 180), (F_CLEF, 270)]
H26 = min(max_height(c, *gaps(v)) for c, v in CLEFS26)  # todas las claves, de la misma altura
for x in (74, 360):  # claves: sol en G, do en C, fa en F (en las dos mitades)
    b += smufl_h(G_CLEF, x, y26(120), H26, "G clef") + smufl_h(C_CLEF, x, y26(180), H26, "C clef")
b += smufl_h(F_CLEF, 74, y26(270), H26, "F clef") + smufl_h(F_CLEF, 360, y26(270), H26, "F clef")
b += smufl_h(F_CLEF, 360, y26(540), H26, "F clef")
HA26 = min(max_height(c, *gaps(v)) for c in (FLAT, NATURAL) for v in (96, 192, 384))
for v in (96, 192, 384):
    b += smufl_h(FLAT, 150, y26(v), HA26, "flat") + smufl_h(NATURAL, 448, y26(v), HA26, "natural")
save(26, svg(580, 930, b), "block",
     "Los tres órdenes de la escala en tres octavas (72–540), con las claves de sol, do y fa, y las voces en b y en ♮.",
     "Tabla de líneas con letras de notas, números y sílabas")


# ---------------------------------------------------------------- Superius, Tenor, Contratenor, Bassus (p. 42)
CLEF_H = None  # altura común de las claves de las figs. 27 y 28 (se fija abajo)


def voice_staff(x0, title, lines, spaces, letters_side, clef=None, below=None):
    sp = 34
    top = 40
    w = 260
    b = T(x0 + w / 2, 18, title, 13, weight=600, extra=' letter-spacing="2"')
    for i, (let, num) in enumerate(lines):
        y = top + i * sp
        b += L(x0 + 24, y, x0 + w - 24, y, w=1.1)
        b += T(x0 + w * .5, y - 4, num, 12)
        lx = x0 + 10 if letters_side == "L" else x0 + w - 10
        b += T(lx, y + 4, let, 12, weight=600)
    for i, (let, num) in enumerate(spaces):
        y = top + i * sp + sp / 2
        b += T(x0 + w * .68, y + 5, num, 12)
        lx = x0 + 18 if letters_side == "L" else x0 + w - 18
        b += T(lx, y + 4, let, 12, weight=600)
    cx = x0 + (46 if letters_side == "L" else 32)
    line = {"G": 3, "C": 1, "Clow": 3, "F": 1}.get(clef)  # línea (desde arriba) que fija la clave
    code = {"G": G_CLEF, "C": C_CLEF, "Clow": C_CLEF, "F": F_CLEF}.get(clef)
    if code:
        b += smufl_h(code, cx, top + line * sp, CLEF_H, {"G": "G clef", "F": "F clef"}.get(clef, "C clef"))
    return b


CLEF_H = min(max_height(c, 34, 34) for c in (G_CLEF, C_CLEF, F_CLEF))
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
s28 += T(280 + 260 * .68, 40 + 34 * 4 + 22, "540", 12) + T(530, 40 + 34 * 4 + 22, "F", 12, weight=600)
save(28, svg(540, 215, s28), "block", "Contratenor y Bassus.", "Dos pentagramas con letras y números")


json.dump(META, open(os.path.join(OUT, "meta.json"), "w"), ensure_ascii=False, indent=1)
print(len(META), "figuras")
