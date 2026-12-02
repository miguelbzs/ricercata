import sys, re, json, html
import xml.etree.ElementTree as ET
src, out_frag, out_figs = sys.argv[1:4]
NS='{http://www.tei-c.org/ns/1.0}'
tree=ET.parse(src); root=tree.getroot()

# Signos de Brouncker (tabla de la p. 61), dibujados como en el original
def _gsvg(d, t):
    return (f'<svg class="gl" viewBox="0 0 12 14" role="img" aria-label="{t}"><title>{t}</title>'
            f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/></svg>')
_M = "M1.5 12V6.5M1.5 7.5Q3 5 4.6 7V12M4.6 7.5Q6.2 5 7.8 7V12"
GLYPH = {
    "higherthan": ('<span class="sym" title="higher, or acuter">△</span>'),
    "lowerthan": ('<span class="sym" title="lower, or graver">▽</span>'),
    "higherterm": _gsvg("M2 10.5L6 3.5L10 10.5Z M1 13H11", "higher, or acuter term"),
    "lowerterm": _gsvg("M1 1H11 M2 3.5L10 3.5L6 10.5Z", "lower, or graver term"),
    "ration": '<span class="sym" title="ration">℞</span>',
    "proportion2": '<span class="sym" title="continued proportion">∺</span>',
    "multiplier": _gsvg(_M + " M7.8 4H11V6.5", "multiplyer, or multiplyed by"),
    "divisor": _gsvg("M11 2H2.5V12H8", "divisor, or divided by"),
    "product": _gsvg(_M + " M1 3H9 M9.5 6V12M9.5 9.5L11.5 7.5M9.8 9.2L11.5 12", "product"),
    "quotient": _gsvg("M1 2H9.5V12H4", "quotient"),
    "potestas": '<span class="sym" title="potestas">℘</span>',
    "logarithm": '<span class="sym" title="logarithme">ʒ</span>',
}
GREEK = []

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
SECNAMES={'to_the_reader':'reader','table_of_contents':'contents','animadversions':'animadversions','errata':'errata','treatise':'treatise'}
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
        if r[5:] in GLYPH: return GLYPH[r[5:]]
        if r=='char:cmbAbbrStroke': return '\u0304'
        if r=='char:punc': return '▪'
        return f'<span class="glyph" title="{r[5:]}">{esc(e.text) or "◊"}</span>'
    if t=='expan':
        ex=e.find(NS+'ex'); g=e.find('.//'+NS+'g'); r=(g.get('ref','') if g is not None else '')[5:]
        if r in GLYPH: return GLYPH[r]
        return f'<abbr class="exp" title="abreviatura">{esc(ex.text if ex is not None else "")}</abbr>'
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
            return f'%%FIG{n}%%'
        if r=='foreign':
            n=fig('foreign','Palabra en griego')
            return f'%%GREEK{n}%%'
        ext=e.get('extent','1 letter'); k=int(re.match(r'\d+',ext).group()) if re.match(r'\d+',ext) else 1
        return f'<span class="ill" title="ilegible: {esc(r)}">{"•"*k}</span>'
    if t=='milestone': return ''
    if t=='figure':
        cap=' '.join(re.sub(r'<[^>]+>','',conv(p)) for p in e.findall(NS+'p'))
        n=fig('figure',cap.strip() or 'Figura')
        return f'%%FIG{n}%%'
    if t=='head':
        return f'<h2>{kids(e)}</h2>\n'
    if t=='p':
        block=any(tag(c) in ('table','list','figure','lg') for c in e.iter() if c is not e)
        el='div class="p"' if block else 'p'
        return f'<{el} id="{nid("p")}">{kids(e)}</{el.split()[0]}>\n'
    if t=='opener': return f'<div class="opener">{kids(e)}</div>\n'
    if t in('trailer','salute','closer','signed','dateline'):
        return f'<p class="{t}" id="{nid(t[0])}">{kids(e)}</p>\n'
    if t=='note': return f'<span class="inter">{kids(e)}</span>'
    if t=='table': return f'<div class="tw"><table id="{nid("t")}">{kids(e)}</table></div>\n'
    if t=='row': return f'<tr>{kids(e)}</tr>'
    if t=='cell':
        txt=''.join(e.itertext())
        if re.search('[\ud100-\ud1ff\U0001D1B6-\U0001D1B9\U0001D15D-\U0001D164]',txt) or re.fullmatch(r'\s*[\uD100-\uD1FF \u1D00-\uFFFF]*',txt or 'x') and any(0xD100<=ord(ch)<=0xD1FF for ch in txt):
            return '<td>%%NOTE%%</td>'
        return f'<td>{kids(e)}</td>'
    if t=='list': return f'<ul id="{nid("l")}">{kids(e)}</ul>\n'
    if t=='item': return f'<li>{kids(e)}</li>'
    if t=='label': return f'<b class="lbl">{kids(e)}</b>'
    if t=='lg': return f'<div class="verse" id="{nid("v")}">{kids(e)}</div>\n'
    if t=='l': return f'<span class="l">{kids(e)}</span>'
    if t in('am','ex','desc'): return ''
    if t=='div':
        ty=e.get('type'); prev=state['sec']
        if ty=='chapter': state['sec']=f"ch-{e.get('n')}"
        elif ty=='title_page': state['sec']='title' if ' title' not in state['pc'].get('_seen','') else 'title-anim'
        else: state['sec']=SECNAMES.get(ty,ty)
        state['pc']['_seen']=state['pc'].get('_seen','')+' '+state['sec']
        body=kids(e); sid=state['sec']; state['sec']=prev
        return f'<section id="{sid}" class="{ty}">\n{body}</section>\n'
    if t in('front','body','back','group','text'): return kids(e)
    return kids(e)
txt=root.find(NS+'text')
o=conv(txt)
o=re.sub(HY+r'\s*','',o)
names=['large','long','breve','semibreve','minim','crotchet','quaver','semiquaver']
it=iter(names); o=re.sub('%%NOTE%%',lambda m:'%%NOTE-'+next(it,'x')+'%%',o)
o=re.sub(r'[ \t]*\n[ \t]*',' ',o); o=re.sub(r' {2,}',' ',o)
o=re.sub(r'\s*(<section|</section>|<figure|<h2|<p |<div|<ul|</ul>)',r'\n\1',o)
o=re.sub(r'<p[^>]*>\s*</p>','',o)
o=re.sub(r'\s*(%%FIG\d+%%)\s*(?=</(?:p|div)>)',r' \1',o)
open(out_frag,'w').write(o.strip())
json.dump(state['figs'],open(out_figs,'w'),ensure_ascii=False,indent=1)
print(len(state['figs']),'figs; pbs',state['pb']+1)
