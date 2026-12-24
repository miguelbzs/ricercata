"""Ejemplos musicales del Traité de l'harmonie (1722) en MEI, grabados con Verovio.

Cada ejemplo se escribe a mano en <libro>/figuras/musica/fig-N.txt, en un formato breve que este
programa convierte en dos codificaciones MEI (figuras/mei/):
  fig-N.mei          como en el impreso: cabezas en rombo, plicas centradas, cifrado encima del bajo
  fig-N.moderno.mei  transcripción moderna: cabezas modernas, claves de sol y fa, cifrado debajo
y las graba con Verovio en figuras/svg/fig-N.svg y fig-N.moderno.svg.

Formato de fig-N.txt
  # comentario
  meter 3                      indicación de compás tal como se imprime (3, 2, 4, 6, 3/2, C…); opcional
  staff <n> <clave> [key=2#|1b] [label=texto] [meter=…]
                               clave: G1 G2 C1 C2 C3 C4 F3 F4 (letra y línea), como en el impreso
  inline                       figura pequeña dentro de una línea de texto
  <n>: fichas separadas por espacios; «|» separa compases (o «||» doble barra, «|.» final, «|i» invisible)
  pagebreak/sb entre líneas «sb» parte el sistema en ese compás (se escribe como ficha «sb» al comienzo)
Fichas
  nota      c5/2  (letra, alteración opcional # b n x, octava; /duración 0=breve 1 2 4 8 16; «.» puntillo)
            la duración se hereda de la ficha anterior si no se escribe
  acorde    <c5 e5 g5>/1
  silencio  r/2      espacio invisible  s/2
  añadidos  ~ ligadura al siguiente   ( ) ligado   ^ v plica arriba/abajo
            {7} {6/4} {x6} cifrado (x o # = sostenido, b = bemol, n = becuadro)
            "A" texto encima   _"Basse fondamentale." texto debajo   ="+" adorno encima
  [ ... ]   barra de corcheas (fichas sueltas «[» y «]»)
Las alteraciones de la armadura se añaden como accid.ges.
Uso: python3 tools/music_rameau.py <carpeta del libro> [N …]
"""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from vrv_mensural import render

BOOK = sys.argv[1]
ONLY = set(sys.argv[2:])
SRC = os.path.join(BOOK, "figuras", "musica")
MEI_DIR = os.path.join(BOOK, "figuras", "mei")
SVG_DIR = os.path.join(BOOK, "figuras", "svg")
os.makedirs(MEI_DIR, exist_ok=True)

HEAD = ('<?xml version="1.0" encoding="UTF-8"?>\n<mei xmlns="http://www.music-encoding.org/ns/mei" meiversion="5.0">'
        '<meiHead><fileDesc><titleStmt><title>{t}</title></titleStmt><pubStmt><availability>CC0</availability></pubStmt>'
        '<sourceDesc><source><bibl>Jean-Philippe Rameau, Traité de l’harmonie réduite à ses principes naturels, Paris, '
        'Ballard, 1722 (Internet Archive, traitdelharmonie00rame)</bibl></source></sourceDesc></fileDesc></meiHead>'
        '<music><body><mdiv><score>')
TAIL = '</score></mdiv></body></music></mei>'
ACC = {"#": "s", "x": "s", "b": "f", "n": "n"}
FIG = {"#": "♯", "x": "♯", "b": "♭", "n": "♮"}  # «5%» = 5 tachado (quinta falsa), glifo SMuFL figbass5Raised3
ORDER_S = "fcgdaeb"
ORDER_F = "beadgcf"

TOK = re.compile(r'''
  (?P<bar>\|\||\|\.|\|i|\|)
 |(?P<beam>[\[\]])
 |(?P<sb>sb)\b
 |(?P<clef>![CFG]\d|!m\d+|!k\d[#b])
 |(?P<sd>\$[^\s]+)
 |(?P<ev>(?:o:)?(?:<[^>]*>|[a-grs](?:[#bnx]?\d)?)(?:/\d+)?\.{0,2}(?:~|\(|\)|\^|v|_?\{[^}]*\}|_?"[^"]*"|="[^"]*")*)
''', re.X)


def parse_ev(s):
    origonly = s.startswith("o:")
    s = s[2:] if origonly else s
    m = re.match(r'(<[^>]*>|[a-grs](?:[#bnx]?\d)?)(/\d+)?(\.{0,2})(.*)$', s)
    head, dur, dots, rest = m.groups()
    ev = {"dur": int(dur[1:]) if dur else None, "dots": len(dots), "tie": False, "slur": [], "stem": None,
          "fig": None, "dirs": [], "origonly": origonly}
    if head.startswith("<"):
        ev["kind"] = "chord"
        ev["notes"] = head[1:-1].split()
    elif head[0] in "rs":
        ev["kind"] = "rest" if head[0] == "r" else "space"
    else:
        ev["kind"] = "note"
        ev["notes"] = [head]
    for a in re.findall(r'~|\(|\)|\^|v|_?\{[^}]*\}|_?"[^"]*"|="[^"]*"', rest):
        if a == "~":
            ev["tie"] = True
        elif a in "()":
            ev["slur"].append(a)
        elif a == "^":
            ev["stem"] = "up"
        elif a == "v":
            ev["stem"] = "down"
        elif a.startswith("{"):
            ev["fig"], ev["figpl"] = a[1:-1], "above"
        elif a.startswith("_{"):
            ev["fig"], ev["figpl"] = a[2:-1], "below"
        elif a.startswith("_"):
            ev["dirs"].append(("below", a[2:-1], "normal"))
        elif a.startswith("="):
            ev["dirs"].append(("above", a[2:-1], "orn"))
        else:
            ev["dirs"].append(("above", a[1:-1], "normal"))
    return ev


def keyinfo(key):
    if not key or key == "0":
        return "0", {}
    n, t = int(key[:-1]), key[-1]
    if t == "#":
        return f"{n}s", {p: "s" for p in ORDER_S[:n]}
    return f"{n}f", {p: "f" for p in ORDER_F[:n]}


def parse(path):
    fig = {"staves": [], "music": {}, "meter": None, "inline": False, "title": ""}
    for line in open(path):
        line = line.split("#", 1)[0] if line.lstrip().startswith("#") else line
        line = line.rstrip("\n")
        if not line.strip():
            continue
        if line.startswith("meter "):
            fig["meter"] = line.split(None, 1)[1].strip()
        elif line.startswith("title "):
            fig["title"] = line.split(None, 1)[1].strip()
        elif line.strip() == "inline":
            fig["inline"] = True
        elif line.startswith("staff "):
            parts = re.findall(r'\w+="[^"]*"|\S+', line)
            st = {"n": parts[1], "clef": parts[2], "key": "0", "label": "", "abbr": "", "meter": None}
            for p in parts[3:]:
                k, _, v = p.partition("=")
                st[k] = v.strip('"')
            fig["staves"].append(st)
        else:
            n, _, body = line.partition(":")
            fig["music"].setdefault(n.strip(), []).append(body)
    # tokenización por pentagrama: lista de compases
    for st in fig["staves"]:
      st["layers"] = []
      keys = [k for k in fig["music"] if k == st["n"] or k.startswith(st["n"] + ".")]
      for key in sorted(keys):
          body = " ".join(fig["music"][key])
          measures = [[]]
          bars = []
          sbs = set()
          dur = 1
          for m in TOK.finditer(body):
              if m.group("bar"):
                  bars.append(m.group("bar"))
                  measures.append([])
              elif m.group("beam"):
                  measures[-1].append(("beam", m.group("beam")))
              elif m.group("clef"):
                  measures[-1].append(("clef", m.group("clef")[1:]))
              elif m.group("sd"):
                  measures[-1].append(("sd", m.group("sd")[1:]))
              elif m.group("sb"):
                  sbs.add(len(measures) - 1)
              else:
                  ev = parse_ev(m.group("ev"))
                  if ev["dur"] is None:
                      ev["dur"] = dur
                  dur = ev["dur"]
                  measures[-1].append(("ev", ev))
          if not measures[-1]:
              measures.pop()
          st["layers"].append((measures, bars, sbs))
      st["measures"], st["bars"], st["sbs"] = st["layers"][0]
    return fig


CLEF_MOD = {"G1": ("G", 2), "G2": ("G", 2), "C1": ("G", 2), "C2": ("G", 2), "C3": ("C", 3), "C4": ("C", 4),
            "F3": ("F", 4), "F4": ("F", 4), "F5": ("F", 4)}


def _balanced(svg, start):
    """fin del <g …> que empieza en start (cuenta <g y </g>)."""
    depth = 0
    for m in re.finditer(r'<g[\s>]|</g>', svg[start:]):
        depth += 1 if m.group(0) != "</g>" else -1
        if depth == 0:
            return start + m.end()
    return len(svg)


def drop_courtesy(svg):
    """Quita armaduras, claves e indicaciones de compás de cortesía al final de cada sistema."""
    starts = [m.start() for m in re.finditer(r'<g id="[^"]+" class="system">', svg)]
    for st in reversed(starts):
        en = _balanced(svg, st)
        sysg = svg[st:en]
        bars = [float(x) for x in re.findall(r'class="barLine[^"]*">\s*<path d="M(-?[\d.]+)', sysg)]
        if not bars:
            continue
        xmax = max(bars)
        cuts = []
        for m in re.finditer(r'<g id="[^"]+" class="(?:keySig|clef|meterSig)"', sysg):
            e = _balanced(sysg, m.start())
            xs = re.findall(r'translate\((-?[\d.]+),', sysg[m.start():e])
            if xs and float(xs[0]) > xmax:
                cuts.append((m.start(), e))
        for c0, c1 in reversed(cuts):
            sysg = sysg[:c0] + sysg[c1:]
        svg = svg[:st] + sysg + svg[en:]
    return svg


def lb(t):
    """texto de rótulo; «/» parte la línea"""
    return "<lb/>".join(html.escape(x) for x in t.split("/"))


def to_mei(fig, n, orig):
    ids = [0]
    controls_all = {}

    def nid():
        ids[0] += 1
        return f"f{n}{'o' if orig else 'm'}{ids[0]}"

    sds = []
    for st in fig["staves"]:
        shape, line = (st["clef"][0], int(st["clef"][1])) if orig else CLEF_MOD[st["clef"]]
        ks, _ = keyinfo(st["key"])
        lab = f'<label>{lb(st["label"])}</label>' if st["label"] else ""
        lab += f'<labelAbbr>{lb(st["abbr"])}</labelAbbr>' if st["abbr"] else ""
        mt = (st.get("meter") or fig["meter"]) if orig else (st.get("mmeter") or st.get("meter") or fig.get("mmeter") or fig["meter"])
        mattr = ""
        if mt:
            if mt == "C":
                mattr = ' meter.sym="common"'
            elif "/" in mt:
                a, b = mt.split("/")
                mattr = f' meter.count="{a}" meter.unit="{b}"'
            else:
                mattr = f' meter.count="{mt}" meter.unit="4" meter.form="num"'
        cv = ' clef.visible="false"' if orig and st.get("hideclef") else ""
        sds.append(f'<staffDef n="{st["n"]}" lines="5" clef.shape="{shape}" clef.line="{line}"{cv} keysig="{ks}"{mattr}>{lab}</staffDef>')
    sym = "bracket" if len(fig["staves"]) > 1 else "none"
    score_def = f'<scoreDef><staffGrp symbol="{sym}" bar.thru="false">{"".join(sds)}</staffGrp></scoreDef>'
    nmeas = max(len(st["measures"]) for st in fig["staves"])
    out = []
    pending_ties = {}
    slur_open = {}
    for mi in range(nmeas):
        if not orig:
            allitems = [it for st in fig["staves"] for (lm, _, _) in st["layers"] if mi < len(lm) for it in lm[mi]]
            if allitems and all(k in ("clef", "sd") or (k == "ev" and v.get("origonly")) for k, v in allitems):
                continue
        staves_xml = []
        controls = []
        right = None
        for st in fig["staves"]:
            _, keymap = keyinfo(st["key"])
            layers_xml = []
            for li, (lmeas, lbars, _) in enumerate(st["layers"]):
                items = lmeas[mi] if mi < len(lmeas) else []
                if mi < len(st["bars"]):
                    b = st["bars"][mi]
                    right = {"||": "dbl", "|.": "end", "|i": "invis", "|": None}[b] if right is None else right
                layer = []
                last_id = None
                for kind, it in items:
                    if kind == "clef":
                        if orig and it[0] == "m":
                            layer.append(f'<meterSig count="{it[1:]}" unit="4" form="num"/>')
                        elif orig and it[0] == "k":
                            layer.append(f'<keySig sig="{keyinfo(it[1:])[0]}"/>')
                        elif orig:
                            layer.append(f'<clef shape="{it[0]}" line="{it[1]}"/>')
                        continue
                    if kind == "sd":
                        continue
                    if kind == "ev" and it.get("origonly") and not orig:
                        continue
                    if kind == "beam":
                        layer.append("<beam>" if it == "[" else "</beam>")
                        continue
                    ev = it
                    eid = nid()
                    dots = f' dots="{ev["dots"]}"' if ev["dots"] else ""
                    if ev["kind"] in ("rest", "space"):
                        tag = "rest" if ev["kind"] == "rest" else "space"
                        layer.append(f'<{tag} xml:id="{eid}" dur="{ev["dur"]}"{dots}/>')
                    else:
                        notes_xml = []
                        for k, p in enumerate(ev["notes"]):
                            mm = re.match(r'([a-g])([#bnx]?)(\d)', p)
                            pn, acc, octv = mm.groups()
                            a = ""
                            if acc:
                                a = f' accid="{ACC[acc]}"'
                            elif pn in keymap:
                                a = f' accid.ges="{keymap[pn]}"'
                            ndid = eid if ev["kind"] == "note" else f"{eid}n{k}"
                            head = ' head.shape="diamond"' if orig else ""
                            stem = f' stem.dir="{ev["stem"]}"' if ev["stem"] and ev["kind"] == "note" else ""
                            d = f' dur="{ev["dur"]}"{dots}' if ev["kind"] == "note" else ""
                            if ev["dur"] == 0:
                                d = d.replace('dur="0"', 'dur="breve"')
                            tie_key = (st["n"], pn, octv)
                            if tie_key in pending_ties:
                                controls.append(f'<tie startid="#{pending_ties.pop(tie_key)}" endid="#{ndid}"/>')
                            if ev["tie"]:
                                pending_ties[tie_key] = ndid
                            notes_xml.append(f'<note xml:id="{ndid}" pname="{pn}" oct="{octv}"{d}{a}{head}{stem}/>')
                        if ev["kind"] == "chord":
                            stem = f' stem.dir="{ev["stem"]}"' if ev["stem"] else ""
                            dur = "breve" if ev["dur"] == 0 else ev["dur"]
                            layer.append(f'<chord xml:id="{eid}" dur="{dur}"{dots}{stem}>{"".join(notes_xml)}</chord>')
                        else:
                            layer.append(notes_xml[0])
                    for s in ev["slur"]:
                        if s == "(":
                            slur_open[st["n"]] = eid
                        elif st["n"] in slur_open:
                            controls.append(f'<slur startid="#{slur_open.pop(st["n"])}" endid="#{eid}"/>')
                    if ev["fig"]:
                        fs = "".join(f"<f>{html.escape(''.join(FIG.get(c, c) for c in f.replace('5%', '\uea5a')))}</f>" for f in ev["fig"].split("/"))
                        place = f' place="{ev["figpl"]}"' if orig else ' place="below"'
                        controls.append(f'<harm staff="{st["n"]}" startid="#{eid}"{place}><fb>{fs}</fb></harm>')
                    for pl, t, sty in ev["dirs"]:
                        t = html.escape(t)
                        if sty == "orn":
                            controls.append(f'<dir staff="{st["n"]}" startid="#{eid}" place="above"><rend fontsize="small">{t}</rend></dir>')
                        else:
                            fs = "italic" if len(t) > 3 else "normal"
                            controls.append(f'<dir staff="{st["n"]}" startid="#{eid}" place="{pl}"><rend fontstyle="{fs}">{t}</rend></dir>')
                    last_id = eid
                if not layer:
                    layer.append('<mSpace/>')
                if li == 0 or items:
                    layers_xml.append(f'<layer n="{li + 1}">{"".join(layer)}</layer>')
            staves_xml.append(f'<staff n="{st["n"]}">{"".join(layers_xml)}</staff>')
        sb = "<sb/>" if any(mi in st["sbs"] for st in fig["staves"]) and mi > 0 else ""
        sdx = ""
        sdefs_m = []
        for st in fig["staves"]:
            items0 = st["measures"][mi] if mi < len(st["measures"]) else []
            for kind, it in items0:
                if kind == "sd":
                    kv = dict(x.split("=") for x in it.split(","))
                    a = ""
                    mtv = kv.get("o") if orig else kv.get("m")
                    if mtv:
                        if "/" in mtv:
                            c, u = mtv.split("/"); a += f' meter.count="{c}" meter.unit="{u}"'
                        else:
                            a += f' meter.count="{mtv}" meter.unit="4" meter.form="num"'
                    if "k" in kv and not orig:
                        a += f' keysig="{keyinfo(kv["k"])[0]}"'
                    if a:
                        sdefs_m.append(f'<staffDef n="{st["n"]}"{a}/>')
        if sdefs_m:
            sdx = f'<scoreDef><staffGrp>{"".join(sdefs_m)}</staffGrp></scoreDef>'
        if orig and sb and any(st.get("hideclef") for st in fig["staves"]):
            sdefs = "".join(f'<staffDef n="{st["n"]}"><clef shape="{st["clef"][0]}" line="{st["clef"][1]}" visible="false"/>'
                            f'<keySig sig="0"/></staffDef>' for st in fig["staves"] if st.get("hideclef"))
            sb = "<sb/>" + f"<scoreDef><staffGrp>{sdefs}</staffGrp></scoreDef>"
        sb += sdx
        r = f' right="{right}"' if right else ""
        out.append(f'{sb}<measure n="{mi + 1}"{r}>{"".join(staves_xml)}{"".join(controls)}</measure>')
    return HEAD.format(t=f"Fig. {n}") + score_def + "<section>" + "".join(out) + "</section>" + TAIL


def main():
    meta_p = os.path.join(SVG_DIR, "meta.json")
    meta = json.load(open(meta_p))
    done = []
    for f in sorted(os.listdir(SRC), key=lambda x: int(re.sub(r"\D", "", x) or 0)):
        m = re.match(r"fig-(\d+)\.txt$", f)
        if not m or (ONLY and m.group(1) not in ONLY):
            continue
        n = m.group(1)
        fig = parse(os.path.join(SRC, f))
        orig, mod = to_mei(fig, n, True), to_mei(fig, n, False)
        open(os.path.join(MEI_DIR, f"fig-{n}.mei"), "w").write(orig)
        open(os.path.join(MEI_DIR, f"fig-{n}.moderno.mei"), "w").write(mod)
        so = drop_courtesy(render(orig, original=True))
        sm = drop_courtesy(render(mod, original=False))
        cls = "fig vrv inl" if fig["inline"] else "fig vrv"
        so = re.sub(r'<svg ', f'<svg class="{cls}" role="img" aria-label="Fig. {n}" ', so, count=1)
        sm = re.sub(r'<svg ', f'<svg class="fig vrv modern" role="img" aria-label="Fig. {n}, modern transcription" ', sm, count=1)
        open(os.path.join(SVG_DIR, f"fig-{n}.svg"), "w").write(so)
        open(os.path.join(SVG_DIR, f"fig-{n}.moderno.svg"), "w").write(sm)
        meta.setdefault(n, {})["mode"] = "inline" if fig["inline"] else "block"
        meta[n]["modern"] = True
        meta[n]["engraver"] = "verovio"
        done.append(n)
    json.dump(meta, open(meta_p, "w"), ensure_ascii=False, indent=1)
    print("ok", done)


if __name__ == "__main__":
    main()
