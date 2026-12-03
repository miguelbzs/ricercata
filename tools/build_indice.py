"""Índice de búsqueda de la portada: conceptos de todos los textos anotados.

Uso: python3 tools/build_indice.py   → escribe indice.json en la raíz
Cada entrada: id del concepto, etiqueta en/es, autor y obra, término del autor, término latino,
texto llano de la explicación (en/es) y enlace al panel de anotaciones.
"""
import glob, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def plain(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


items = []
for f in sorted(glob.glob(f"{ROOT}/conceptos/*.json")):
    d = json.load(open(f))
    for book, sec in d["authors"].items():
        if not os.path.exists(f"{ROOT}/{book}/anotaciones/index.html"):
            continue
        meta = json.load(open(f"{ROOT}/{book}/metadata.json"))
        body = {lg: " ".join(plain(b[lg]) for b in sec["body"] if lg in b) for lg in ("en", "es")}
        items.append({
            "id": d["id"], "label": d["label"], "book": book,
            "author": sec.get("author", ""), "work": (meta.get("work") or {}).get("title", "") if isinstance(meta.get("work"), dict) else sec.get("work", ""),
            "term": sec.get("term", ""), "latin": sec.get("latin", ""),
            "text": body, "url": f"{book}/anotaciones/?c={d['id']}",
        })
json.dump({"concepts": items}, open(f"{ROOT}/indice.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(items), "conceptos →", f"{ROOT}/indice.json")
