# Descartes, *Excellent Compendium of Musick* (1653)

Traducción inglesa del *Musicae Compendium* (escrito en 1618, publicado en Utrecht en 1650), con las *Animadversions* de William Brouncker.

- `fuente/A35748-tcp.xml`: transcripción TEI de EEBO-TCP, tecleada y revisada (CC0 1.0).
- `texto/index.html`: texto íntegro en ortografía original, secciones originales, sin paginación. Cada párrafo tiene un identificador estable (`reader-p1`, `ch-2-p6`, `animadversions-p12`...; siempre en inglés).
- `figuras/svg/`: las figuras del tratado redibujadas en SVG (`tools/figs_descartes.py`) y los ejemplos musicales grabados con Verovio (`tools/music_descartes.py`), con `meta.json`.
- `figuras/mei/`: los ejemplos musicales (figs. 11, 12, 19, 21, 29) en MEI, como en el impreso (`fig-N.mei`) y en transcripción moderna (`fig-N.moderno.mei`); se graban con Verovio (`tools/music_descartes.py`).
- `figuras/leyendas.json`: leyendas en inglés y castellano; `figuras/recortes.json`: recortes del facsímil por figura.
- `texto/facsimil/`: recortes del ejemplar de la Wellcome Collection (b30338293, Public Domain Mark) para la vista partida.
- `texto/figuras.json`: índice de figuras → página del PDF.
- `anotaciones/anotaciones.json`: marcas de anotación (párrafo, cita literal, concepto, clase, nota en/es; figuras marcadas). Anotados: caps. I–XIII. Las explicaciones están en `../conceptos/<id>.json`.
- `anotaciones/index.html`: el texto con las marcas y el panel de conceptos.
- `sintesis/sintesis.html`: la síntesis de los caps. I–XIII (fuente en/es); `sintesis/figuras/`: esquemas propios; `sintesis/index.html`: la página publicada.

La web está en inglés por defecto, con versión en castellano seleccionable; el texto original no se traduce.

## Regenerar

```
D=descartes-compendium-1653
python3 tools/recortes.py $D <facsímil.pdf>          # recortes de figuras y portada
python3 tools/figs_descartes.py $D/figuras/svg
python3 tools/music_descartes.py $D                   # requiere: pip install verovio
python3 tools/tei2html.py $D/fuente/A35748-tcp.xml $D/texto/_fragmento.html $D/texto/figuras.json
python3 tools/revisar_figuras.py $D/figuras/svg            # debe decir «sin solapamientos»
python3 tools/build_texto.py $D tools/texto_tpl.html
python3 tools/figs_conceptos.py                       # figuras explicativas de conceptos/
python3 tools/build_anotaciones.py $D                 # comprueba las citas y monta anotaciones/index.html
python3 tools/figs_sintesis.py && python3 tools/build_sintesis.py $D   # síntesis
```
