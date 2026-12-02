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
