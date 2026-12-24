#!/bin/bash
# rv.sh N...  → genera MEI/SVG y una hoja de revisión /tmp/rv.png
cd /home/claude/ricercata && python3 tools/music_rameau.py rameau-traite-1722 "$@" >/dev/null || exit 1
python3 - "$@" <<'P'
import sys, subprocess
B='/home/claude/ricercata/rameau-traite-1722'
h='<html><body style="background:#fff;color:#000;margin:0;width:1500px;font-family:sans-serif">'
for n in sys.argv[1:]:
    o=open(f'{B}/figuras/svg/fig-{n}.svg').read(); m=open(f'{B}/figuras/svg/fig-{n}.moderno.svg').read()
    h+=f'<div style="display:flex;gap:10px;border-bottom:2px solid red;padding:4px"><b>{n}</b><img src="file://{B}/texto/facsimil/fig-{n}.jpg" style="width:480px;object-fit:contain;align-self:flex-start"><div style="width:480px">{o}</div><div style="width:480px">{m}</div></div>'
h+='<style>svg{width:100%;height:auto}</style></body></html>'
open('/tmp/rv.html','w').write(h)
subprocess.run(['google-chrome','--headless','--disable-gpu','--no-sandbox','--screenshot=/tmp/rv.png','--window-size=1500,4200','--hide-scrollbars','file:///tmp/rv.html'],capture_output=True)
P
echo ok
