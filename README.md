# Ricercata

*An online music theory encyclopedia* · *Una enciclopedia de teoría musical en línea*. El nombre es un homenaje a la *Musica ricercata* de Ligeti: música buscada.

Estudio de la armonía musical a partir de tratados clásicos de armonía y acústica, leídos como un libro de matemáticas: conceptos, axiomas, proposiciones, ejemplos y sus relaciones, siempre con la cita exacta del texto original.

## Método

1. **Texto base**: de dominio público, íntegro y original.
2. **Anotación**: extracción de conceptos, axiomas, relaciones y ejemplos.
3. **Síntesis**: la información esencial del texto, ordenada.
4. **Exploración**: comparación de una misma idea tratada en diferentes textos.

Cada texto lleva un `metadata.json` con la misma ficha (autor, obra, fechas, edición consultada, traductor, facsímil, transcripción, derechos, portada) y una `portada/portada.jpg` recortada al papel.

## Flujo de trabajo

1. **Texto base**: el tratado íntegro, en su versión original, con secciones originales e identificadores estables por párrafo (`cap-2-p6`).
2. **Anotación**: sobre el texto base se marcan conceptos, axiomas, relaciones y ejemplos, que aparecen como destacados.
3. **Versión esquemática**: los conceptos del tratado reunidos en su orden de exposición, con texto simplificado.
4. **Fichas de concepto** (castellano e inglés): páginas independientes que se actualizan al incorporar la visión de otros autores, con sus confluencias y divergencias.

## Estructura

Web: https://miguelbzs.github.io/ricercata/ (GitHub Pages desde `main`, raíz).

Una carpeta por texto:

```
<autor>-<obra>-<año>/
  fuente/      transcripción de origen (sin modificar)
  texto/       texto íntegro en HTML + facsímiles de figuras
  conceptos/   (próximamente) anotaciones y fichas
tools/         scripts de conversión compartidos
logo/          propuestas de logo (SVG)
```

## Textos

| Carpeta | Obra | Fuente |
|---|---|---|
| `descartes-compendium-1653` | Descartes, *Excellent Compendium of Musick*, trad. Brouncker, Londres 1653 | EEBO-TCP A35748 (CC0); facsímiles Wellcome Collection b30338293 (Public Domain Mark) |
