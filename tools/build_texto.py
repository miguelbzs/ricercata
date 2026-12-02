import json,re,sys,html
frag_p,figs_p,tpl_p,out_p=sys.argv[1:5]
frag=open(frag_p).read(); figs={f['n']:f for f in json.load(open(figs_p))}
def img(n): return f"facsimil/p{figs[n]['pdf']:03d}.jpg"
def figrep(m):
    n=int(m.group(1)); cap=m.group(2)
    lab=cap or 'Figura'
    return (f'<figure class="fac" id="fig-{n}"><button class="fb" data-fig="{n}" aria-label="Ampliar facsímil">'
            f'<img loading="lazy" src="{img(n)}" alt="Facsímil de la página con la figura {n}"></button>'
            f'<figcaption><b>Fig. {n}.</b> {(cap+" · ") if cap else ""}<span class="src">facsímil de la página; clic para ampliar</span></figcaption></figure>')
frag=re.sub(r'<figure class="fac" id="fig-(\d+)" data-fig="\d+"><figcaption>(.*?)</figcaption></figure>',figrep,frag)
frag=re.sub(r'<a class="gap" href="#fig-(\d+)" data-fig="(\d+)">',lambda m:f'<a class="gap" href="{img(int(m.group(1)))}" data-fig="{m.group(1)}">',frag)
secs=[('portada','Portada'),('lector','The Stationer to the Reader'),('tratado','A Compendium of Musick')]+[(f'cap-{i}',f'Cap. {r}') for i,r in enumerate('I II III IV V VI VII VIII IX X XI XII XIII'.split(),1)]+[('contenido','Contents'),('portada-anim','Portada de las Animadversions'),('animadversiones','Animadversions'),('erratas','Errata')]
nav=''.join(f'<a href="#{i}">{t}</a>' for i,t in secs if f'id="{i}"' in frag)
favs=json.dumps({n:img(n) for n in figs})
tpl=open(tpl_p).read()
open(out_p,'w').write(tpl.replace('%%NAV%%',nav).replace('%%TEXT%%',frag).replace('%%FIGS%%',favs))
