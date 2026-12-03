# Ricercata

*Music theory from its sources* · *La teoría musical desde sus fuentes*. El nombre es un homenaje a la *Musica ricercata* de Ligeti: música buscada.

Web: https://miguelbzs.github.io/ricercata/ (GitHub Pages desde `main`, raíz).

## Método

1. **Texto base**: de dominio público, íntegro y original.
2. **Anotación**: extracción de conceptos, relaciones y ejemplos.
3. **Síntesis**: la información esencial del texto, ordenada.
4. **Exploración**: comparación de una misma idea tratada en diferentes textos.

## Estructura

Una carpeta por texto, con la misma organización:

```
<autor>-<obra>-<año>/
  build.json        lo propio del libro para build_texto.py (secciones omitidas, navegación, origen de las erratas…)
  criterios.html    criterios de edición (en/es) del pie de la página
  transcripcion/    transcripción revisada (si no hay una tecleada como la de TCP), en el formato de tools/txt2html.py
  metadata.json     ficha bibliográfica (autor, obra, fechas, edición, traductor, facsímil, transcripción, derechos, portada)
  erratas.json      erratas del impresor aplicadas al texto, con nota al pie
  fuente/           transcripción de origen, sin modificar
  figuras/          figuras redibujadas (svg/), ejemplos musicales (mei/), leyendas en/es, recortes del facsímil
  portada/          miniatura de la portada original, recortada al papel
  texto/            página publicada (index.html) y recortes del facsímil para la vista partida
  anotaciones/      anotaciones.json (marcas sobre el texto) y la página publicada (index.html)
  sintesis/         sintesis.html (fuente en/es de la síntesis), figuras/ propias y la página publicada (index.html)
conceptos/          un archivo por concepto (<id>.json, id en inglés actual), con una sección por texto; figuras/ explicativas
bibliografia.json   estudios citados en las explicaciones
tools/              scripts de conversión y plantilla de la página
logo/               logo e icono
index.html          portada del sitio
```

## Textos

| Carpeta | Obra | Fuente |
|---|---|---|
| `descartes-compendium-1653` | Descartes, *Musicae Compendium* (1618), en la traducción inglesa de Londres, 1653 | EEBO-TCP A35748 (CC0); facsímil Wellcome Collection b30338293 (Public Domain Mark) |
| `rameau-traite-1722` | Rameau, *Traité de l’harmonie* (París, 1722), primera edición; publicado hasta ahora: prefacio, índice y libro I | OCR propio revisado contra el facsímil; facsímil Internet Archive traitdelharmonie00rame (UNC Chapel Hill) |

## Convenciones

- La web está en inglés por defecto, con versión en castellano seleccionable. El texto original no se traduce.
- Los identificadores de párrafo están siempre en inglés (`ch-2-p6`) y son estables: no se edita `fuente/`.
- Tipografía: Noto Serif (texto) y Noto Sans condensada (títulos); fondo `#F2F0EF`, acento carmín `#9e1b24`.
- Anotaciones: el resaltado carmín claro nombra un concepto central; el subrayado carmín marca lo que lo define, explica o relaciona. Cada marca lleva su clase (definición, axioma, proposición, relación, ejemplo). Solo se marcan las apariciones sustantivas.
- La explicación del panel de anotaciones es la sección del autor en `conceptos/<id>.json`: la misma que mostrará la página del concepto. Se apoya en estudios especializados, citados al final de cada explicación (claves de `bibliografia.json`), nunca en fuentes sin autor.

- Buscador de la portada: busca en textos (autor, obra, edición, fechas) y en conceptos (nombre, término del autor, término latino y explicación). Tras cambiar conceptos o anotaciones, regenerar el índice con `python3 tools/build_indice.py` (escribe `indice.json`).
- Paleta de las anotaciones: rojo para definiciones y axiomas, azul para proposiciones y relaciones, gris para ejemplos.

## Síntesis

La síntesis (`<libro>/sintesis/`) reordena lo extraído en las anotaciones para leerlo de corrido, con tablas y esquemas nuevos. Se escribe en `sintesis.html`, en las dos lenguas, con marcas que resuelve el montaje: `<a data-p="ch-6-p7"></a>` (remisión al párrafo, se escribe «VI.7»), `<a data-c="fifth">` (concepto), `<a data-f="16">` (figura del tratado), `<a data-s="sepper1996">` (estudio, que entra en «Fuentes» solo si tiene enlace) y `<figure data-cfig="…">` / `<figure data-sfig="…">` (figura de concepto o propia). Para montarla:

```
python3 tools/figs_sintesis.py                        # esquemas propios de la síntesis
python3 tools/build_sintesis.py descartes-compendium-1653   # comprueba las remisiones y escribe sintesis/index.html
```

El enlace «Síntesis» del texto base y de las anotaciones aparece solo si existe `sintesis/sintesis.html`.

## Licencia

Textos originales: dominio público. Contenido propio (edición, anotaciones, explicaciones, figuras, logo): [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.es). Código: MIT. Detalles en `LICENSE.md`.

## Modo edición

Abre la página de anotaciones de un texto con `?editar` (p. ej. `…/descartes-compendium-1653/anotaciones/?editar`):

- Selecciona un pasaje y pulsa **+ Marcar pasaje**; haz clic en una marca para cambiar su tipo, estilo (subrayado o resaltado), concepto, palabra resaltada y notas, o para borrarla.
- En el panel, la explicación del concepto se edita directamente (párrafos con borde discontinuo); también el nombre, el término del autor y el latín. Se pueden crear conceptos nuevos desde el desplegable.
- El trabajo se guarda como borrador en el navegador. **Descargar cambios** baja `anotaciones.json` y las fichas `conceptos/<id>.json` modificadas: súbelas a GitHub (*Add file → Upload files*) en esas carpetas.
- Al subirlas, la acción `Reconstruir anotaciones` (`.github/workflows/reconstruir.yml`) regenera las páginas de anotaciones y el índice de búsqueda.
