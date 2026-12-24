"""Figuras del Traité de l'harmonie (Paris, 1722), libro I, redibujadas en SVG.

Cada figura se dibuja leyendo el facsímil (Internet Archive, traitdelharmonie00rame).
Las cuerdas divididas se calculan con los números que da el propio libro: el punto n
de la cuerda está a 1/n de su extremo (la parte que suena es 1/n de la cuerda entera).
Uso: python3 tools/figs_rameau.py <carpeta_salida>
"""
import json, os, re, sys

FONT = "Noto Serif, Noto Music, serif"
OUT = sys.argv[1] if len(sys.argv) > 1 else "svg"
os.makedirs(OUT, exist_ok=True)
META = {}


def svg(w, h, body, cls="fig", label=""):
    return (f'<svg class="{cls}" viewBox="0 0 {w:g} {h:g}" role="img" aria-label="{label}" '
            f'xmlns="http://www.w3.org/2000/svg" font-family="{FONT}" fill="none" stroke="currentColor" '
            f'stroke-width="1.3" stroke-linecap="round">{body}</svg>')


def T(x, y, s, size=13, anchor="middle", italic=False, rot=None, weight=None, cls=None, sc=False):
    st = ' font-style="italic"' if italic else ''
    wt = f' font-weight="{weight}"' if weight else ''
    r = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ''
    c = f' class="{cls}"' if cls else ''
    v = ' font-variant="small-caps"' if sc else ''
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="currentColor" '
            f'stroke="none"{st}{wt}{r}{c}{v}>{s}</text>')


def L(x1, y1, x2, y2, w=None, dash=None):
    sw = f' stroke-width="{w}"' if w else ''
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"{sw}{d}/>'


def P(d, w=None, fill=None):
    sw = f' stroke-width="{w}"' if w else ''
    f = f' fill="{fill}"' if fill else ''
    return f'<path d="{d}"{sw}{f}/>'


def save(n, s, alt=""):
    open(os.path.join(OUT, f"fig-{n}.svg"), "w").write(s)
    META[str(n)] = {"mode": "block", "alt": alt}


_SMUFL = {}


def smufl(code, x, y, space):
    if code not in _SMUFL:
        import verovio
        d = os.path.join(os.path.dirname(verovio.__file__), "data", "Leipzig", f"{code}.xml")
        _SMUFL[code] = re.search(r' d="([^"]+)"', open(d).read()).group(1)
    k = space / 250
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.4f} {k:.4f})" stroke="none" fill="currentColor">'
            f'<path transform="scale(1,-1)" d="{_SMUFL[code]}"/></g>')


C_CLEF, F_CLEF = "E05C", "E062"
EXTENT = {C_CLEF: (502, 502), F_CLEF: (251, 581)}


def smufl_fit(code, x, y, up, down, room=.42):
    """Clave con su origen en su línea, que no se acerca a la línea vecina más que a la suya."""
    a, b = EXTENT[code]
    k = min(.06, room * up / a, room * down / b)
    return smufl(code, x, y, k * 250)


# ------------------------------------------------------------------ cuerdas
def bridge(x, y):
    """Chevalet: el «⊥» que marca cada división de la cuerda en el grabado."""
    return L(x, y - 6, x, y) + L(x - 3, y - 1.5, x + 3, y - 1.5, w=1.6)


def brace_h(x0, x1, y, depth, up=True, r=6):
    """Corchete horizontal redondeado (de x0 a x1) que sale de la cuerda hacia arriba o abajo."""
    s = -1 if up else 1
    yb = y + s * depth
    return P(f"M{x0:.1f} {y + s * 4:.1f} V{yb - s * r:.1f} Q{x0:.1f} {yb:.1f} {x0 + r:.1f} {yb:.1f} "
             f"H{x1 - r:.1f} Q{x1:.1f} {yb:.1f} {x1:.1f} {yb - s * r:.1f} V{y + s * 4:.1f}")


def brace_v(x, y0, y1, width, r=6):
    """Corchete vertical que agrupa dos cuerdas (de y0 a y1), abierto hacia la izquierda."""
    xb = x + width
    return P(f"M{x:.1f} {y0:.1f} H{xb - r:.1f} Q{xb:.1f} {y0:.1f} {xb:.1f} {y0 + r:.1f} "
             f"V{y1 - r:.1f} Q{xb:.1f} {y1:.1f} {xb - r:.1f} {y1:.1f} H{x:.1f}")


def curly(x, y0, y1, open_right=True, w=7):
    """Llave «{» (o «}») vertical de y0 a y1."""
    s = 1 if open_right else -1
    m = (y0 + y1) / 2
    return P(f"M{x + s * w:.1f} {y0:.1f} Q{x:.1f} {y0:.1f} {x:.1f} {y0 + w:.1f} V{m - w:.1f} "
             f"Q{x:.1f} {m:.1f} {x - s * w:.1f} {m:.1f} Q{x:.1f} {m:.1f} {x:.1f} {m + w:.1f} "
             f"V{y1 - w:.1f} Q{x:.1f} {y1:.1f} {x + s * w:.1f} {y1:.1f}", w=1.2)


# Fig. 1 — la línea AB de Descartes, en la forma corregida del Suplemento (p. 3, l. 9 desde abajo)
def fig1():
    x0, x1, y = 14, 124, 28
    k = x1 - x0
    b = L(x0, y, x1, y, w=1.8)
    for f, l in ((1 / 3, "D"), (1 / 2, "C"), (2 / 3, "E")):
        b += bridge(x0 + f * k, y) + T(x0 + f * k, y - 11, l, 16, italic=True)
    b += T(x0 - 3, y + 5, "A", 16, "end", italic=True) + T(x1 + 4, y + 5, "B", 16, "start", italic=True)
    b = f'<g transform="translate(6 0)">{b}</g>'
    return svg(150, 40, b, cls="inl", label="Línea AB con los puntos D, C, E").replace(
        '<svg class="inl"', '<svg class="inl" style="width:6.6em;height:1.76em"', 1)


save(1, fig1(), "La ligne AB divisée en D (1/3), C (1/2) et E (2/3)")
META["1"]["mode"] = "inline"


# Fig. 2 — las siete cuerdas, con el nombre de las notas en un pentagrama vertical de once líneas
def fig2():
    W, H = 640, 410
    xs, xe = 150, 520            # principio y fin de las cuerdas
    nums = [8, 6, 5, 4, 3, 2, 1]
    names = ["Ut", "Sol", "Mi", "Ut", "Sol", "Ut", "Ut"]
    steps = [21, 18, 16, 14, 11, 7, 0]   # grados diatónicos desde Ut grave (C2): C5 G4 E4 C4 G3 C3 C2
    ys = [30 + i * 55 for i in range(7)]
    # posición vertical de cualquier grado: interpolada entre las dos cuerdas vecinas
    def ystep(s):
        for (s0, y0), (s1, y1) in zip(zip(steps, ys), zip(steps[1:], ys[1:])):
            if s1 <= s <= s0:
                return y0 + (s0 - s) / (s0 - s1) * (y1 - y0)
        return ys[-1] + (steps[-1] - s) * 8
    staff = [2, 4, 6, 8, 10, 12, 14, 16, 18, 20]        # E2 (adicional) y líneas G2 … B4 del pentagrama de once líneas
    b = ""
    lx0, lx1 = 20, 112
    for s in staff:
        if s in steps:
            continue
        y = ystep(s)
        b += L(lx0 + 6, y, lx1 + 8, y)
    hx = 96   # cabezas de nota
    for n, nm, s, y in zip(nums, names, steps, ys):
        online = s % 2 == 0
        b += T(lx0 + 6, y + 4.5, nm + "…", 13, "start")
        if online:   # la nota está en una línea del pentagrama: la línea la atraviesa
            b += L(hx - 12, y, hx + 12, y)
        b += P(f"M{hx:.1f} {y - 6:.1f} L{hx + 4.5:.1f} {y:.1f} L{hx:.1f} {y + 6:.1f} L{hx - 4.5:.1f} {y:.1f} Z", w=2.2)
        b += T(hx + 34, y + 4.5, f"{n}.", 13, "end")
        b += L(xs, y, xe, y, w=1.8)
        for k in range(1, n):
            b += bridge(xs + k * (xe - xs) / n, y)
    # claves: do en la línea de Ut (C4), fa en la línea de F3
    yc, yf = ystep(14), ystep(10)
    b += smufl_fit(C_CLEF, 58, yc, yc - ystep(16), ystep(12) - yc)
    b += smufl_fit(F_CLEF, 24, yf, yf - ystep(12), ystep(8) - yf)
    # la línea de la pauta a la izquierda (el filete grueso del grabado)
    b += L(lx0, ys[0] - 12, lx0, ys[-1] + 12, w=2.4)
    # corchetes de los intervalos
    col = [(0, 1, "Quarte"), (1, 2, "Tierce mineure"), (2, 3, "Tierce majeure"), (3, 4, "Quarte"), (4, 5, "Quinte"), (5, 6, "Octave")]
    col2 = [(0, 2, "Sixte mineure"), (2, 4, "Sixte majeure"), (4, 6, "Douziéme")]
    for i, j, t in col:
        b += brace_v(xe + 6, ys[i] + 3, ys[j] - 3, 30)
        b += T(xe + 25, (ys[i] + ys[j]) / 2, t, 10.5, rot=-90) if len(t) < 9 else \
            T(xe + 19, (ys[i] + ys[j]) / 2, t.split()[0], 10, rot=-90) + T(xe + 30, (ys[i] + ys[j]) / 2, t.split()[1], 10, rot=-90)
    for i, j, t in col2:
        b += brace_v(xe + 42, ys[i] + 1, ys[j] - 1, 20)
        b += T(xe + 57, (ys[i] + ys[j]) / 2, t, 10.5, rot=-90)
    b += brace_v(xe + 68, ys[3] + 1, ys[6] - 1, 20) + T(xe + 83, (ys[3] + ys[6]) / 2, "Double Octave", 10.5, rot=-90)
    b += brace_v(xe + 94, ys[0] - 2, ys[6] + 2, 22) + T(xe + 110, (ys[0] + ys[6]) / 2, "Triple Octave", 11, rot=-90, sc=True)
    return svg(W, H, b, label="Sept cordes divisées en 8, 6, 5, 4, 3, 2 et 1 parties")


save(2, fig2(), "Sept cordes à l’unisson divisées en 8, 6, 5, 4, 3, 2 et 1 parties égales")


def string_line(points, extra_right=False, W=640, x0=24, x1=616):
    """Cuerda de x0 (punto 1) a x1 (extremo); el punto n está a 1 - 1/n de su longitud."""
    k = x1 - x0
    X = {n: x0 + (1 - 1 / n) * k for n in points}
    return X, k


# En las figs. 3–5 el grabado no guarda las proporciones de la cuerda (con las verdaderas, 4/5, 5/6, 7/8
# y 9/10 caerían casi en el mismo punto): se conserva la colocación del grabado, medida en el facsímil.
def arc(xa, xb, y, h, up=True):
    s = -1 if up else 1
    return P(f"M{xa:.1f} {y:.1f} C{xa:.1f} {y + s * h * 1.25:.1f} {xb:.1f} {y + s * h * 1.25:.1f} {xb:.1f} {y:.1f}")


def tick_line(X, y, x0, x1, num_above=None):
    b = L(x0, y, x1, y, w=2)
    for n, x in X.items():
        b += bridge(x, y)
    return b


# Fig. 3 — la cuerda, tomada a la derecha desde cada número (cap. III, art. VI)
def fig3():
    y = 132
    X = {1: 30, 2: 272, 3: 352, 4: 432, 5: 508, 6: 548, 8: 582, 10: 618}
    b = tick_line({k: v for k, v in X.items() if k > 1}, y, 26, 640)
    b += L(30, y - 7, 30, y + 3, w=2.4) + T(30, y - 12, "1", 12.5)
    for n in (2, 3, 4, 5, 6, 8, 10):
        b += T(X[n] + (2 if n in (6, 8) else 0), y - 11, f"{n}.", 12.5)
    # arriba
    b += brace_h(X[2], X[4], y - 22, 52) + T((X[2] + X[4]) / 2, y - 79, "Octave", 12)
    b += brace_h(X[2] + 4, X[3] - 3, y - 22, 26) + T((X[2] + X[3]) / 2, y - 53, "Quinte", 11.5)
    b += brace_h(X[3] + 3, X[4] - 4, y - 22, 26) + T((X[3] + X[4]) / 2, y - 53, "Quarte", 11.5)
    b += brace_h(X[5], X[10], y - 22, 84, r=8) + T((X[5] + X[10]) / 2, y - 111, "Octave", 12)
    b += arc(X[5] + 3, X[8], y - 22, 40) + arc(X[6], X[10] - 3, y - 22, 40)
    b += T(X[5] - 6, y - 56, "Sixte", 11.5, "end") + T(X[5] - 6, y - 43, "min.", 11.5, "end")
    b += T(X[10] + 8, y - 56, "Sixte", 11.5, "start") + T(X[10] + 8, y - 43, "maj.", 11.5, "start")
    # abajo
    b += brace_h(X[1], X[2], y + 4, 18, up=False) + T((X[1] + X[2]) / 2, y + 18, "Octave", 11.5)
    b += brace_h(X[1] - 5, X[4] - 6, y + 4, 40, up=False) + T((X[1] + X[2]) / 2 + 30, y + 40, "Double Octave", 11.5)
    b += brace_h(X[1] - 10, X[8] + 8, y + 4, 112, up=False, r=8) + T((X[1] + X[4]) / 2, y + 112, "Triple Octave", 11.5)
    b += brace_h(X[4] + 2, X[5] - 2, y + 4, 34, up=False, r=5) + T((X[4] + X[5]) / 2, y + 16, "Tierce", 11) + T((X[4] + X[5]) / 2, y + 29, "maj.", 11)
    b += brace_h(X[5] + 2, X[6] + 14, y + 4, 34, up=False, r=5) + T((X[5] + X[6] + 14) / 2, y + 16, "Tierce", 11) + T((X[5] + X[6] + 14) / 2, y + 29, "min.", 11)
    b += L(X[6], y + 4, X[6] + 14, y + 4, w=.01)
    b += brace_h(X[4] - 2, X[6] + 18, y + 4, 58, up=False, r=6) + T((X[4] + X[6] + 16) / 2, y + 56, "Quinte", 11.5)
    b += brace_h(X[4] - 6, X[8] + 3, y + 4, 84, up=False, r=7) + T((X[4] + X[8]) / 2, y + 82, "Octave", 11.5)
    return svg(700, 262, b, label="Corde marquée aux points 2, 3, 4, 5, 6, 8 et 10")


save(3, fig3(), "La corde marquée aux nombres 2, 3, 4, 5, 6, 8, 10 avec les consonances qu’ils forment")


# Fig. 4 — las longitudes tomadas a la izquierda
def fig4():
    y = 98
    X = {2: 220, 3: 340, 4: 382, 5: 440, 6: 478, 1: 620}
    b = tick_line(X, y, 10, 630)
    for n, x in X.items():
        b += T(x, y - 11, f"{n}.", 12.5)
    b += brace_h(X[3], X[1], y - 24, 64) + T((X[3] + X[1]) / 2 + 40, y - 74, "Quinte", 12)
    b += brace_h(X[5], X[1] - 5, y - 24, 42) + T((X[5] + X[1]) / 2 + 10, y - 52, "Tierce majeure", 12)
    b += brace_h(X[6], X[1] - 10, y - 24, 20) + T((X[6] + X[1]) / 2 + 4, y - 30, "Tierce min.", 12)
    b += brace_h(X[2], X[3], y + 4, 22, up=False) + T((X[2] + X[3]) / 2, y + 21, "Quarte", 11.5)
    b += brace_h(X[2] - 5, X[5], y + 4, 44, up=False) + T((X[2] + X[5]) / 2 + 30, y + 43, "Sixte min.", 11.5)
    b += brace_h(X[2] - 10, X[6], y + 4, 66, up=False) + T((X[2] + X[6]) / 2 + 30, y + 65, "Sixte maj.", 11.5)
    return svg(640, 178, b, label="Longueurs prises à gauche")


save(4, fig4(), "Les longueurs prises à gauche: Quinte, Tierces, Quarte et Sixtes")


# Fig. 5 — tonos y semitonos, en la forma corregida del Suplemento (p. 22)
def fig5():
    y = 92
    X = {2: 110, 3: 230, 4: 330, 5: 470, 6: 540, 1: 620}
    b = tick_line(X, y, 30, 630)
    for n, x in X.items():
        b += T(x, y - 11, f"{n}.", 12.5)
    b += arc(X[3], X[4], y - 24, 26) + T((X[3] + X[4]) / 2, y - 60, "Ton.", 12)
    b += arc(X[5], X[6], y - 24, 30) + T((X[5] + X[6]) / 2, y - 66, "Semi-Ton mineur.", 11.5)
    b += arc(X[4], X[5], y + 6, 26, up=False) + T((X[4] + X[5]) / 2, y + 48, "Semi-Ton majeur.", 11.5)
    return svg(640, 150, b, label="Ton et semi-tons entre les nombres 3, 4, 5 et 6")


save(5, fig5(), "Le Ton (3–4), le Semi-Ton majeur (4–5) et le Semi-Ton mineur (5–6)")


# ------------------------------------------------------------------ operaciones con razones
LH = 15


def block(x, y, w, rows, cols, marks=(), size=11.5, num_size=11.5):
    """Bloque de operación como en el grabado: rótulo a la izquierda, números en columnas a la derecha,
    filetes bajo algunas filas. rows: (líneas del rótulo, {columna: número}, filete_debajo).
    cols: posición x de cada columna (relativa a x). marks: ('x', fila1, fila2, c1, c2) aspa;
    ('v', fila1, fila2, c) barra vertical; ('d', fila1, c1, fila2, c2) diagonal. Devuelve (svg, alto)."""
    b, yy, base = "", y, []
    for labels, nums, rule in rows:
        for i, t in enumerate(labels):
            yy += LH
            anchor = "middle" if t.startswith("^") else "start"
            tx = x + w / 2 if anchor == "middle" else x
            if t:
                b += T(tx, yy, t.lstrip("^"), size, anchor)
        if not labels:
            yy += LH
        base.append(yy)
        for c, n in nums.items():
            b += T(x + cols[c], yy, n, num_size)
        if rule:
            yy += 6
            b += L(x, yy, x + w, yy, w=1.2)
            yy += 1
    for m in marks:
        if m[0] == "x":
            _, r1, r2, c1, c2 = m
            ya, yb = base[r1] - 9, base[r2] + 1
            xm, hw = x + (cols[c1] + cols[c2]) / 2, min(9, (cols[c2] - cols[c1]) / 2 - 9)
            xa, xb = xm - hw, xm + hw
            b += L(xa, ya, xb, yb, w=1.6) + L(xb, ya, xa, yb, w=1.6)
        elif m[0] == "v":
            _, r1, r2, c = m
            b += L(x + cols[c], base[r1] + 3, x + cols[c], base[r2] - 12, w=1)
        elif m[0] == "d":
            _, r1, c1, r2, c2 = m
            x1, x2 = x + cols[c1], x + cols[c2]
            y1, y2 = base[r1] + (3 if base[r1] < base[r2] else -12), base[r2] + (-12 if base[r1] < base[r2] else 3)
            dx = 7 if x2 > x1 else -7
            b += L(x1 + dx, y1, x2 - dx, y2, w=1.3)
    return b, yy - y


def rbrace(x, y0, y1, w=7):
    return curly(x, y0, y1, open_right=False, w=w)


# Fig. 6 — la regla del aspa (cap. V)
def fig6():
    rows = [(["Raisons", "de la Quinte. . . . . ."], {0: "2.", 1: "3."}, False),
            (["^&"], {}, False),
            (["de la Quarte. . . . . ."], {0: "3.", 1: "4."}, True),
            (["Produit. . . . . . . . . ."], {0: "8.", 1: "9."}, True)]
    b, h = block(10, 0, 210, rows, [140, 186], [("x", 0, 2, 0, 1)])
    b = b.replace('>&amp;<', '>&amp;<')
    return svg(230, h + 10, b, label="Raisons de la Quinte et de la Quarte; produit 8. 9.")


save(6, fig6(), "La Quinte 2:3 et la Quarte 3:4 multipliées en croix donnent le Ton 8:9")


# Fig. 7 — Systême diatonique parfait
def fig7():
    rows = [("D’Ut à Re. . .", "un Ton min. . . . . . . . .", "9. à 10."),
            ("De Re à Mi. . .", "un Ton maj. . . . . . . . .", "8. à 9."),
            (None, "COMME", None),
            ("De Mi à Fa. .", "un Semi-Ton maj. . . . . .", "15. à 16."),
            ("De Fa à Sol. .", "un Ton maj. . . . . . . . . .", "8. à 9."),
            ("De Sol à La", "un Ton Min. COMME. . .", "9. à 10."),
            ("De La à Si. . .", "un Ton maj. . . . . . . . . .", "8. à 9."),
            ("De Si à Ut. .", "un Semi-Ton maj. . . . . . .", "15. à 16.")]
    b, y = "", 6
    for a, m, n in rows:
        y += 20
        if a is None:
            b += T(330, y, m, 12.5, sc=True)
            continue
        b += T(80, y, a, 13.5, "start")
        if "COMME" in m:
            m0 = m.split("COMME")[0]
            b += T(178, y, m0, 13.5, "start") + T(270, y, "COMME. . .", 12.5, "start", sc=True)
        else:
            b += T(178, y, m, 13.5, "start")
        b += T(450, y, n, 13.5, "end")
    b += curly(72, 12, y + 6, w=8) + T(52, (12 + y) / 2 + 9, "Il y a", 13.5, "end")
    b += rbrace(462, 12, y + 6, w=8)
    return svg(480, y + 16, b, label="Systême diatonique parfait")


save(7, fig7(), "Systême diatonique parfait d’Ut à Ut")


def oper(x, y, w, lines, prod, cols=(None,)):
    """Operación sencilla de la «Démonstration de l’origine des Dissonances» (fig. 8)."""
    rows = [(l, n, False) for l, n in lines[:-1]] + [(lines[-1][0], lines[-1][1], True), (prod[0], prod[1], True)]
    return block(x, y, w, rows, cols, size=10.5, num_size=10.5)


# Fig. 8 — Démonstration de l’origine des Dissonances
def fig8():
    W = 200
    cols = [158, 186]
    B = [
        (0, 0, [(["Addition de la raison", "de la Tierce min. . . . ."], {0: "5.", 1: "6."}), (["^à celle", "de la Quinte. . . . ."], {0: "2.", 1: "3."})],
         (["Produit qui donne la raison", "de la septiéme. . ."], {0: "10.", 1: "18."})),
        (1, 0, [(["Quarrez de", "la raison de", "la Quarte. . ."], {0: "3.", 1: "4."}), ([""], {0: "3.", 1: "4."})],
         (["Produit qui donne la", "raison de la même", "septiéme. . . ."], {0: "9.", 1: "16."})),
        (2, 0, [(["Addition de la raison", "de la Tierce maj. . . . ."], {0: "4.", 1: "5."}), (["^à celle", "de la Quinte. . . . ."], {0: "2.", 1: "3."})],
         (["Produit qui donne la", "raison de la septiéme", "superfluë. . . . ."], {0: "8.", 1: "15."})),
    ]
    b = ""
    hs = []
    for cx, cy, lines, prod in B:
        s_, h = oper(10 + cx * 215, 0, W, lines, prod, cols)
        b += s_ + rbrace(10 + cx * 215 + W + 6, 6, h, w=6)
        hs.append(h)
    y2 = max(hs) + 22
    W2 = 152
    cols2 = [114, 140]
    B2 = [
        [(["Quarrez de la", "raison de la", "Tierce min."], {0: "5.", 1: "6."}), ([""], {0: "5.", 1: "6."})],
        [(["Quarrez de", "la raison de", "la Tierce maj."], {0: "4.", 1: "5."}), ([""], {0: "4.", 1: "5."})],
        [(["Quarrez", "de la Quinte"], {0: "2.", 1: "3."}), ([""], {0: "2.", 1: "3."})],
        [(["Addition de la", "raison de la", "Sixte min. . ."], {0: "5.", 1: "8."}), (["^à celle", "de la maj."], {0: "3.", 1: "5."})],
    ]
    P2 = [(["Produit qui donne", "raison de la fausse", "Quinte. . ."], {0: "25.", 1: "36."}),
          (["Produit qui donne", "la raison de la", "Quinte superfluë."], {0: "16.", 1: "25."}),
          (["Produit qui donne", "la raison de la", "neuviéme."], {0: "4.", 1: "9."}),
          (["Produit qui donne", "la raison de la", "onziéme. . ."], {0: "15.", 1: "40."})]
    hs = []
    for i, (lines, prod) in enumerate(zip(B2, P2)):
        s_, h = oper(10 + i * 162, y2, W2, lines, prod, cols2)
        b += s_ + rbrace(10 + i * 162 + W2 + 5, y2 + 6, y2 + h, w=5)
        hs.append(h)
    y3 = y2 + max(hs) + 16
    s_, h = block(10, y3, 160, [(["Les Cubes de la raison", "de la Tierce min. nous", "donnent la septiéme", "diminuée entre"], {0: "125. &amp; 216."}, True)],
                  [116], size=10.5, num_size=10.5)
    b += s_ + rbrace(176, y3 + 6, y3 + h, w=6)
    return svg(660, y3 + h + 8, b, label="Démonstration de l’origine des Dissonances")


save(8, fig8(), "Origine des Dissonances par l’addition ou les quarrez des Consonances premieres")


# Fig. 9 — las dos razones de la Quarte
def fig9():
    cols = [196, 236]
    r1 = [(["^Quarte d’Ut à Fa."], {}, False),
          (["D’Ut à Re. Ton min. . . ."], {0: "9.", 1: "10."}, False),
          (["De Re à Mi Ton maj. . . ."], {0: "8.", 1: "9."}, True),
          (["Produit. . . . . . . . . . . . ."], {0: "72.", 1: "90."}, False),
          (["De Mi à Fa Semi-Ton maj."], {0: "15.", 1: "16."}, True),
          (["Produit. . . . . . . . . . . ."], {0: "1080.", 1: "1440."}, True),
          (["Nombres premiers du produit"], {0: "3.", 1: "4."}, True)]
    r2 = [(["^Quarte de Re à Sol."], {}, False),
          (["De Re à Mi. . . Ton maj. . ."], {0: "8.", 1: "9."}, False),
          (["De Mi à Fa. . Semi-Ton maj."], {0: "15.", 1: "16."}, True),
          (["Produit. . . . . . . . . . . . ."], {0: "120.", 1: "144."}, False),
          (["De Fa à Sol. . . Ton maj. . ."], {0: "8.", 1: "9."}, True),
          (["Produit. . . . . . . . . . . ."], {0: "960.", 1: "1296."}, True),
          (["Nombres premiers du produit"], {0: "20.", 1: "27."}, True)]
    a, h = block(6, 0, 256, r1, cols, size=11, num_size=11)
    c, h2 = block(286, 0, 256, r2, [200, 240], size=11, num_size=11)
    b = a + rbrace(270, 20, h, w=6) + c + rbrace(552, 20, h2, w=6)
    return svg(566, max(h, h2) + 8, b, label="Les deux raisons de la Quarte")


save(9, fig9(), "La Quarte d’Ut à Fa (3:4) et de Re à Sol (20:27)")


def cross(x, y, w, a, b_, res, cols):
    rows = [([a[0]], {0: a[1], 1: a[2]}, False), ([b_[0]], {0: b_[1], 1: b_[2]}, True), ([res[0]], {0: res[1], 1: res[2]}, True)]
    return block(x, y, w, rows, cols, [("x", 0, 1, 0, 1)], size=11, num_size=11)


# Fig. 10 — Exemple: el semitono menor como diferencia de los intervalos
def fig10():
    b = ""
    s_, h = cross(4, 0, 176, ("Tierce maj. . . .", "4.", "5."), ("Tierce min. . . .", "5.", "6."), ("Semi-ton min.", "24.", "25."), [130, 158])
    b += s_ + rbrace(186, 6, h, w=5)
    s_, h1 = cross(200, 0, 200, ("Quinte. . . . . .", "2.", "3."), ("Fausse-Quinte. .", "25.", "36."), ("Semi-ton min.", "72.", "75."), [150, 180])
    b += s_ + rbrace(406, 6, h1, w=5)
    s_, h2 = cross(200, h1 + 10, 200, ("Quinte. . . . . .", "2.", "3."), ("Quinte superfluë.", "16.", "25."), ("Semi-ton min.", "48.", "50."), [150, 180])
    b += s_ + rbrace(406, h1 + 16, h1 + 10 + h2, w=5)
    s_, h3 = cross(420, 0, 216, ("Septiéme. . . . . .", "9.", "16."), ("Septiéme diminuée.", "75.", "128."), ("Semi-ton min. . .", "1152.", "1200."), [154, 204])
    b += s_ + rbrace(642, 6, h3, w=5)
    s_, h4 = cross(420, h3 + 10, 216, ("Septiéme. . . . . .", "5.", "9."), ("Septiéme superfluë.", "8.", "15."), ("Semi-ton min. . .", "72.", "75."), [154, 204])
    b += s_ + rbrace(642, h3 + 16, h3 + 10 + h4, w=5)
    return svg(656, max(h1 + h2, h3 + h4) + 18, b, label="Le Semi-ton mineur comme difference des intervales")


save(10, fig10(), "Le Semi-ton mineur, difference des intervales majeurs et mineurs")


# Fig. 11 — el acorde perfecto por las dos terceras
def fig11():
    cols = [236, 276]
    rows = [(["Tierce maj. . . . . . . . . . . ."], {0: "4.", 1: "5."}, False),
            (["Tierce min. . . . . . . . . . . ."], {0: "5.", 1: "6."}, True),
            (["Produit de la Multiplication."], {0: "20.", 1: "30."}, True),
            ([""], {1: "24."}, False),
            (["Produit de la Soustraction."], {1: "25."}, True),
            (["^Accords parfaits."], {}, False),
            (["^20. 25. 30. <tspan font-style='italic'>ou</tspan> 20. 24. 30."], {}, True)]
    b, h = block(10, 0, 290, rows, cols, [("x", 0, 1, 0, 1)], size=12, num_size=12)
    return svg(330, h + 8, b + rbrace(310, 6, h, w=7), label="Accords parfaits 20. 25. 30. et 20. 24. 30.")


save(11, fig11(), "Les deux Tierces multipliées et soustraites donnent les deux Accords parfaits")


def square(x, y, w, name, a, b_, mult, sub, cols, diag):
    rows = [([name], {0: a, 1: b_}, False), ([""], {0: "", 1: ""}, False), ([""], {0: a, 1: b_}, True),
            (["Produit de la", "Multiplication. . ."], {0: mult[0], 1: mult[1]}, True),
            (["Produit de la", "Soustraction. . . ."], {1: sub}, True)]
    marks = [("v", 0, 2, 0), ("v", 0, 2, 1), ("d", 0, diag[0], 2, diag[1])]
    return block(x, y, w, rows, cols, marks, size=11.5, num_size=11.5)


# Fig. 12 — quinta superflua y falsa quinta por los cuadrados de las terceras
def fig12():
    a, h = square(8, 0, 200, "Tierce maj. . . . .", "4.", "5.", ("16.", "25."), "20.", [140, 184], (0, 1))
    c, h2 = square(230, 0, 200, "Tierce min. . . . .", "5.", "6.", ("25.", "36."), "30.", [140, 184], (0, 1))
    return svg(440, h + 8, a + rbrace(218, 6, h, w=7) + c, label="Quarrez des deux Tierces")


save(12, fig12(), "Quarrez de la Tierce majeure (Quinte superfluë) et de la mineure (fausse-Quinte)")


# Fig. 13 — acordes de séptima por la adición de una tercera a la quinta
def fig13():
    def one(x, t, a, mul, sub, acc):
        rows = [([t], {0: a[0], 1: a[1]}, False), (["^Quinte. ."], {0: "2.", 1: "3."}, True),
                (["Produit de la Multiplication."], {0: mul[0], 1: mul[1]}, True),
                (["Produit de la Soustraction."], {0: sub[0], 1: sub[1]}, True),
                (["Accord de septiéme. . . . ."], {}, True)]
        s_, h = block(x, 0, 250, rows, [190, 226], [("x", 0, 1, 0, 1)], size=11, num_size=11)
        return s_ + T(x + 250, h - 7, acc, 11, "end"), h
    a, h = one(6, "^Tierce min. . . .", ("5.", "6."), ("10.", "18."), ("12.", "15."), "10. 12. 15. 18.")
    c, _ = one(282, "^Tierce maj. . . .", ("4.", "5."), ("8.", "15."), ("10.", "12."), "8. 10. 12. 15.")
    return svg(546, h + 8, a + rbrace(266, 6, h, w=7) + c + rbrace(540, 6, h, w=5), label="Deux accords de septiéme")


save(13, fig13(), "La Tierce mineure ou majeure ajoûtée à la Quinte: deux accords de septiéme")


# Fig. 14 — otros dos acordes de séptima
def fig14():
    def one(x, t, top, prod1, prod2, acc, cols):
        rows = [([t], {0: top[0], 1: top[1], 2: top[2]}, False), ([""], {}, False), (["^Tierce min. . . . ."], {0: "5.", 1: "6."}, True),
                (["Produit de la Multiplication", "des deux raisons", "perpendiculaires. . . . . ."], {0: prod1[0], 1: prod1[1]}, True),
                (["Produit de la Multiplication de la", "raison inferieure avec les", "deux derniers nombres", "de la raison superieure. . ."], {0: prod2[0], 1: prod2[1]}, True),
                (["Accord de septiéme. . ."], {}, True)]
        marks = [("v", 0, 2, 0), ("v", 0, 2, 1), ("d", 2, 0, 0, 1), ("d", 2, 1, 0, 2)]
        s_, h = block(x, 0, 260, rows, cols, marks, size=10.5, num_size=10.5)
        return s_ + T(x + 260, h - 7, acc, 10.5, "end"), h
    a, h = one(6, "^Accord parfait maj. . .", ("4.", "5.", "6."), ("20.", "30."), ("25.", "36."), "20. 25. 30. 36.", [186, 212, 238])
    c, _ = one(290, "^Accord parfait min. . .", ("10.", "12.", "15."), ("50.", "72."), ("60.", "90."), "25. 30. 36. 45.", [186, 212, 238])
    return svg(560, h + 8, a + rbrace(276, 6, h, w=7) + c, label="Deux autres accords de septiéme")


save(14, fig14(), "Les Accords parfaits multipliés par la Tierce mineure: deux autres accords de septiéme")


# Fig. 15 — la novena por el cuadrado de la quinta
def fig15():
    rows = [(["Quinte. . . . ."], {0: "2.", 1: "3."}, False), ([""], {}, False), ([""], {0: "2.", 1: "3."}, True),
            (["Produit de la Multiplication. . ."], {0: "4.", 1: "9."}, True),
            (["Produit de la Soustraction. . . ."], {1: "6."}, True),
            ([""], {0: "4. 6. 9."}, False)]
    b, h = block(8, 0, 280, rows, [214, 254], [("v", 0, 2, 0), ("v", 0, 2, 1), ("d", 2, 0, 0, 1)], size=12, num_size=12)
    b = b.replace('>4. 6. 9.<', ' dx="18">4. 6. 9.<')
    return svg(300, h + 8, b, label="Accord de neuviéme 4. 6. 9.")


save(15, fig15(), "Les quarrez de la Quinte donnent l’accord de la neuviéme 4. 6. 9.")


# ------------------------------------------------------------------ cap. VIII: renversement des accords
SHARP, FLAT = '<tspan font-family="Noto Music" font-size="1em">♯</tspan>', '<tspan font-family="Noto Music" font-size="1em">♭</tspan>'


def nested(poly, d, n):
    """n polígonos, cada uno a d unidades hacia dentro del anterior (lados paralelos)."""
    import math
    out = [poly]
    for _ in range(n - 1):
        P0 = out[-1]
        k = len(P0)
        new = []
        # centro aproximado: media de los vértices
        cx = sum(p[0] for p in P0) / k
        cy = sum(p[1] for p in P0) / k
        for i in range(k):
            a, b_, c = P0[i - 1], P0[i], P0[(i + 1) % k]
            def inward(p, q):
                dx, dy = q[0] - p[0], q[1] - p[1]
                l = math.hypot(dx, dy)
                nx, ny = -dy / l, dx / l
                mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
                if (cx - mx) * nx + (cy - my) * ny < 0:
                    nx, ny = -nx, -ny
                return nx, ny
            n1, n2 = inward(a, b_), inward(b_, c)
            # intersección de las dos rectas desplazadas
            p1 = (a[0] + n1[0] * d, a[1] + n1[1] * d); v1 = (b_[0] - a[0], b_[1] - a[1])
            p2 = (b_[0] + n2[0] * d, b_[1] + n2[1] * d); v2 = (c[0] - b_[0], c[1] - b_[1])
            den = v1[0] * v2[1] - v1[1] * v2[0]
            t = ((p2[0] - p1[0]) * v2[1] - (p2[1] - p1[1]) * v2[0]) / den
            new.append((p1[0] + t * v1[0], p1[1] + t * v1[1]))
        out.append(new)
    return out


def poly(pts, w=1.6):
    return P("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z", w=w)


def note(x, y, name, num, size=12.5):
    return T(x, y - 2, name, size) + T(x, y + 12, num, size - 1)


# Fig. 16 — el acorde perfecto mayor y sus derivados en tres triángulos
def fig16():
    tri = [(70, 40), (530, 40), (300, 420)]           # izquierda, derecha, abajo
    tris = nested(tri, 34, 4)
    b = "".join(poly(t) for t in tris[:3])
    labels = {0: [("Sol", "6."), ("Mi", "5."), ("Ut", "4.")],
              1: [("Ut", "8."), ("Sol", "6."), ("Mi", "5.")],
              2: [("Mi", "10."), ("Ut", "8."), ("Sol", "6.")]}
    for k in range(3):
        for v in range(3):
            x = (tris[k][v][0] + tris[k + 1][v][0]) / 2
            y = (tris[k][v][1] + tris[k + 1][v][1]) / 2
            nm, num = labels[k][v]
            b += note(x, y + (2 if v == 2 else -1), nm, num)
    b += T(300, 448, "Accord parfait.", 12.5)
    b += T(36, 60, "Accord de", 12, rot=-90) + T(50, 60, "Sixte-Quarte.", 12, rot=-90)
    b += T(560, 60, "Accord de", 12, rot=90) + T(546, 60, "Sixte.", 12, rot=90)
    return svg(600, 460, b, label="Triangles de l’accord parfait majeur et de ses dérivez")


save(16, fig16(), "L’accord parfait Ut Mi Sol (4. 5. 6.) et ses dérivez, l’accord de Sixte (5. 6. 8.) et de Sixte-Quarte (6. 8. 10.)")


def groups(x, y, specs, gap=14, size=11, numsize=11):
    """Grupos de acordes «entre llaves» como en el grabado: números sobre las notas y rótulo debajo.
    specs: (anchos de columna, [filas de números], notas, [líneas del rótulo]); números/notas: listas por columna."""
    b, xx, hmax = "", x, 0
    for cols_w, numrows, names, labels in specs:
        w = sum(cols_w)
        yy = y
        for row in numrows:
            yy += 14
            cx = xx + 8
            for cw, t in zip(cols_w, row):
                b += T(cx + cw / 2, yy, t, numsize)
                cx += cw
        yy += 15
        cx = xx + 8
        for cw, t in zip(cols_w, names):
            b += T(cx + cw / 2, yy, t, size + .5)
            cx += cw
        for l in labels:
            yy += 13.5
            b += T(xx + 8 + w / 2, yy, l, size - .5)
        b += curly(xx + 2, y + 3, yy + 5, w=5) + rbrace(xx + w + 14, y + 3, yy + 5, w=5)
        hmax = max(hmax, yy - y + 8)
        xx += w + 16 + gap
    return b, hmax


def below(x, y, num, name, labels, w=120):
    """Sonido añadido bajo el acorde fundamental (bajo por suposición), con su filete."""
    b = L(x + 24, y + 4, x + w - 12, y + 4, w=1.4)
    b += T(x + w / 2 + 6, y + 18, num, 11) + T(x + w / 2 + 6, y + 32, name, 11.5)
    yy = y + 32
    for l in labels:
        yy += 13
        b += T(x + w / 2 + 6, yy, l, 10.5)
    b += curly(x + 2, y + 6, yy + 5, w=5) + rbrace(x + w + 14, y + 6, yy + 5, w=5)
    return b, yy + 6 - y


# Fig. 17 — acorde perfecto menor y derivados
def fig17():
    c3 = [42, 42, 42]
    specs = [(c3, [["10.", "12.", "15."]], ["La,", "Ut,", "Mi."], ["Accord parfait", "fondamental."]),
             (c3, [["12.", "15.", "20."]], ["Ut,", "Mi,", "La."], ["Accord de Sixte", "renversé du parfait."]),
             (c3, [["15.", "20.", "24."]], ["Mi,", "La,", "Ut."], ["Accord de Sixte-Quarte", "renversé du parfait."])]
    b, h = groups(4, 0, specs, gap=6)
    x = 4 + 3 * (126 + 22)
    for i, l in enumerate(["Tous les autres Accords", "parfaits &amp; leur dérivez", "que l’on peut prendre", "sur d’autres Nottes,",
                           "ne different en rien", "de ces deux premiers."]):
        b += T(x, 14 + i * 13, l, 10.5, "start")
    return svg(x + 130, max(h, 92), b, label="Accord parfait mineur et ses dérivez")


save(17, fig17(), "L’accord parfait mineur La Ut Mi (10. 12. 15.) et ses dérivez")


C4 = [34, 34, 34, 34]


def fig_sept(rows, sub=None, sub_above=None, W=None, label=""):
    b, h = groups(4, (52 if sub_above else 0), rows, gap=4)
    H = h + (52 if sub_above else 0)
    if sub:
        s_, h2 = below(4, h + 4, *sub)
        b += s_
        H = max(H, h + 4 + h2)
    if sub_above:
        s_, _ = above_box(4, 0, *sub_above)
        b += s_
    w = W or (4 + len(rows) * (136 + 20) + 6)
    return svg(w, H + 6, b, label=label)


def above_box(x, y, num, name, labels, w=120):
    b = T(x + w / 2 + 6, y + 13, num, 11) + T(x + w / 2 + 6, y + 27, name, 11.5)
    yy = y + 27
    for l in labels:
        yy += 12.5
        b += T(x + w / 2 + 6, yy, l, 10.5)
    b += curly(x + 2, y + 2, yy + 4, w=5) + rbrace(x + w + 14, y + 2, yy + 4, w=5)
    return b, yy


# Fig. 19 — art. IV
save(19, fig_sept([(C4, [["10.", "12.", "15.", "18."]], ["La,", "Ut,", "Mi,", "Sol."], ["Accord fondamental", "de la Septiéme."]),
                   (C4, [["12.", "15.", "18.", "20."]], ["Ut,", "Mi,", "Sol,", "La,"], ["Accord de la grande", "Sixte, renversé de", "celui de la septiéme."]),
                   (C4, [["15.", "18.", "20.", "24."]], ["Mi,", "Sol,", "La,", "Ut,"], ["Accord de la petite", "Sixte, renversé de", "celuy de la septiéme."]),
                   (C4, [["18.", "20.", "24.", "30."]], ["Sol,", "La,", "Ut,", "Mi,"], ["Accord de la Seconde,", "renversé de celuy", "de la septiéme."])],
                  sub=("8.", "Fa", ["Son grave de l’Ac-", "cord de la neuviéme."]),
                  label="Accord de la septiéme La Ut Mi Sol et ses dérivez"),
     "L’accord de septiéme La Ut Mi Sol (10. 12. 15. 18.), ses renversements, et Fa (8.) qui le suppose pour la neuviéme")

# Fig. 20 — art. V
save(20, fig_sept([(C4, [["8.", "10.", "12.", "15."]], ["Ut,", "Mi,", "Sol,", "Si,"], ["Accord fondamental", "de la Septiéme."]),
                   (C4, [["10.", "12.", "15.", "16."]], ["Mi,", "Sol,", "Si,", "Ut."], ["Accord de la", "grande Sixte."]),
                   (C4, [["12.", "15.", "16.", "20."]], ["Sol,", "Si,", "Ut,", "Mi."], ["Accord de la", "petite Sixte."]),
                   (C4, [["15.", "16.", "20.", "24."]], ["Si,", "Ut,", "Mi,", "Sol."], ["Accord de la Seconde."])],
                  sub_above=("18", "Ré", ["Son aigu de l’Ac-", "cord de la neuviéme."]),
                  label="Accord de la septiéme Ut Mi Sol Si et ses dérivez"),
     "L’accord de septiéme Ut Mi Sol Si (8. 10. 12. 15.), ses renversements, et Ré (18) ajoûté à l’aigu pour la neuviéme")

# Fig. 21 — art. VI
save(21, fig_sept([(C4, [["25.", "30.", "36.", "45."]], ["Mi,", "Sol,", "Si" + FLAT + ",", "Ré."], ["Accord fondamental", "de la Septiéme."]),
                   (C4, [["30.", "36.", "45.", "50."]], ["Sol,", "Si" + FLAT + ",", "Ré.", "Mi."], ["Accord de grande", "Sixte."]),
                   (C4, [["36.", "45.", "50.", "60."]], ["Si" + FLAT, "Ré,", "Mi,", "Sol."], ["Accord de petite", "Sixte."]),
                   (C4, [["45.", "50.", "60.", "72."]], ["Re,", "Mi,", "Sol,", "Si" + FLAT + "."], ["Accord de Seconde."])],
                  sub=("20.", "Ut", ["Son grave de l’Ac-", "cord de la Neuviéme."]),
                  label="Accord de la septiéme Mi Sol Si bémol Ré et ses dérivez"),
     "L’accord de septiéme Mi Sol Si♭ Ré (25. 30. 36. 45.), ses renversements, et Ut (20.) qui le suppose pour la neuviéme")

# Fig. 22 — art. VII
C4w = [44, 44, 44, 44]
save(22, fig_sept([(C4w, [["108.", "125.", "150.", "180."]], ["Si" + FLAT + ",", "Ut" + SHARP + ",", "Mi,", "Sol."], ["Accord de la Seconde-", "superfluë."]),
                   (C4w, [["125.", "150.", "180.", "216."]], ["Ut" + SHARP + ",", "Mi,", "Sol,", "Si" + FLAT + "."], ["Accord de la Septiéme-", "diminuée."]),
                   (C4w, [["75.", "90.", "108.", "125."], ["150.", "180.", "216.", "250."]], ["Mi,", "Sol,", "Si" + FLAT + ",", "Ut" + SHARP + ","],
                    ["Accord de la petite", "Sixte avec la fausse-", "Quinte."]),
                   (C4w, [["90.", "108.", "125.", "150."], ["180.", "216.", "250.", "300."]], ["Sol,", "Si" + FLAT + ",", "Ut" + SHARP + ",", "Mi."],
                    ["Accord du Triton,", "avec la Tierce mineure."])],
                  sub=("80", "Fa", ["Son grave de l’Accord", "de la Quinte-superfluë", "avec la Quarte."]), W=4 + 4 * 212,
                  label="Accord de la septiéme diminuée et ses dérivez"),
     "L’accord de la Seconde-superfluë Si♭ Ut♯ Mi Sol (108. 125. 150. 180.), la Septiéme-diminuée et leurs dérivez")


# Fig. 18 — art. III: el acorde de séptima La Ut♯ Mi Sol y sus derivados en cuatro cuadrados
def fig18():
    cx, cy, R = 300, 262, 214
    sq = [(cx, cy - R), (cx + R, cy), (cx, cy + R), (cx - R, cy)]   # arriba, derecha, abajo, izquierda
    sqs = nested(sq, 35, 5)
    b = "".join(poly(q, 1.5) for q in sqs[:4])
    vals = [  # (arriba, derecha, abajo, izquierda) de cada cuadrado, de fuera adentro
        [("Mi", "30."), ("Ut" + SHARP, "25."), ("La", "20."), ("Sol", "36.")],
        [("Sol", "36."), ("Mi", "30."), ("Ut" + SHARP, "25."), ("La", "40.")],
        [("La", "40."), ("Sol", "36."), ("Mi", "30."), ("Ut" + SHARP, "50.")],
        [("Ut" + SHARP, "50."), ("La", "40."), ("Sol", "36."), ("Mi", "60.")]]
    for k in range(4):
        for v in range(4):
            x = (sqs[k][v][0] + sqs[k + 1][v][0]) / 2
            y = (sqs[k][v][1] + sqs[k + 1][v][1]) / 2
            nm, num = vals[k][v]
            b += note(x, y - 1, nm, num, 12)
    b += T(cx, cy - R - 26, "Accord de", 12) + T(cx, cy - R - 12, "petite sixte.", 12)
    b += T(cx - R - 28, cy, "Accord", 12, rot=-90) + T(cx - R - 15, cy, "du Triton.", 12, rot=-90)
    b += T(cx + R + 18, cy, "Accord de", 12, rot=-90) + T(cx + R + 31, cy, "fausse-Quinte.", 12, rot=-90)
    # bajo el rombo: el acorde fundamental y el son grave de la quinta superflua
    yb = cy + R
    b += L(cx - 50, yb - 50, cx - 74, yb + 138, w=1.2) + L(cx + 50, yb - 50, cx + 74, yb + 138, w=1.2)
    b += T(cx, yb + 24, "Accord fonda-", 12) + T(cx, yb + 38, "mental de la", 12) + T(cx, yb + 52, "septiéme.", 12) + L(cx - 62, yb + 60, cx + 62, yb + 60, w=1.4)
    b += T(cx, yb + 76, "Fa", 12) + T(cx, yb + 90, "16.", 11) + T(cx, yb + 106, "Son grave de", 11) + T(cx, yb + 119, "l’Accord de la", 11) + T(cx, yb + 132, "Quinte-superfluë.", 11)
    tx = cx + 82
    for i, l in enumerate(["Pour trouver les raisons de", "l’<tspan font-style='italic'>Accord de la septiéme-superfluë</tspan>,",
                           "il faut tripler les nombres de celle-cy,", "où 40. donnera le Son grave de ce", "dernier Accord ainsi"]):
        b += T(tx, yb - 20 + i * 14, l, 11, "start")
    yy = yb + 52
    xs = [tx + 30 + i * 36 for i in range(5)]
    for xv, n, nm in zip(xs, ["40.", "60.", "75.", "90.", "108."], ["Re,", "La,", "Ut" + SHARP + ",", "Mi,", "Sol."]):
        b += T(xv, yy, n, 11) + T(xv, yy + 14, nm, 11.5)
    b += curly(tx + 12, yy - 11, yy + 18, w=5) + rbrace(xs[-1] + 22, yy - 11, yy + 18, w=5)
    return svg(640, yb + 140, b, label="Quarrez de l’accord de la septiéme et de ses dérivez")


save(18, fig18(), "L’accord de la septiéme La Ut♯ Mi Sol (20. 25. 30. 36.) et ses dérivez en quatre quarrez")

# Guidons (custos) en línea: figs. 43 (p. 89) y 64 (p. 119)
def guidon(x, y, up=True, h=7):
    """zigzag del guidon con su cola, como en el grabado"""
    d = f"M{x:.1f} {y:.1f} l2.6 -4 l2.6 4 l2.6 -4 l2.6 4 l2.6 -4"
    tail = f" M{x + 13:.1f} {y - 4:.1f} l0 {-h if up else h + 4}"
    return f'<path d="{d}{tail}" stroke-width="1.6" stroke-linejoin="round"/>'


def inline_svg(w, h, body, label, em):
    return svg(w, h, body, cls="inl", label=label).replace(
        '<svg class="inl"', f'<svg class="inl" style="width:{em * w / h:.2f}em;height:{em}em"', 1)


save(43, inline_svg(44, 24, guidon(3, 16, up=True) + guidon(25, 12, up=False), "Deux Guidons", 1.3),
     "Deux guidons: l’un monte, l’autre descend")
META["43"]["mode"] = "inline"
save(64, inline_svg(22, 24, guidon(3, 16, up=True), "Guidon", 1.3), "Le guidon")
META["64"]["mode"] = "inline"

mp = os.path.join(OUT, "meta.json")
old = json.load(open(mp)) if os.path.exists(mp) else {}
for k, v in META.items():
    old.setdefault(k, {}).update(v)
json.dump(old, open(mp, "w"), ensure_ascii=False, indent=1)
print(len(META), "figuras")
