#!/bin/bash
# OCR de las páginas del PDF $1..$2 (fra, 300 ppp), en dos procesos
cd /home/claude/src/rameau
OUT=/home/claude/ricercata/rameau-traite-1722/fuente/ocr
seq $1 $2 | xargs -P 2 -I{} sh -c 'n=$(printf %03d {}); [ -s '$OUT'/p-$n.txt ] && exit 0; pdftoppm -f {} -l {} -r 300 -gray -png rameau.pdf png/t$n >/dev/null 2>&1; f=$(ls png/t$n*.png|head -1); mv $f png/p-$n.png; tesseract png/p-$n.png '$OUT'/p-$n -l fra >/dev/null 2>&1'
echo done
