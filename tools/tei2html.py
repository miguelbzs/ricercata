import sys, re, json, html
import xml.etree.ElementTree as ET
src, out_frag, out_figs = sys.argv[1:4]
NS='{http://www.tei-c.org/ns/1.0}'
tree=ET.parse(src); root=tree.getroot()
def tag(e): return e.tag.replace(NS,'')
HY='\u0001'
state={'pb':-1,'sec':'','pc':{},'figs':[]}
PDF_OFFSET=9
def pdfpage(): return state['pdf']
def esc(t): return html.escape(t or '',quote=False)
def nid(kind):
    k=state['sec']+'-'+kind; state['pc'][k]=state['pc'].get(k,0)+1
    return f"{k}{state['pc'][k]}"
def fig(kind,label):
    n=len(state['figs'])+1
    state['figs'].append({'n':n,'kind':kind,'label':label,'pdf':pdfpage(),'sec':state['sec']})
    return n
SECNAMES={'title_page':'portada','to_the_reader':'lector','table_of_contents':'contenido','animadversions':'animadversiones','errata':'erratas','treatise':'tratado'}
def kids(e):
    o=esc(e.text)
    for c in e:
        o+=conv(c)+esc(c.tail)
    return o
def conv(e):
    t=tag(e)
    if t=='pb':
        state['pb']+=1
        n=e.get('n')
        if n and n.isdigit(): state['pdf']=24+int(n)
        elif state.get('pdf') is None or state['pdf']<25: state['pdf']=max(9,state['pb']+8)
        else: state['pdf']+=1
        return ''
    if t=='g':
        r=e.get('ref','')
        if r in('char:EOLhyphen','char:EOLunhyphen'): return HY
        return f'<span class="glyph" title="{r[5:]}">{esc(e.text) or "◊"}</span>'
    if t=='expan':
        ex=e.find(NS+'ex'); return f'<abbr class="exp" title="expansión TCP">{esc(ex.text if ex is not None else "")}</abbr>'
    if t=='hi':
        r=e.get('rend')
        if r=='sup': return f'<sup>{kids(e)}</sup>'
        if r=='sub': return f'<sub>{kids(e)}</sub>'
        return f'<i>{kids(e)}</i>'
    if t=='seg': return f'<span class="ini">{kids(e)}</span>'
    if t=='gap':
        r=e.get('reason','')
        if r in('music','math'):
            n=fig(r,'Ejemplo musical' if r=='music' else 'Expresión matemática')
            return f'<a class="gap" href="#fig-{n}" data-fig="{n}">[{"♫" if r=="music" else "∑"} fig. {n}]</a>'
        if r=='foreign':
            n=fig('foreign','Palabra en griego')
            return f'<a class="gap" href="#fig-{n}" data-fig="{n}">〈griego, fig. {n}〉</a>'
        ext=e.get('extent','1 letter'); k=int(re.match(r'\d+',ext).group()) if re.match(r'\d+',ext) else 1
        return f'<span class="ill" title="ilegible: {esc(r)}">{"•"*k}</span>'
    if t=='milestone': return ''
    if t=='figure':
        cap=' '.join(re.sub(r'<[^>]+>','',conv(p)) for p in e.findall(NS+'p'))
        n=fig('figure',cap.strip() or 'Figura')
        return f'\n<figure class="fac" id="fig-{n}" data-fig="{n}"><figcaption>{esc(cap.strip())}</figcaption></figure>\n'
    if t=='head':
        return f'<h2>{kids(e)}</h2>\n'
    if t=='p':
        return f'<p id="{nid("p")}">{kids(e)}</p>\n'
    if t=='opener': return f'<div class="opener">{kids(e)}</div>\n'
    if t in('trailer','salute','closer','signed','dateline'):
        return f'<p class="{t}" id="{nid(t[0])}">{kids(e)}</p>\n'
    if t=='note': return f'<span class="inter">{kids(e)}</span>'
    if t=='table': return f'<div class="tw"><table id="{nid("t")}">{kids(e)}</table></div>\n'
    if t=='row': return f'<tr>{kids(e)}</tr>'
    if t=='cell': return f'<td>{kids(e)}</td>'
    if t=='list': return f'<ul id="{nid("l")}">{kids(e)}</ul>\n'
    if t=='item': return f'<li>{kids(e)}</li>'
    if t=='label': return f'<b class="lbl">{kids(e)}</b>'
    if t=='lg': return f'<div class="verse" id="{nid("v")}">{kids(e)}</div>\n'
    if t=='l': return f'<span class="l">{kids(e)}</span>'
    if t in('am','ex','desc'): return ''
    if t=='div':
        ty=e.get('type'); prev=state['sec']
        if ty=='chapter': state['sec']=f"cap-{e.get('n')}"
        elif ty=='title_page': state['sec']='portada' if 'portada' not in state['pc'].get('_seen','') else 'portada-anim'
        else: state['sec']=SECNAMES.get(ty,ty)
        state['pc']['_seen']=state['pc'].get('_seen','')+' '+state['sec']
        body=kids(e); sid=state['sec']; state['sec']=prev
        return f'<section id="{sid}" class="{ty}">\n{body}</section>\n'
    if t in('front','body','back','group','text'): return kids(e)
    return kids(e)
txt=root.find(NS+'text')
o=conv(txt)
o=re.sub(HY+r'\s*','',o)
o=re.sub(r'[ \t]*\n[ \t]*',' ',o); o=re.sub(r' {2,}',' ',o)
o=re.sub(r'\s*(<section|</section>|<figure|<h2|<p |<div|<ul|</ul>)',r'\n\1',o)
o=re.sub(r'<p[^>]*>\s*</p>','',o)
open(out_frag,'w').write(o.strip())
json.dump(state['figs'],open(out_figs,'w'),ensure_ascii=False,indent=1)
print(len(state['figs']),'figs; pbs',state['pb']+1)
