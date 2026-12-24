# Rameau 1722 · cómo seguir (estado al 24-12-2026)

Esta carpeta es de trabajo: **no se publica** y puede borrarse cuando el libro II esté publicado.
`texto/index.html` **no** se ha regenerado: la web sigue mostrando solo el libro I.

## Hecho

- **Libro II transcrito** (PDF 87–206): `trabajo/rev/p-087.txt … p-206.txt`, una página del PDF por archivo, revisadas contra el facsímil.
- **Capítulo VII reformado** del Suplemento (PDF 473–477) en `trabajo/rev/sup-ch7.txt`. Sustituye al cap. VII de 1722, que Rameau manda retirar («Pag. 64 jusqu’à la pag. 67, le Chap VII doit être retranché»).
- `trabajo/herramientas/concat_l2.py` une las páginas en `transcripcion/02-livre2.txt` y mete el capítulo reformado. El cap. VII original va a `transcripcion/omitido/`, que txt2html no lee. **Hay que corregir las rutas del script** (apuntan a `/home/claude/src/rameau/rev`) para que lean `trabajo/rev`.
- **Figuras 23–99**: los recortes están en `figuras/recortes.json` (el 28 y el 29 salen del Suplemento, PDF 474; el 30, de PDF 476).
  - Hay música en formato breve en `figuras/musica/fig-N.txt`, con MEI y SVG generados por `tools/music_rameau.py`; el formato está explicado al principio del script.
  - Los guidons (44 y 65) los dibuja `tools/figs_rameau.py`.
  - Las leyendas en/es las genera `tools/leyendas_rameau_l2.py`.
  - La numeración ya incluye la figura nueva 30 del capítulo reformado; las antiguas 30–98 pasaron a 31–99.
- **Lecturas aproximadas** (lo dicen sus leyendas): figs. 63, 67–73, 76, 77 y 78–94, que son los ejemplos de compás y de danzas, y la 99. Si hay tiempo, conviene releerlas con más zoom.
- `build.json` ya tiene la navegación b2 / b2-ch-1…29.

## Pendiente del libro II, en este orden

1. **Comprobar las figuras renumeradas.** Ejecutar `trabajo/herramientas/rv.sh 28 29 30 31 43 44 64 65`; el script genera una hoja de revisión en /tmp/rv.png con el recorte, el original y la versión moderna. La 30 es nueva y se leyó deprisa: revisarla contra el PDF 476.
2. **Erratas del Suplemento para el libro II** (PDF 471, al pie, hasta 481). La lista está en el OCR `trabajo/suplemento/s4NN.txt`, y conviene leerla siempre en la imagen. Se anotan en `erratas.json`, con el formato de las del libro I (`para`, `find`, `replace`, `page`, `line`, o `note_en`/`note_es`; `<br>` para «nouvel alinea»). Contenido conocido:
   - p. 52: «les Chap. XIX. XX. XXIV. & XXV.» → «les Chap. XVIII, XIX & XXI».
   - p. 53, l. 7: «(toute la piéce de Musique étant fondée sur lui,)», entre comas o paréntesis.
   - p. 54: nuevo párrafo en «Nous devons avoir déja».
   - p. 55: suprimir «Que leur extremitez aiment naturellement à se porter vers la partie qui approche le plus de leur être; de sorte».
   - p. 56: sustituir «La septiéme qui provient…» por un texto largo; ver s472.
   - p. 57 y p. 62: nueva disposición de los ejemplos (figs. 23 y 27). Solo cambian los rótulos: «Notte sensible ou Diss. maj. formée de la Tierce majeure de la Dominante», «Notte Tonique ou Finale».
   - p. 58: el 6 con sostenido debe ir barrado (en toda la obra).
   - Citas al pie de p. 58–59: «cap. 51, f. 251»; p. 59: «cap. 52», «Chap. III». Quitar la parte superior del ejemplo de p. 59 (fig. 25).
   - p. 64–67: capítulo VII, **ya hecho**.
   - p. 70: penúltimo párrafo. p. 71: **el ejemplo «Exemple du tout» se sustituye entero** (fig. 32): rehacer `fig-32.txt` a partir de PDF 478.
   - p. 72: suprimir el párrafo 8.º. p. 75: quitar la parte superior del ejemplo (fig. 33?). p. 76: cifrado 9/4 → 4/2 en A.
   - Correcciones en p. 77, 78 y 80 (segundo pentagrama), 81, 85, 86 y 87 (guidons), y en p. 88 (primera parte del ejemplo).
   - p. 90: añadir una frase. p. 92: cambios en el texto y **un pasaje nuevo con ejemplo** antes del último párrafo, lo que supone una figura nueva y renumerar otra vez.
   - Siguen p. 95, 97, 98, 113, 116–118, 121–122, 124, 127–128, 130 y 134–139.
   - p. 145, 147 y 149–150: **el capítulo XXIV (p. 157) debe ir entre los capítulos de las p. 149 y 150**.
   - Siguen p. 150–152 y 157–158 (ejemplo), hasta PDF 481. Leerlo todo.
   - Cada figura nueva o rehecha cambia la numeración. Para renumerar se usó un script ad hoc: mover los archivos fig-N de `musica`, `mei`, `svg` y `texto/facsimil`, y actualizar las claves de `recortes.json`, `leyendas.json` y `svg/meta.json`.
3. **Montar y revisar.** `python3 tools/txt2html.py rameau-traite-1722`, luego `python3 tools/build_texto.py rameau-traite-1722 tools/texto_tpl.html`. Después, `python3 tools/revisar_figuras.py rameau-traite-1722/figuras/svg --png /tmp/revision` hasta que diga «sin solapamientos»; las leyendas largas de las figs. 95–97 pueden solaparse. Hacer capturas.
4. **Metadatos.** En `metadata.json`, `stages.text` debe decir «Books I–II»; actualizar el README del libro, citando el capítulo VII reformado y las lecturas aproximadas.
5. **Publicar.** Commit y push, y republicar el artefacto del texto de Rameau.

## Después

- **Libros III y IV.** Libro III ≈ PDF 207–402; libro IV ≈ PDF 403–470. Se sigue el mismo procedimiento:
  1. OCR con `trabajo/herramientas/ocr.sh`.
  2. Revisión página a página con `pg.py N`.
  3. Figuras: `aid.py N clave…`, que pinta los nombres de las notas en cada línea; `zf.py` para zoom.
  4. Erratas del Suplemento.
- **Zarlino 1558, primera edición, empezando por la Parte I.** Facsímil en archive.org `leistitutionihar00zarl`; OCR `ita`. Carpeta prevista: `zarlino-istitutioni-1558`. Añadirlo al array `BOOKS` de `index.html`.

## Rutas que hay que recrear en una sesión nueva

- PDF: descargar `https://archive.org/download/traitdelharmonie00rame/traitdelharmonie00rame.pdf`; si da error 500, reintentar.
- Los scripts de `trabajo/herramientas` suponen `/home/claude/src/rameau/rameau.pdf`, las páginas a 300 ppp en `/tmp/rp/hNNN.png` (`pdftoppm -r 300 -gray -png -singlefile`) y el repo en `/home/claude/ricercata`.
