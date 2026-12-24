"""Concatena rev/p-087…p-206 en transcripcion/02-livre2.txt, sustituyendo el cap. VII de 1722 (PDF 102–105)
por el «Chapitre septiéme, reformé» del Suplemento (rev/sup-ch7.txt). El cap. VII original se guarda en
transcripcion/omitido/02-livre2-ch7-1722.txt (txt2html no lo lee)."""
import glob, os
R = '/home/claude/src/rameau/rev'
T = '/home/claude/ricercata/rameau-traite-1722/transcripcion'
out, omit = [], []
mode = 'keep'
for f in sorted(glob.glob(f'{R}/p-*.txt')):
    for line in open(f).read().split('\n'):
        if line.startswith('@sec b2-ch-7 '):
            mode = 'omit'
            out.append(open(f'{R}/sup-ch7.txt').read().rstrip('\n'))
        elif line.startswith('@sec b2-ch-8 '):
            mode = 'keep'
        if mode == 'omit' or (mode == 'keep' and line.startswith('@pb 105') and False):
            omit.append(line)
        else:
            out.append(line)
    out.append('')
open(f'{T}/02-livre2.txt', 'w').write('\n'.join(out))
open(f'{T}/omitido/02-livre2-ch7-1722.txt', 'w').write('\n'.join(omit))
print(len(out), len(omit))
