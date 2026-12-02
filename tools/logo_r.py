import math
C="#9e1b24"
def head_geom(cx,cy,rx,ry,rot):
    # extremo derecho de la elipse girada
    t=math.radians(rot)
    best=max(((cx+rx*math.cos(a)*math.cos(t)-ry*math.sin(a)*math.sin(t), cy+rx*math.cos(a)*math.sin(t)+ry*math.sin(a)*math.cos(t)) for a in [i/720*2*math.pi for i in range(720)]))
    return best
def logo(v):
    cx,cy,rx,ry,rot=v['head']
    xr,yr=head_geom(cx,cy,rx,ry,rot)
    sw=v['sw']; x2=xr; x1=xr-sw; top=v['top']
    head=f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" transform="rotate({rot} {cx} {cy})"/>'
    stem=f'<path d="M{x1:.2f} {yr-1:.2f} L{x1:.2f} {top+v.get("stemcap",0)} Q{x1:.2f} {top} {x1+1:.2f} {top} L{x2:.2f} {top} L{x2:.2f} {yr-0.3:.2f} Z"/>'
    X=lambda d:x2+d
    r=v['r']
    P=r(X,top)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {v.get("w",100)} {v.get("h",130)}" fill="{v.get("c",C)}">{head}{stem}<path fill-rule="evenodd" d="{P}"/></svg>'

def R1(X,t):
    return (f"M{X(-1)} {t} L{X(0)} {t} C{X(22)} {t+1} {X(38)} {t+12} {X(38)} {t+27} "
            f"C{X(38)} {t+40} {X(28)} {t+47} {X(15)} {t+50} "
            f"C{X(30)} {t+57} {X(41)} {t+74} {X(43)} {t+95} "
            f"C{X(33)} {t+80} {X(19)} {t+64} {X(-1)} {t+60} Z "
            f"M{X(0)} {t+13} C{X(15)} {t+13} {X(25)} {t+18} {X(25)} {t+27} C{X(25)} {t+36} {X(15)} {t+42} {X(0)} {t+43} Z")
def R2(X,t):  # pierna con remate hacia fuera, como el final de un corchete
    return (f"M{X(-1)} {t} L{X(0)} {t} C{X(24)} {t+2} {X(40)} {t+13} {X(40)} {t+28} "
            f"C{X(40)} {t+41} {X(29)} {t+48} {X(16)} {t+51} "
            f"C{X(30)} {t+58} {X(38)} {t+70} {X(39)} {t+84} "
            f"C{X(40)} {t+92} {X(45)} {t+97} {X(50)} {t+99} "
            f"C{X(42)} {t+100} {X(32)} {t+94} {X(29)} {t+84} "
            f"C{X(26)} {t+72} {X(16)} {t+63} {X(-1)} {t+60} Z "
            f"M{X(0)} {t+13} C{X(16)} {t+13} {X(27)} {t+19} {X(27)} {t+28} C{X(27)} {t+37} {X(16)} {t+42} {X(0)} {t+43} Z")
def R3(X,t):  # ojo más redondo, pierna recta y afilada
    return (f"M{X(-1)} {t} L{X(0)} {t} C{X(26)} {t} {X(39)} {t+12} {X(39)} {t+26} "
            f"C{X(39)} {t+39} {X(29)} {t+46} {X(14)} {t+48} "
            f"L{X(44)} {t+96} L{X(31)} {t+96} L{X(4)} {t+56} L{X(-1)} {t+56} Z "
            f"M{X(0)} {t+12} C{X(17)} {t+12} {X(26)} {t+17} {X(26)} {t+26} C{X(26)} {t+35} {X(17)} {t+40} {X(0)} {t+40} Z")
def R4(X,t):  # trazo caligráfico: fino en horizontales y vértice, ancho en la barriga y la bajada
    return (f"M{X(-1)} {t} L{X(0)} {t} C{X(24)} {t} {X(42)} {t+9} {X(42)} {t+27} "
            f"C{X(42)} {t+42} {X(30)} {t+49} {X(14)} {t+51} "
            f"C{X(30)} {t+56} {X(42)} {t+68} {X(42)} {t+82} "
            f"C{X(42)} {t+92} {X(47)} {t+98} {X(54)} {t+100} "
            f"C{X(42)} {t+102} {X(28)} {t+96} {X(26)} {t+84} "
            f"C{X(25)} {t+72} {X(16)} {t+62} {X(-1)} {t+58} Z "
            f"M{X(0)} {t+6} C{X(14)} {t+6} {X(25)} {t+11} {X(25)} {t+25} C{X(25)} {t+38} {X(15)} {t+44} {X(0)} {t+45} Z")
def R5(X,t):  # igual, contraste más marcado
    return (f"M{X(-1)} {t} L{X(0)} {t} C{X(27)} {t} {X(45)} {t+12} {X(45)} {t+27} "
            f"C{X(45)} {t+42} {X(31)} {t+49} {X(13)} {t+51} "
            f"C{X(31)} {t+56} {X(45)} {t+68} {X(45)} {t+82} "
            f"C{X(45)} {t+92} {X(49)} {t+98} {X(56)} {t+100} "
            f"C{X(43)} {t+102} {X(27)} {t+96} {X(25)} {t+84} "
            f"C{X(24)} {t+72} {X(15)} {t+62} {X(-1)} {t+57} Z "
            f"M{X(0)} {t+6} C{X(13)} {t+6} {X(24)} {t+11} {X(24)} {t+25} C{X(24)} {t+38} {X(14)} {t+44} {X(0)} {t+45.5} Z")
base=dict(head=(30,109,16.5,11.5,-22),sw=6.2,top=8)
V={'R4':logo({**base,'r':R4}),'R5':logo({**base,'r':R5})}
for k,s in V.items(): open(f'{k}.svg','w').write(s)
def sz(s,w):return s.replace('<svg ',f'<svg width="{w}" height="{w*1.3:.0f}" ')
h='<html><body style="margin:0;background:#F2F0EF;display:flex;gap:40px;padding:20px;font:13px sans-serif">'+''.join(f'<div style="text-align:center">{sz(s,220)}<div style="display:flex;gap:14px;justify-content:center;align-items:end;margin-top:8px">{sz(s,64)}{sz(s,32)}{sz(s,16)}</div><p>{k}</p></div>' for k,s in V.items())+'</body></html>'
open('p.html','w').write(h)
