"""Render de los ejemplos musicales con Verovio.

Notación «original»: compás y alineación en partitura como en el impreso de 1653, cabezas en rombo
(blancas para semibreve y mínima, negras para semimínima) y plicas centradas, como en la tipografía musical
del siglo XVII. Notación «moderna»: la misma música con cabezas modernas y claves visibles.
"""
import re, verovio

OPTS = {"svgViewBox": True, "adjustPageHeight": True, "adjustPageWidth": True, "breaks": "encoded", "scale": 40,
        "header": "none", "footer": "none", "pageMarginLeft": 30, "pageMarginRight": 30, "pageMarginTop": 60,
        "pageMarginBottom": 60, "pageWidth": 2400, "spacingSystem": 14, "svgRemoveXlink": True, "mnumInterval": 0}


def _bbox_x(path_d):
    """Extremos horizontales de un trazado SVG (comandos absolutos y relativos)."""
    toks = re.findall(r"[A-Za-z]|-?\d*\.?\d+", path_d)
    x = y = 0.0
    xs = []
    cmd = None
    i = 0
    npairs = {"m": 1, "l": 1, "c": 3, "s": 2, "q": 2, "t": 1}
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t
            i += 1
            if cmd in "zZ":
                continue
            if cmd in "hHvV":
                pass
            continue
        lc = cmd.lower()
        if lc in "hv":
            v = float(t); i += 1
            if lc == "h":
                x = x + v if cmd == "h" else v
                xs.append(x)
            else:
                y = y + v if cmd == "v" else v
            continue
        n = npairs.get(lc, 1)
        pts = []
        for _ in range(n):
            px, py = float(toks[i]), float(toks[i + 1]); i += 2
            pts.append((px, py))
        for px, py in pts:
            xs.append(x + px if cmd.islower() else px)
        ex, ey = pts[-1]
        x, y = (x + ex, y + ey) if cmd.islower() else (ex, ey)
    return min(xs), max(xs)


def center_stems(svg):
    glyph = {}
    for m in re.finditer(r'<g id="([^"]+)">\s*<path[^>]*d="([^"]+)"', svg):
        try:
            glyph[m.group(1)] = _bbox_x(m.group(2))
        except Exception:
            pass

    def fix(m):
        g = m.group(0)
        u = re.search(r'href="#([^"]+)" transform="translate\((-?[\d.]+), (-?[\d.]+)\) scale\(([\d.]+), ([\d.]+)\)"', g)
        st = re.search(r'<path d="M(-?[\d.]+) (-?[\d.]+) L(-?[\d.]+) (-?[\d.]+)"', g)
        if not u or not st or u.group(1) not in glyph:
            return g
        x0, x1 = glyph[u.group(1)]
        k = float(u.group(4))
        cx = float(u.group(2)) + (x0 + x1) / 2 * k
        hy, hw = float(u.group(3)), (x1 - x0) / 2 * k
        y2 = float(st.group(4))
        y1 = hy - hw if y2 < hy else hy + hw
        return g.replace(st.group(0), f'<path d="M{cx:.0f} {y1:.0f} L{cx:.0f} {y2:.0f}"')
    return re.sub(r'<g id="[^"]*" class="note[^"]*">.*?</g>\s*</g>', fix, svg, flags=re.S)


def themable(svg):
    svg = svg.replace('fill="#000"', 'fill="currentColor"').replace('stroke="#000"', 'stroke="currentColor"')
    svg = re.sub(r'<svg ', '<svg fill="currentColor" stroke="currentColor" ', svg, count=1)
    return svg


def render(mei, original=True):
    tk = verovio.toolkit()
    tk.setOptions(OPTS)
    if not tk.loadData(mei):
        raise RuntimeError(tk.getLog())
    s = tk.renderToSVG(1)
    if original:
        s = center_stems(s)
    s = re.sub(r"<\?xml[^>]*>\s*", "", s)
    s = re.sub(r'<g id="[^"]*" class="mNum[^"]*">.*?</g>', "", s, flags=re.S)
    return themable(s)
