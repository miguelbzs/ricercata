"""Detecta pentagramas en las páginas y propone recortes (coordenadas al 62 % de 150 ppp)."""
import json, sys
import numpy as np
from PIL import Image

figs = [x for x in json.load(open('/home/claude/ricercata/rameau-traite-1722/texto/figuras.json')) if x['n'] >= 23]
bypage = {}
for f in figs:
    bypage.setdefault(f['pdf'], []).append(f['n'])

S = 0.62
out = {}
info = {}
for p, ns in sorted(bypage.items()):
    im = np.array(Image.open(f'/tmp/rp/p{p}.png').convert('L')) < 140
    h, w = im.shape
    # longest horizontal run per row (approx via fraction of dark pixels in row windows)
    rows = []
    for y in range(h):
        r = im[y]
        # run length: max consecutive True with small gaps tolerated
        idx = np.flatnonzero(r)
        if len(idx) < w * 0.12:
            rows.append((0, 0, 0)); continue
        gaps = np.diff(idx)
        best = (0, 0, 0); start = idx[0]; prev = idx[0]
        for a, g in zip(idx[1:], gaps):
            if g > 16:
                if prev - start > best[0]:
                    best = (prev - start, start, prev)
                start = a
            prev = a
        if prev - start > best[0]:
            best = (prev - start, start, prev)
        rows.append(best)
    lines = [y for y in range(h) if rows[y][0] > w * 0.15]
    # merge adjacent rows into lines
    L = []
    for y in lines:
        if L and y - L[-1][-1] <= 2:
            L[-1].append(y)
        else:
            L.append([y])
    cy = [(sum(l) / len(l), min(rows[y][1] for y in l), max(rows[y][2] for y in l)) for l in L if len(l) <= 4]
    # staves: groups of lines spaced < 22px (150 dpi)
    st = []
    for c in cy:
        if st and 8 < c[0] - st[-1][-1][0] < 20:
            st[-1].append(c)
        else:
            st.append([c])
    staves = [(s[0][0], s[-1][0], min(c[1] for c in s), max(c[2] for c in s)) for s in st if len(s) >= 4]
    info[p] = staves
    k = len(ns)
    if not staves:
        continue
    # split staves into k groups by largest gaps
    gaps = sorted(range(1, len(staves)), key=lambda i: staves[i][0] - staves[i - 1][1], reverse=True)[:k - 1]
    cuts = sorted(gaps)
    groups = []
    prev = 0
    for c in cuts + [len(staves)]:
        groups.append(staves[prev:c]); prev = c
    for n, g in zip(ns, groups):
        if not g:
            continue
        top = g[0][0]; bot = g[-1][1]
        sh = (g[0][1] - g[0][0]) or 40
        x0 = min(s[2] for s in g); x1 = max(s[3] for s in g)
        box = [x0 - 30, top - sh * 0.9, x1 + 25, bot + sh * 1.1]
        out[str(n)] = [p, [max(0, int(v * S)) for v in box]]
json.dump(out, open('/tmp/rp/auto.json', 'w'))
for p, ns in sorted(bypage.items()):
    print(p, ns, len(info.get(p, [])), [(int(a), int(b), int(c), int(d)) for a, b, c, d in info.get(p, [])][:8])
