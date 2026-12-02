# Descartes, *Excellent Compendium of Musick* (1653)

Traducción inglesa del *Musicae Compendium* (escrito en 1618, publicado en Utrecht en 1650), con las *Animadversions* de William Brouncker.

- `fuente/A35748-tcp.xml`: transcripción TEI de EEBO-TCP, tecleada y revisada (CC0 1.0).
- `texto/index.html`: texto íntegro en ortografía original, secciones originales, sin paginación. Cada párrafo tiene un identificador estable (`reader-p1`, `ch-2-p6`, `animadversions-p12`...; siempre en inglés).
- `figuras/svg/`: las 44 figuras redibujadas en SVG (generadas por `tools/figs_descartes.py`), con `meta.json`.
- `figuras/mei/`: los ejemplos musicales (figs. 11, 12, 19, 21, 29) en MEI, como en el impreso (`fig-N.mei`) y en transcripción moderna (`fig-N.moderno.mei`); se graban con Verovio (`tools/music_descartes.py`).
- `figuras/leyendas.json`: leyendas en inglés y castellano; `figuras/griego.json`: palabras griegas y traducción; `figuras/formulas.json`: reglas de Brouncker; `figuras/recortes.json`: recortes del facsímil por figura.
- `texto/facsimil/`: recortes del ejemplar de la Wellcome Collection (b30338293, Public Domain Mark) para la vista partida.
- `texto/figuras.json`: índice de figuras → página del PDF.

La web está en inglés por defecto, con versión en castellano seleccionable; el texto original no se traduce.

## Regenerar

```
python3 tools/tei2html.py descartes-compendium-1653/fuente/A35748-tcp.xml descartes-compendium-1653/texto/_fragmento.html descartes-compendium-1653/texto/figuras.json
python3 tools/figs_descartes.py descartes-compendium-1653/figuras/svg
python3 tools/music_descartes.py descartes-compendium-1653   # requiere: pip install verovio
python3 tools/build_texto.py descartes-compendium-1653 tools/texto_tpl.html
```

Los identificadores de párrafo dependen del orden del XML: no se debe editar `fuente/`, para que las anotaciones no pierdan su ancla.

## Alcance

La página reproduce solo el tratado de Descartes (portada, capítulos I–XIII e índice). El prólogo del editor, las *Animadversions* de Brouncker (con sus figuras 30–44 y la lámina del laúd) y la fe de erratas se omiten, pero siguen en `fuente/` y `figuras/`. Las erratas del impresor que afectan al tratado se aplican desde `erratas.json`, con nota al pie que da la lectura original.
