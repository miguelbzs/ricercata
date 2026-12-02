import re, math
D='/usr/local/lib/python3.13/site-packages/verovio/data'
def g(font,code):
    s=open(f'{D}/{font}/{code}.xml').read(); return re.search(r' d="([^"]+)"',s).group(1)
TIP={'Leipzig':(179,646),'Bravura':(238,790),'Leland':(180,640)}
def logo(font, bsx=1.15, bsy=0.6, close=40, leg_s=0.8, leg_skew=-14, stem=900, color="#1d1b19"):
    head=g(font,'E0A4'); flag=g(font,'E240')
    sw=28; sx=300; top=-stem; left=sx-sw/2
    tx,ty=TIP[font]
    tipx,tipy=tx*bsx, ty*bsy
    sk=math.degrees(math.atan2(close-tipx,tipy))
    bowl=f'<g transform="translate({left} {top}) skewX({sk:.1f}) scale({bsx} {bsy})"><path transform="scale(1,-1)" d="{flag}"/></g>'
    ly=top+tipy
    leg=f'<g transform="translate({left+close-6} {ly-20}) skewX({leg_skew}) scale({leg_s*1.1} {leg_s})"><path transform="scale(1,-1)" d="{flag}"/></g>'
    body=f'<path transform="scale(1,-1)" d="{head}"/><rect x="{left}" y="{top}" width="{sw}" height="{stem+10}"/>'+bowl+leg
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-40 {top-60} 720 {stem+220}" fill="{color}">{body}</svg>'
V={}
for f in ['Leipzig','Bravura','Leland']:
    V[f'{f.lower()}-1']=logo(f)
    V[f'{f.lower()}-2']=logo(f,bsx=1.3,bsy=.55,close=70,leg_s=.85,leg_skew=-22)
for k,s in V.items(): open(f'R3-{k}.svg','w').write(s)
h='<html><body style="margin:0;background:#F2F0EF;display:flex;flex-wrap:wrap;gap:16px;padding:16px">'+''.join(f'<div style="text-align:center;font:13px sans-serif">{s.replace("<svg ","<svg width=\"200\" height=\"260\" ")}<div style="display:flex;gap:10px;justify-content:center;align-items:end">{s.replace("<svg ","<svg width=\"48\" height=\"62\" ")}{s.replace("<svg ","<svg width=\"18\" height=\"24\" ")}</div>{k}</div>' for k,s in V.items())+'</body></html>'
open('p3.html','w').write(h)
