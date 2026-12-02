"""Limpieza automática del OCR (Tesseract fra) antes de la revisión a mano.

- une las palabras partidas a final de línea;
- resuelve la ſ larga leída como «f» con un léxico de frecuencias del francés (wordfreq),
  conservando las grafías antiguas que el léxico conoce;
- marca con ⟦…⟧ las palabras ambiguas (font/sont, fait/sait…) para mirarlas en el facsímil.
Uso: python3 norm.py ocr/p-NNN.txt
"""
import re, sys, itertools
from wordfreq import zipf_frequency as z

AMBIG = {"font", "sont", "fait", "sait", "fond", "son", "fon", "fin", "sin", "foi", "soi", "fois", "sois",
         "fer", "ser", "fur", "sur", "fi", "si", "feu", "seu"}
FIX = {"eft": "est", "Eft": "Est", "c'eft": "c'est", "qu'eft": "qu'est", "&c": "&c"}


def best(w):
    if "f" not in w and "F" not in w:
        return w
    low = w.lower()
    pos = [i for i, c in enumerate(low) if c == "f"]
    if len(pos) > 5:
        return w
    cands = []
    for mask in itertools.product((0, 1), repeat=len(pos)):
        s = list(w)
        for p, m in zip(pos, mask):
            if m:
                if s[p] == "F":
                    continue  # las mayúsculas nunca son ſ
                s[p] = "s"
        v = "".join(s)
        cands.append((z(v.lower(), "fr"), sum(mask) == 0, v))
    base = z(low, "fr")
    sc, _, v = max(cands, key=lambda c: (c[0], c[1]))
    if sc == 0:
        # desconocida: ſ casi siempre ante t, c, p, q, ç, y la doble ſſ entre vocales
        v = re.sub(r"(?<=[a-zàâéèêëîïôûù])ff(?=[aeiouéèêàâ])", "ss", w)
        v = re.sub(r"f(?=[tcpqç])", "s", v)
        return v
    if v.lower() != low and base > 0 and sc - base < 0.6:
        return "⟦" + v + "|" + w + "⟧"
    return v


def clean(t):
    t = t.replace("ſ", "s").replace("’", "'").replace("ﬁ", "fi").replace("ﬂ", "fl")
    t = re.sub(r"(\w)[-¬]\s*\n\s*(\w+)([,.;:!?]?)", r"\1\2\3\n", t)
    out = []
    for tok in re.split(r"(\W+)", t):
        if tok and re.fullmatch(r"\w+", tok):
            tok = FIX.get(tok, best(tok))
        out.append(tok)
    s = "".join(out)
    s = re.sub(r"\b([cdlnqsj])'eft\b", r"\1'est", s)
    return s


if __name__ == "__main__":
    print(clean(open(sys.argv[1]).read()))
