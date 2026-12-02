"""Figuras explicativas de las fichas de concepto (redibujos para entender, no copias del original).

Uso: python3 tools/figs_conceptos.py   → escribe conceptos/figuras/fig-<id>.svg
Los textos de las figuras van en inglés y en español: cada etiqueta lleva class="en" o class="es"
y la página muestra solo la del idioma activo. El revisor de solapamientos comprueba las dos
versiones por separado (revisar_figuras.py ve los dos juegos superpuestos, así que se generan
también fig-<id>.en.svg / fig-<id>.es.svg solo para la revisión, en /tmp).
"""
import math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "conceptos", "figuras")
ACC = "#9e1b24"
SANS = "Noto Sans, sans-serif"


def svg(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}" '
            f'font-family="{SANS}" font-stretch="75%" fill="none" stroke="currentColor" stroke-width="1.4" '
            f'stroke-linecap="round">{body}</svg>')


def T(x, y, s, size=13, anchor="middle", lang=None, fill="currentColor", weight=None, italic=False):
    cls = f' class="{lang}"' if lang else ""
    w = f' font-weight="{weight}"' if weight else ""
    it = ' font-style="italic"' if italic else ""
    return (f'<text{cls} x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" '
            f'stroke="none"{w}{it}>{s}</text>')


def TT(x, y, en, es, **k):
    return T(x, y, en, lang="en", **k) + T(x, y, es, lang="es", **k)


def L(x1, y1, x2, y2, **k):
    extra = "".join(f' {a.replace("_", "-")}="{v}"' for a, v in k.items())
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"{extra}/>'


def R(x, y, w, h, **k):
    extra = "".join(f' {a.replace("_", "-")}="{v}"' for a, v in k.items())
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"{extra}/>'


# ---------------------------------------------------------------- proporción aritmética / geométrica
def arith_geom():
    u = 62  # px por unidad
    x0 = 44
    b = ""
    b += TT(10, 22, "Arithmetical: 2 · 3 · 4", "Aritmética: 2 · 3 · 4", anchor="start", size=15, weight=600)
    b += TT(10, 202, "Geometrical: 2 · √8 · 4", "Geométrica: 2 · √8 · 4", anchor="start", size=15, weight=600)
    notes = ((("equal differences:", "diferencias iguales:"), ("the eye adverts", "la vista atiende"), ("one unit", "a una unidad")),
             (("unequal differences,", "diferencias desiguales,"), ("incommensurable", "inconmensurables"), ("with the unit", "con la unidad")))
    for row, (vals, y) in enumerate((((2, 3, 4), 40), ((2, math.sqrt(8), 4), 220))):
        for i in range(5):
            b += L(x0 + i * u, y - 6, x0 + i * u, y + 3 * 28 - 8, stroke_dasharray="2 4", stroke_width=0.8, opacity=".45")
        for j, v in enumerate(vals):
            yy = y + j * 28
            b += R(x0, yy, v * u, 14, fill="currentColor", stroke="none", opacity=".18")
            b += L(x0, yy + 7, x0 + v * u, yy + 7, stroke_width=2)
            b += L(x0, yy, x0, yy + 14)
            b += L(x0 + v * u, yy, x0 + v * u, yy + 14)
            lab = {2: "2", 3: "3", 4: "4"}.get(v, "√8")
            b += T(x0 - 12, yy + 12, lab, size=15, anchor="end")
        d1, d2 = vals[1] - vals[0], vals[2] - vals[1]
        yd = y + 3 * 28 + 4
        for k, (a, d) in enumerate(((vals[0], d1), (vals[1], d2))):
            xa, xb = x0 + a * u, x0 + (a + d) * u
            b += L(xa, yd, xb, yd, stroke=ACC, stroke_width=2.2)
            b += L(xa, yd - 5, xa, yd + 5, stroke=ACC)
            b += L(xb, yd - 5, xb, yd + 5, stroke=ACC)
            if row == 0:
                b += T((xa + xb) / 2, yd + 22, "1", size=15, fill=ACC)
        if row == 1:
            b += TT(x0 + 2 * u, yd + 22, "√8 − 2 ≈ 0.83", "√8 − 2 ≈ 0,83", size=14, fill=ACC, anchor="start")
            b += TT(x0 + 4 * u, yd + 42, "4 − √8 ≈ 1.17", "4 − √8 ≈ 1,17", size=14, fill=ACC, anchor="end")
        for k, (en, es) in enumerate(notes[row]):
            b += TT(x0 + 4 * u + 20, y + 26 + k * 19, en, es, anchor="start", size=14)
    return svg(520, 370, b, "Arithmetical and geometrical proportion")


# ---------------------------------------------------------------- tiempo: 1 contra 2, 3, 4, 5
def time_parts():
    u = 250
    x0 = 92
    b = ""
    rows = [(1, "1", None), (2, "2 : 1", "double"), (3, "3 : 1", "triple"), (4, "4 = 2 × 2", "mult"), (5, "5 : 1", "bad")]
    y = 14
    ys = {}
    for n, lab, kind in rows:
        bad = kind == "bad"
        ys[kind] = y
        b += T(x0 - 12, y + 16, lab, anchor="end", size=15, fill=(ACC if bad else "currentColor"))
        for i in range(n):
            xa = x0 + i * u / n
            b += R(xa + 1.5, y, u / n - 3, 22, fill=("none" if bad else "currentColor"), opacity=("1" if bad else ".22"),
                   stroke=(ACC if bad else "currentColor"), stroke_width=1.2, **({"stroke_dasharray": "4 3"} if bad else {}))
        if kind == "mult":
            for k in range(2):
                xa = x0 + k * u / 2
                b += f'<path d="M{xa + 4:.1f} {y + 28} v6 h{u / 2 - 8:.1f} v-6" stroke-width="1.2"/>'
        y += 50 if kind == "mult" else 38
    xs = x0 + u + 16
    b += TT(xs, ys["double"] + 12, "allowed: parts", "admitidas: partes", anchor="start", size=14)
    b += TT(xs, ys["double"] + 31, "equal, double", "iguales, dobles", anchor="start", size=14)
    b += TT(xs, ys["double"] + 50, "or triple", "o triples", anchor="start", size=14)
    b += TT(xs, ys["mult"] + 10, "only a double,", "solo un doble", anchor="start", size=14)
    b += TT(xs, ys["mult"] + 28, "doubled", "multiplicado", anchor="start", size=14)
    b += TT(xs, ys["bad"] + 8, "too unequal", "demasiado desigual", anchor="start", size=14, fill=ACC)
    b += TT(xs, ys["bad"] + 26, "for the ear", "para el oído", anchor="start", size=14, fill=ACC)
    return svg(520, y + 14, b, "Proportions of time")


# ---------------------------------------------------------------- agrupación de miembros (8)
def grouping():
    n = 8
    w = 52
    x0 = 82
    yb = 196
    b = ""
    for i in range(n):
        x = x0 + i * w
        b += R(x + 3, yb, w - 6, 24, fill="currentColor", stroke="none", opacity=".18")
        b += T(x + w / 2, yb + 17, str(i + 1), size=15)
    levels = [(2, 160), (4, 116), (8, 72)]
    for size, y in levels:
        for k in range(n // size):
            xa = x0 + k * size * w + 6
            xb = x0 + (k + 1) * size * w - 6
            b += f'<path d="M{xa:.1f} {y + 20} V{y} H{xb:.1f} V{y + 20}" stroke-width="1.4"/>'
        b += T(x0 - 14, y + 16, f"{size} → 1", size=14, anchor="end")
    b += TT(x0 - 14, yb + 17, "members", "miembros", anchor="end", size=13)
    b += f'<path d="M{x0 + 6} 44 V28 H{x0 + n * w - 6} V44" stroke="{ACC}" stroke-width="2"/>'
    b += TT(x0 + n * w / 2, 18, "the whole tune, conceived as one thing", "toda la pieza, concebida como una sola cosa", size=14, fill=ACC)
    b += TT(10, 248, "Each level joins two equal parts:", "Cada nivel une dos partes iguales:", anchor="start", size=14)
    b += TT(10, 267, "every division proceeds from the double proportion.", "toda división procede de la proporción doble.", anchor="start", size=14)
    return svg(512, 278, b, "Grouping of the members of a tune")


# ---------------------------------------------------------------- compás binario y ternario
def meters():
    b = ""
    x0 = 10
    u = 500
    for row, (n, en, es, en2, es2) in enumerate((
            (2, "Duple (quadrate)", "Binario (cuadrado)", "2 members to attend to: slower, duller",
             "2 miembros que atender: más lento y apagado"),
            (3, "Triple (tertiate)", "Ternario", "3 members to attend to: livelier",
             "3 miembros que atender: más vivo"))):
        y = 22 + row * 112
        b += TT(x0, y, en, es, anchor="start", size=15, weight=600)
        for bar in range(2):
            xb = x0 + bar * u / 2
            for i in range(n):
                x = xb + i * (u / 2) / n
                h = 40 if i == 0 else 20
                b += L(x + 10, y + 58, x + 10, y + 58 - h, stroke=(ACC if i == 0 else "currentColor"),
                       stroke_width=(3 if i == 0 else 1.6))
            b += L(xb + 4, y + 62, xb + u / 2 - 4, y + 62, stroke_width=1)
        b += TT(x0, y + 82, en2, es2, anchor="start", size=14)
    b += TT(x0, 238, "Taller crimson stroke: the beginning of each measure,", "Trazo carmín más alto: comienzo de cada compás,", anchor="start", size=14, fill=ACC)
    b += TT(x0, 257, "sounded more strongly (ch-3-p5).", "emitido con más fuerza (ch-3-p5).", anchor="start", size=14, fill=ACC)
    return svg(520, 268, b, "Duple and triple measure")


# ---------------------------------------------------------------- consonancia, grado, disonancia
def three_manners(hi=None):
    """Tres maneras de comparar dos sonidos (cap. IV). hi = 0, 1 o 2 resalta una."""
    b = ""
    pw, ph = 160, 120
    titles = [(("Consonance",), ("Consonancia",)), (("Degree",), ("Grado",)), (("Dissonance", "in relation"), ("Disonancia", "en relación"))]
    subs = [(("together, from", "divers bodies"), ("a la vez, de", "cuerpos distintos")),
            (("successively,", "from one voice"), ("sucesivos, de", "una misma voz")),
            (("successively, from", "divers voices"), ("sucesivos, de", "voces distintas"))]
    top = 46
    for k in range(3):
        x0 = 2 + k * (pw + 18)
        on = hi is None or hi == k
        col = ACC if (hi == k) else "currentColor"
        g = f'<g opacity="{"1" if on else ".38"}">'
        g += R(x0, top, pw, ph, rx=6, stroke_width=1, opacity=".5")
        g += L(x0 + 16, top + ph - 24, x0 + pw - 12, top + ph - 24, stroke_width=0.8)
        g += TT(x0 + pw - 12, top + ph - 8, "time →", "tiempo →", anchor="end", size=12)
        cx = x0 + pw / 2
        if k == 0:
            pts = [(cx, top + 24, "a"), (cx, top + 64, "b")]
            g += L(cx, top + 30, cx, top + 58, stroke=col, stroke_width=2.4)
        elif k == 1:
            pts = [(cx - 32, top + 58, "a"), (cx + 32, top + 34, "a")]
            g += L(cx - 26, top + 56, cx + 26, top + 36, stroke=col, stroke_width=2.4)
        else:
            pts = [(cx - 32, top + 30, "a"), (cx + 32, top + 60, "b")]
            g += L(cx - 26, top + 33, cx + 26, top + 57, stroke=col, stroke_width=2.4, stroke_dasharray="5 4")
        for (x, y, v) in pts:
            if v == "a":
                g += f'<circle cx="{x}" cy="{y}" r="6" fill="currentColor" stroke="none"/>'
            else:
                g += f'<rect x="{x - 6}" y="{y - 6}" width="12" height="12" fill="currentColor" stroke="none"/>'
        ten, tes = titles[k]
        if len(ten) == 1:
            g += TT(cx, 36, ten[0], tes[0], size=15, weight=600, fill=col)
        else:
            g += TT(cx, 17, ten[0], tes[0], size=15, weight=600, fill=col)
            g += TT(cx, 36, ten[1], tes[1], size=15, weight=600, fill=col)
        for j in range(2):
            g += TT(cx, top + ph + 20 + j * 17, subs[k][0][j], subs[k][1][j], size=13)
        g += "</g>"
        b += g
    yl = top + ph + 66
    b += f'<circle cx="10" cy="{yl - 4}" r="5" fill="currentColor" stroke="none"/>'
    b += TT(22, yl, "one voice or body", "una voz o cuerpo", anchor="start", size=13)
    b += f'<rect x="200" y="{yl - 9}" width="10" height="10" fill="currentColor" stroke="none"/>'
    b += TT(218, yl, "another voice or body", "otra voz o cuerpo", anchor="start", size=13)
    b += TT(4, yl + 22, "Least diversity tolerated: consonance; most: degree.", "Menos diversidad tolerada: consonancia; más: grado.",
            anchor="start", size=13)
    return svg(520, yl + 32, b, "Three ways of comparing two sounds")


# ---------------------------------------------------------------- dificultad de percepción
def ease():
    b = ""
    x0, x1, y = 6, 514, 64
    third = (x1 - x0) / 3
    b += R(x0, y, third, 24, fill="currentColor", stroke="none", opacity=".12")
    b += R(x0 + third, y, third, 24, fill=ACC, stroke="none", opacity=".22")
    b += R(x0 + 2 * third, y, third, 24, fill="currentColor", stroke="none", opacity=".12")
    b += L(x0, y + 38, x1, y + 38, stroke_width=1)
    b += f'<path d="M{x1 - 8} {y + 33} L{x1} {y + 38} L{x1 - 8} {y + 43}" stroke-width="1"/>'
    b += TT(x0, y + 58, "easier to perceive", "más fácil de percibir", anchor="start", size=13)
    b += TT(x1, y + 58, "harder to perceive", "más difícil de percibir", anchor="end", size=13)
    c = [x0 + third / 2, x0 + 1.5 * third, x0 + 2.5 * third]
    cols = ["currentColor", ACC, "currentColor"]
    tx = [(("too easy", "demasiado fácil"), ("desire not", "el deseo"), ("fulfilled", "no se colma")),
          (("most grateful", "lo más grato"), ("neither too easy", "ni muy fácil"), ("nor too hard", "ni muy difícil")),
          (("too hard", "demasiado difícil"), ("the sense", "el sentido"), ("is tired", "se cansa"))]
    for k in range(3):
        b += TT(c[k], 16, *tx[k][0], size=15, weight=600, fill=cols[k])
        b += TT(c[k], 34, *tx[k][1], size=13, fill=cols[k])
        b += TT(c[k], 50, *tx[k][2], size=13, fill=cols[k])
    return svg(520, 132, b, "Ease of perception and pleasure")


# ---------------------------------------------------------------- bisección sucesiva de la cuerda (cap. V–VI)
def bisection():
    b = ""
    x0, w = 20, 480
    y = 46
    # cuerda AB y puntos
    pts = {"A": 0, "F": 9 / 32, "E": 3 / 8, "D": 1 / 2 + 0, "C": 1 / 2, "B": 1}
    # posiciones (fracción de AB medida desde A): C=1/2, D=3/4, E=5/8, F=9/16
    pos = {"A": 0, "C": 1 / 2, "E": 5 / 8, "F": 9 / 16, "D": 3 / 4, "B": 1}
    b += L(x0, y, x0 + w, y, stroke_width=2.4)
    for k, f in pos.items():
        x = x0 + f * w
        hi = k in ("A", "B")
        b += L(x, y - (10 if hi else 8), x, y + (10 if hi else 8), stroke=(ACC if k in "CDEF" else "currentColor"), stroke_width=1.6)
        b += T(x, y - 16, k, size=15, weight=600, fill=(ACC if k in "CDEF" else "currentColor"))
    labs = [("C", "halves AB", "parte AB"), ("D", "halves CB", "parte CB"), ("E", "halves CD", "parte CD"), ("F", "halves CE", "parte CE")]
    # segmentos desde A hasta cada punto (longitud de cuerda que suena)
    rows = [("AB", 1, "grave term", "término grave", None),
            ("AD", 3 / 4, "fifth above AC… fourth below AB", "", None),
            ]
    yy = y + 40
    seg = [("AC", 1 / 2, "8ve above AB", "8.ª sobre AB"),
           ("AE", 5 / 8, "major third below AC", "tercera mayor bajo AC"),
           ("AD", 3 / 4, "fifth below AC · fourth above AB", "quinta bajo AC · cuarta sobre AB"),
           ("AB", 1, "the whole string", "la cuerda entera")]
    for name, f, en, es in seg:
        b += L(x0, yy, x0 + f * w * .9, yy, stroke_width=6, stroke_opacity=".25")
        b += T(x0 + f * w * .9 + 8, yy + 5, name, size=14, anchor="start", weight=600)
        yy += 22
    yy += 6
    for name, f, en, es in seg:
        pass
    # tabla de intervalos
    tab = [("AC : AB = 1 : 2", "octave", "octava"),
           ("AC : AD = 2 : 3", "fifth (per se)", "quinta (per se)"),
           ("AD : AB = 3 : 4", "fourth (per accidens)", "cuarta (per accidens)"),
           ("AC : AE = 4 : 5", "major third (per se)", "tercera mayor (per se)"),
           ("AE : AD = 5 : 6", "minor third (per accidens)", "tercera menor (per accidens)")]
    for r, (ratio, en, es) in enumerate(tab):
        b += T(x0, yy + 14 + r * 20, ratio, size=14, anchor="start")
        b += TT(x0 + 170, yy + 14 + r * 20, en, es, size=14, anchor="start", fill=(ACC if "per se" in en else "currentColor"))
    yy += 14 + len(tab) * 20
    b += TT(x0, yy + 8, "C halves AB; D halves CB; E halves CD; F (CE) gives only degrees.",
            "C parte AB; D parte CB; E parte CD; F (CE) da solo grados.", size=13, anchor="start")
    return svg(520, yy + 18, b, "Successive bisection of the string")


# ---------------------------------------------------------------- la octava como círculo (escala logarítmica)
def pitch_circle():
    cx, cy, r = 260, 200, 120
    b = f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke-width="1.6"/>'
    ivs = [(1, "unison · 8ve", "unísono · 8.ª", 1, 1),
           (6 / 5, "minor third 6:5", "3.ª menor 6:5", 0, 0),
           (5 / 4, "major third 5:4", "3.ª mayor 5:4", 0, 0),
           (4 / 3, "fourth 4:3", "4.ª 4:3", 0, 0),
           (3 / 2, "fifth 3:2", "5.ª 3:2", 1, 0),
           (8 / 5, "minor sixth 8:5", "6.ª menor 8:5", 0, 0),
           (5 / 3, "major sixth 5:3", "6.ª mayor 5:3", 0, 0)]
    for ratio, en, es, strong, top in ivs:
        a = 2 * math.pi * math.log2(ratio)
        sx, sy = math.sin(a), -math.cos(a)
        col = ACC if strong else "currentColor"
        b += L(cx, cy, cx + r * sx, cy + r * sy, stroke=col, stroke_width=(2.2 if strong else 1), opacity=("1" if strong else ".6"))
        b += f'<circle cx="{cx + r * sx:.1f}" cy="{cy + r * sy:.1f}" r="4" fill="{col}" stroke="none"/>'
        lr = r + 14
        lx, ly = cx + lr * sx, cy + lr * sy + 5
        anchor = "middle" if abs(sx) < .25 else ("start" if sx > 0 else "end")
        if top:
            ly -= 6
        b += TT(lx, ly, en, es, size=13, anchor=anchor, fill=col)
    # arco de la quinta
    a5 = 2 * math.pi * math.log2(1.5)
    rr = 70
    b += (f'<path d="M{cx} {cy - rr} A{rr} {rr} 0 1 1 {cx + rr * math.sin(a5):.1f} {cy - rr * math.cos(a5):.1f}" '
          f'stroke="{ACC}" stroke-width="2" fill="none"/>')
    b += TT(cx, cy + 58, "fifth", "quinta", size=13, fill=ACC)
    b += TT(cx - 40, cy - 30, "fourth", "cuarta", size=13, anchor="end")
    b += TT(260, 372, "Equal ratios take equal angles: the whole circle is one octave (2 : 1).",
            "Razones iguales ocupan ángulos iguales: el círculo entero es una octava (2 : 1).", size=13)
    return svg(520, 384, b, "The octave as a circle")


# ---------------------------------------------------------------- coincidencia de golpes (cap. IX)
def coincidence():
    b = ""
    x0, u = 110, 38  # 1 unidad de tiempo
    rows = [(1, "AB", "AB"), (5, "CD", "CD"), (None, "", ""), (2, "Cf", "Cf"), (5, "CD", "CD")]
    y = 30
    b += TT(10, 18, "Sound AB against CD (1 : 5)", "Sonido AB contra CD (1 : 5)", anchor="start", size=15, weight=600)
    ys = []
    for per, en, es in rows:
        if per is None:
            y += 34
            b += TT(10, y, "Sound Cf against CD (2 : 5)", "Sonido Cf contra CD (2 : 5)", anchor="start", size=15, weight=600)
            y += 12
            continue
        b += T(x0 - 14, y + 16, en, size=14, anchor="end")
        b += L(x0, y + 22, x0 + 10 * u, y + 22, stroke_width=.8, opacity=".5")
        for k in range(0, 11, per):
            x = x0 + k * u
            hit = k % 5 == 0 and (per != 5) and k > 0 and (per == 1 or k % 10 == 0)
            b += L(x, y + 22, x, y + (2 if per == 5 else 8), stroke=("currentColor"), stroke_width=(2.4 if per == 5 else 1.6))
        ys.append(y)
        y += 34
    # marcas de coincidencia
    for x in (5, 10):
        b += f'<circle cx="{x0 + x * u}" cy="{ys[1] - 6}" r="6" stroke="{ACC}" stroke-width="2"/>'
    b += f'<circle cx="{x0 + 10 * u}" cy="{ys[3] - 6}" r="6" stroke="{ACC}" stroke-width="2"/>'
    b += TT(x0 + 5 * u, ys[1] + 44, "meets at every stroke of CD", "coincide en cada golpe de CD", size=13, fill=ACC)
    b += TT(x0 + 10 * u, ys[3] + 44, "meets only after the 2nd stroke", "coincide solo tras el 2.º golpe", size=13, fill=ACC, anchor="end")
    return svg(520, ys[3] + 56, b, "Coincidence of strokes")


# ---------------------------------------------------------------- la cuarta, sombra de la quinta (cap. VIII)
def fourth_shadow():
    b = ""
    x = 150
    # eje de altura vertical: posición = log2
    def Y(r):
        return 250 - 200 * math.log2(r)
    notes = [(1, "AC (6)", "AC (6)", "lower term", "término grave"),
             (1.5, "DB (4)", "DB (4)", "fifth above", "quinta superior"),
             (2, "EF (3)", "EF (3)", "resonance of AC, 8ve higher", "resonancia de AC, 8.ª arriba")]
    b += L(x, Y(2) - 20, x, Y(1) + 20, stroke_width=.8, opacity=".5")
    b += TT(x, Y(2) - 30, "↑ acute", "↑ agudo", size=12)
    for r, en, es, d_en, d_es in notes:
        y = Y(r)
        dash = {"stroke_dasharray": "4 3"} if r == 2 else {}
        b += L(x - 40, y, x + 40, y, stroke_width=2.4, **dash)
        b += T(x - 50, y + 5, en, size=14, anchor="end", weight=600)
        b += TT(x + 50, y + 5, d_en, d_es, size=13, anchor="start")
    # corchetes a la derecha
    def br(r1, r2, xx, en, es, col):
        y1, y2 = Y(r1), Y(r2)
        s = f'<path d="M{xx} {y1} h8 V{y2} h-8" stroke="{col}" stroke-width="1.6"/>'
        s += TT(xx + 14, (y1 + y2) / 2 + 5, en, es, size=13, anchor="start", fill=col)
        return s
    b += br(1, 1.5, 400, "fifth", "quinta", "currentColor")
    b += br(1.5, 2, 400, "fourth: “shadow”", "cuarta: «sombra»", ACC)
    b += TT(10, 290, "Every fifth carries an acuter fourth, formed with",
            "Toda quinta lleva una cuarta más aguda, formada con", size=13, anchor="start")
    b += TT(10, 308, "the octave resonance of its lower term.",
            "la resonancia a la 8.ª de su término grave.", size=13, anchor="start")
    return svg(560, 318, b, "The fourth as the shadow of the fifth")


# ---------------------------------------------------------------- escala diatónica y cisma (cap. X)
SC = [("F", 540), ("G", 480), ("A", 432), ("b", 405), ("C", 360), ("D", 324), ("E", 288), ("F", 270)]


def _sx(L0, x0, w):
    return x0 + w * math.log2(540 / L0)


def scale(hi_schism=False):
    b = ""
    x0, w, y = 20, 470, 70
    b += L(x0, y, x0 + w, y, stroke_width=1.2)
    for i, (n, Lg) in enumerate(SC):
        x = _sx(Lg, x0, w)
        b += L(x, y - 8, x, y + 8, stroke_width=1.6)
        b += T(x, y - 16, n, size=15, weight=600)
        b += T(x, y + 26, str(Lg), size=12)
        if i:
            px = _sx(SC[i - 1][1], x0, w)
            r = SC[i - 1][1] / Lg
            lab = {9 / 8: "T", 10 / 9: "t", 16 / 15: "S"}[min((9 / 8, 10 / 9, 16 / 15), key=lambda q: abs(q - r))]
            b += T((px + x) / 2, y + 46, lab, size=14, weight=600, fill=(ACC if lab == "S" else "currentColor"))
    # G movible
    xg = _sx(486, x0, w)
    col = ACC if hi_schism else "currentColor"
    b += L(xg, y - 4, xg, y + 4, stroke=col, stroke_width=2)
    b += f'<path d="M{xg:.1f} {y - 34} L{_sx(480, x0, w):.1f} {y - 34}" stroke="{col}" stroke-width="2"/>'
    b += TT(xg - 4, y - 40, "G 486 / 480", "G 486 / 480", size=12, fill=col, anchor="end")
    b += TT(x0, y + 82, "T major tone 9 : 8 · t minor tone 10 : 9 · S major semitone 16 : 15",
            "T tono mayor 9 : 8 · t tono menor 10 : 9 · S semitono mayor 16 : 15", size=13, anchor="start")
    b += TT(x0, y + 102, "Octave = 3 T + 2 t + 2 S. Numbers are string lengths (F = 540).",
            "Octava = 3 T + 2 t + 2 S. Los números son longitudes de cuerda (F = 540).", size=13, anchor="start")
    b += TT(x0, y + 122, "480 : 486 = 80 : 81, the “Schism” (today: syntonic comma).",
            "480 : 486 = 80 : 81, el «cisma» (hoy: coma sintónica).", size=13, anchor="start", fill=col)
    return svg(520, y + 132, b, "Descartes's diatonic order of tones")


# ---------------------------------------------------------------- hexacordos (cap. X)
def hexachords():
    b = ""
    x0, w = 120, 380
    syl = ["ut", "re", "mi", "fa", "sol", "la"]
    rows = [("b soft (on F)", "b blando (en F)", [("F", 540), ("G", 486), ("A", 432), ("b", 405), ("C", 360), ("D", 324)]),
            ("Natural (on C)", "Natural (en C)", [("C", 360), ("D", 324), ("E", 288), ("F", 270), ("G", 240), ("A", 216)]),
            ("♮ hard (on G)", "♮ duro (en G)", [("G", 480), ("A", 432), ("♮", 384), ("C", 360), ("D", 320), ("E", 288)])]
    span = math.log2(540 / 216)
    y = 30
    for en, es, notes in rows:
        b += TT(x0 - 14, y + 20, en, es, size=13, anchor="end", weight=600)
        b += L(x0, y + 14, x0 + w, y + 14, stroke_width=.6, opacity=".4")
        for i, (n, Lg) in enumerate(notes):
            x = x0 + w * math.log2(540 / Lg) / span
            mf = i in (2, 3)
            b += f'<circle cx="{x:.1f}" cy="{y + 14}" r="5" fill="{ACC if mf else "currentColor"}" stroke="none"/>'
            b += T(x, y + 2, n, size=13, weight=600)
            b += T(x, y + 34, syl[i], size=13, fill=(ACC if mf else "currentColor"))
        y += 62
    b += TT(10, y + 6, "Each hexachord: t T S T t (ut–re minor tone, mi–fa semitone).",
            "Cada hexacordo: t T S T t (ut–re tono menor, mi–fa semitono).", size=13, anchor="start")
    b += TT(10, y + 25, "The three orders stand a fifth apart; G and D change by a schism.",
            "Los tres órdenes distan una quinta; G y D cambian un cisma.", size=13, anchor="start")
    return svg(520, y + 34, b, "The three hexachords")


# ---------------------------------------------------------------- movimiento paralelo y contrario (cap. XII)
def motions():
    b = ""
    pw = 240
    def panel(x0, title_en, title_es, up, low, labels, bad):
        s = TT(x0 + pw / 2, 20, title_en, title_es, size=15, weight=600, fill=(ACC if bad else "currentColor"))
        s += R(x0, 30, pw, 150, rx=6, stroke_width=1, opacity=".5")
        def Y(p):
            return 165 - p * 10
        xs = [x0 + 50, x0 + 120, x0 + 190]
        for seq, shape in ((up, "c"), (low, "s")):
            pts = [(xs[i], Y(p)) for i, p in enumerate(seq)]
            s += '<polyline points="' + " ".join(f"{x:.0f},{y:.0f}" for x, y in pts) + '" stroke-width="1.6" fill="none"/>'
            for x, y in pts:
                if shape == "c":
                    s += f'<circle cx="{x}" cy="{y:.0f}" r="6" fill="currentColor" stroke="none"/>'
                else:
                    s += f'<rect x="{x - 6}" y="{y - 6:.0f}" width="12" height="12" fill="currentColor" stroke="none"/>'
        for i, lab in enumerate(labels):
            yy = (Y(up[i]) + Y(low[i])) / 2 + 5
            s += T(xs[i] + 16, yy, lab, size=13, anchor="start", fill=(ACC if bad else "currentColor"))
        return s
    b += panel(10, "Parallel fifths: avoided", "Quintas paralelas: se evitan", [6, 7, 8], [2, 3, 4], ["5", "5", "5"], True)
    b += panel(270, "Contrary motion", "Movimiento contrario", [5, 7, 8], [1, 0, -1], ["5", "8", "10"], False)
    b += TT(10, 204, "Numbers: interval between the voices (in steps of the scale).",
            "Números: intervalo entre las voces (en grados de la escala).", size=13, anchor="start")
    return svg(520, 214, b, "Parallel and contrary motion")


# ---------------------------------------------------------------- síncopa (cap. XII)
def suspension():
    b = ""
    x0, u = 90, 110
    def Y(p):
        return 140 - p * 14
    b += TT(10, 18, "Syncopa: a note held while the other part moves", "Síncopa: una nota sostenida mientras la otra parte se mueve",
            size=14, anchor="start", weight=600)
    up = [(0, 2, 6, "B"), (2, 3, 5, "D")]
    low = [(0, 1, 1, "A"), (1, 3, 0, "C")]
    for (a, z, p, n) in up:
        b += R(x0 + a * u + 2, Y(p) - 6, (z - a) * u - 4, 12, fill="currentColor", stroke="none", opacity=".85")
        b += T(x0 + a * u + 6, Y(p) - 12, n, size=13, anchor="start", weight=600)
    for (a, z, p, n) in low:
        b += R(x0 + a * u + 2, Y(p) - 6, (z - a) * u - 4, 12, fill="currentColor", stroke="none", opacity=".45")
        b += T(x0 + a * u + 6, Y(p) + 24, n, size=13, anchor="start", weight=600)
    b += TT(x0 - 14, Y(6) + 5, "upper", "superior", size=12, anchor="end")
    b += TT(x0 - 14, Y(0) + 5, "lower", "inferior", size=12, anchor="end")
    for t, n, dis in ((0.5, "6", False), (1.5, "7", True), (2.5, "6", False)):
        b += T(x0 + t * u, 192, n, size=15, weight=600, fill=(ACC if dis else "currentColor"))
    b += TT(x0 + 1.5 * u, 210, "dissonance", "disonancia", size=12, fill=ACC)
    b += TT(x0 - 14, 192, "interval", "intervalo", size=12, anchor="end")
    b += TT(10, 236, "B was consonant with A; the end of B sounds against the beginning of C.",
            "B era consonante con A; el final de B suena contra el comienzo de C.", size=12, anchor="start")
    b += TT(10, 254, "The ear still remembers A, and D satisfies the expectation.",
            "El oído aún recuerda A, y D satisface la espera.", size=12, anchor="start")
    return svg(520, 264, b, "Suspension")


FIGS = {
    "arith-geom": arith_geom,
    "time-parts": time_parts,
    "grouping": grouping,
    "meters": meters,
    "three-manners": lambda: three_manners(None),
    "three-manners-consonance": lambda: three_manners(0),
    "three-manners-degree": lambda: three_manners(1),
    "three-manners-dissonance": lambda: three_manners(2),
    "ease": ease,
    "bisection": bisection,
    "pitch-circle": pitch_circle,
    "coincidence": coincidence,
    "fourth-shadow": fourth_shadow,
    "scale": lambda: scale(False),
    "scale-schism": lambda: scale(True),
    "hexachords": hexachords,
    "motions": motions,
    "suspension": suspension,
}

if __name__ == "__main__":
    import re
    os.makedirs(OUT, exist_ok=True)
    chk = "/tmp/figs_conceptos_check"
    os.makedirs(chk, exist_ok=True)
    for name, fn in FIGS.items():
        s = fn()
        open(os.path.join(OUT, f"fig-{name}.svg"), "w").write(s)
        for lg, other in (("en", "es"), ("es", "en")):
            one = re.sub(rf'<text class="{other}"[^>]*>.*?</text>', "", s)
            open(os.path.join(chk, f"fig-{name}.{lg}.svg"), "w").write(one)
    print("ok", len(FIGS), "->", OUT, "| revisión:", chk)
