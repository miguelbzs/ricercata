# Rameau, *Traité de l’harmonie reduite à ses principes naturels* (París, 1722)

Primera edición (Jean-Baptiste-Christophe Ballard, 1722), en francés. Dominio público.

Se publica **libro a libro**. Publicado: portada, prefacio, índice de materias y **libro I** (caps. I–XI, 22 figuras). Pendiente: libros II, III y IV (con varios cientos de ejemplos musicales, que irán en MEI) y la sección propia del *Supplément* (capítulos reescritos y tabla de sostenidos y bemoles).

## Fuentes

- **Facsímil**: Internet Archive `traitdelharmonie00rame` (Music Library, University of North Carolina at Chapel Hill), PDF de 494 páginas. Página del PDF = página impresa + 38 en el libro I (p. 1 → PDF 39).
- **Transcripción**: no hay ninguna tecleada y libre (TCP no tiene el original francés; las traducciones inglesas del s. XVIII solo traducen el libro III; la de Gossett, 1971, tiene derechos; la del TFM de Indiana es © de la universidad). Se hizo un OCR nuevo (Tesseract `fra`, 300 ppp), más limpio que el de Archive.org, y se revisó cada página contra el facsímil.
- `fuente/ocr/p-NNN.txt`: el OCR en bruto, sin tocar (páginas del PDF 7–86).
- `transcripcion/*.txt`: la transcripción revisada, en el formato de `tools/txt2html.py` (marcas `@sec`, `@pb`, `@note`, `@fig`…). Es el texto de referencia: los identificadores de párrafo dependen de su orden.

## Criterios

- Ortografía, acentos y puntuación de 1722; ſ larga como *s*; se unen las palabras partidas a final de línea; se conservan las cursivas.
- Notas del autor (`*`, `a`, `b`…) tras el párrafo que las llama.
- Se omiten el privilegio y el catálogo de Ballard.
- **Erratas**: el *Supplément* de Rameau (PDF 471–488) corrige páginas concretas. Las del libro I están aplicadas en `erratas.json` con su nota; las figuras corregidas (p. 3 y p. 22) se dibujan en su forma corregida y la leyenda lo dice. Algunas entradas solo añaden una nota (remisiones que el Suplemento manda poner al pie).
- **Figuras** (`tools/figs_rameau.py`): las cuerdas divididas de la fig. 2 se calculan; en las figs. 3–5 el grabado no guarda la proporción y se sigue su colocación (lo dice la leyenda).

## Regenerar

```
B=rameau-traite-1722
python3 tools/recortes.py $B <traitdelharmonie00rame.pdf>   # recortes de figuras y portada
python3 tools/figs_rameau.py $B/figuras/svg
python3 tools/revisar_figuras.py $B/figuras/svg               # debe decir «sin solapamientos»
python3 tools/txt2html.py $B                                  # transcripcion/ → texto/_fragmento.html y figuras.json
python3 tools/build_texto.py $B tools/texto_tpl.html
```

Para un libro nuevo: OCR de las páginas (`tesseract p-NNN.png fuente/ocr/p-NNN -l fra`), limpieza previa con `tools/ocr_limpiar.py` (une palabras partidas y resuelve la ſ leída como *f* con un léxico; marca ⟦…⟧ las dudosas) y revisión página a página contra el facsímil en `transcripcion/`.
