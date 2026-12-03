{
const KIND={definition:['Definition','Definición'],axiom:['Axiom','Axioma'],proposition:['Proposition','Proposición'],relation:['Relation','Relación'],example:['Example','Ejemplo']};
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const bi=(en,es,tag='span')=>`<${tag} class="en">${en}</${tag}><${tag} class="es" lang="es">${es}</${tag}>`;
const biO=(o,tag)=>bi(o.en,o.es,tag);
const SKIP='svg,sup.fn,style,template,figcaption,figure,script';
function texts(root){
 const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:n=>n.parentElement.closest(SKIP)?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});
 const a=[];let n;while(n=w.nextNode())a.push(n);return a;
}
function find(root,q,occ){
 const s=texts(root).map(n=>n.data).join('');let i=-1;
 for(let k=0;k<occ;k++){i=s.indexOf(q,i+1);if(i<0)return -1}
 return i;
}
function wrap(root,a,b,cls,mi){
 let pos=0;const spans=[];
 for(const n of texts(root)){
  const s=pos,e=pos+n.data.length;pos=e;
  if(e<=a||s>=b)continue;
  let node=n;const x=Math.max(a,s)-s,y=Math.min(b,e)-s;
  if(y<node.data.length)node.splitText(y);
  if(x>0)node=node.splitText(x);
  const sp=document.createElement('span');sp.className=cls;sp.dataset.m=mi;
  node.parentNode.insertBefore(sp,node);sp.appendChild(node);spans.push(sp);
 }
 return spans;
}
const EDIT=new URLSearchParams(location.search).has('editar');
const DKEY='ricercata-borrador-'+A.book;
// modo edición: recuperar un borrador guardado antes de aplicar las marcas
if(EDIT){try{if(sessionStorage.getItem('restaurar')===A.book){const d=JSON.parse(localStorage.getItem(DKEY));if(d){A.marks=d.marks;Object.assign(A.concepts,d.concepts);A.restored=Object.keys(d.concepts)}sessionStorage.removeItem('restaurar')}}catch(e){}}
const marks=A.marks;
function applyMark(i){
 const m=marks[i];if(m.deleted)return;
 const p=document.getElementById(m.para);if(!p)return;
 if(m.block){p.classList.add('bmk','k-'+m.kind);p.dataset.m=i;p.tabIndex=0;p.setAttribute('role','button');m.el=[p];return}
 const a=find(p,m.quote,m.occ||1);if(a<0){console.warn('cita no encontrada',m);m.el=[];return}
 const b=a+m.quote.length;
 const kc=' k-'+m.kind;
 m.el=m.style==='term'?wrap(p,a,b,'mt'+kc,i):wrap(p,a,b,'mk'+kc,i);
 if(m.term&&m.style!=='term'){const t=a+m.quote.indexOf(m.term);m.el=m.el.concat(wrap(p,t,t+m.term.length,'mt'+kc,i))}
 (m.figs||[]).forEach(f=>{const e=document.getElementById('fig-'+f);if(e){e.classList.add('fmk','k-'+m.kind);e.dataset.m=i;m.el.push(e)}});
 if(m.el.length){const f=m.el.find(e=>!e.dataset.fig)||m.el[0];if(!f.dataset.fig){f.tabIndex=0;f.setAttribute('role','button')}}
}
marks.forEach((m,i)=>applyMark(i));
// orden de lectura y paradas de cada concepto
let stops={};
function recompute(){
 const all=[...document.querySelectorAll('[data-m]')];
 const first={};all.forEach((e,k)=>{const i=+e.dataset.m;if(!(i in first)&&!marks[i].deleted)first[i]=k});
 const order=Object.keys(first).map(Number).sort((x,y)=>first[x]-first[y]);
 stops={};order.forEach(i=>{const c=marks[i].concept;(stops[c]=stops[c]||[]).push(i)});
}
recompute();
const pnl=document.getElementById('pnl'),pin=document.getElementById('pnlIn'),tip=document.getElementById('tip');
let cur=null;
const chap=pid=>{const m=/^ch-(\d+)/.exec(pid);return m?['','I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII'][+m[1]]:''};
function figHTML(id){return A.figs[id]||''}
function body(c){
 return c.body.map((b,k)=>{
  if(b.fig)return `<figure>${figHTML(b.fig)}<figcaption>${biO(b.cap)}</figcaption></figure>`;
  if(b.table)return `<table>${b.table.map(r=>`<tr>${r.map(x=>`<td>${biO(x)}</td>`).join('')}</tr>`).join('')}</table>`;
  return `<p class="en" data-b="${k}" data-l="en">${b.en}</p><p class="es" lang="es" data-b="${k}" data-l="es">${b.es}</p>`;
 }).join('');
}
function refs(c){
 // solo fuentes con enlace; el enlace es un icono, no un carácter
 const rs=c.refs.filter(r=>A.bib[r.src]&&A.bib[r.src].url);if(!rs.length)return '';
 return `<div class="prefs"><h3>${bi('Sources','Fuentes')}</h3><ol>${rs.map(r=>{const s=A.bib[r.src];
  return `<li>${s.full}${r.loc?` — ${esc(r.loc)}`:''} <a class="src" href="${esc(s.url)}" target="_blank" rel="noopener" aria-label="Open source" title="${esc(s.url)}"><svg viewBox="0 0 16 16" width="13" height="13" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M9.5 2.5h4v4M13.5 2.5 7.5 8.5M11.5 9.5v3a1 1 0 0 1-1 1h-7a1 1 0 0 1-1-1v-7a1 1 0 0 1 1-1h3"/></svg></a></li>`}).join('')}</ol></div>`;
}
function stopLabel(i){const m=marks[i];return `ch. ${chap(m.para)} · ${m.para}`}
function render(i,keep){
 const m=marks[i],c=A.concepts[m.concept],st=stops[m.concept],k=st.indexOf(i);
 const prev=k>0?st[k-1]:null,next=k<st.length-1?st[k+1]:null;
 const sc=pin.scrollTop;
 pin.innerHTML=`<div class="ph"><span class="k k-${m.kind}">${bi(...KIND[m.kind])}</span><a class="pid" href="#${m.para}" data-go="${i}">${m.para}</a><span class="sp"></span><button type="button" class="x" aria-label="Close">×</button></div>
<h2>${biO(c.label)}</h2>
<p class="pterm">${bi('Descartes (1653 translation)','Descartes (traducción de 1653)')}: “${esc(c.term)}” · ${bi('Latin','latín')} <i>${esc(c.latin)}</i></p>
${EDIT?editBox(i):''}<p class="pnote">${biO(m.note)}</p>
<div class="pn"><button type="button" data-go="${prev??''}" ${prev===null?'disabled':''} aria-label="Previous passage">←</button><span class="c"><b>${k+1} / ${st.length}</b>${next!==null?bi('next: '+stopLabel(next),'siguiente: '+stopLabel(next)):bi('last passage','último pasaje')}</span><button type="button" data-go="${next??''}" ${next===null?'disabled':''} aria-label="Next passage">→</button></div>
${m.figs?`<div class="pfig">${m.figs.map(f=>`<button type="button" data-fig-open="${f}">${bi('Open fig. '+f,'Abrir fig. '+f)}</button>`).join('')}</div>`:''}
<div class="pb">${body(c)}</div>
<div class="prel"><span>${bi('Related','Relacionados')}</span>${(c.related||[]).filter(r=>stops[r]).map(r=>`<button type="button" data-go="${stops[r][0]}">${biO(A.concepts[r].label)}</button>`).join('')}</div>
${refs(c)}`;
 if(EDIT)editable(c);
 if(keep)pin.scrollTop=sc;else pin.scrollTop=0;
}
function setOn(i){
 document.querySelectorAll('[data-m].on').forEach(e=>e.classList.remove('on'));
 if(i!==null)marks[i].el.forEach(e=>e.classList.add('on'));
}
function reveal(i){
 const e=marks[i].el.find(x=>!x.dataset.fig)||marks[i].el[0];
 e.scrollIntoView({behavior:'smooth',block:'center'});
 marks[i].el.forEach(x=>{x.classList.remove('flash');void x.offsetWidth;x.classList.add('flash')});
}
function open(i,{scroll=true}={}){
 const same=cur!==null&&marks[cur].concept===marks[i].concept;
 cur=i;render(i,same);pnl.hidden=false;document.body.classList.add('pin');setOn(i);
 if(scroll)reveal(i);
 try{history.replaceState(null,'',`?${EDIT?'editar&':''}c=${marks[i].concept}&s=${stops[marks[i].concept].indexOf(i)+1}`+location.hash)}catch(e){}
}
function close(){pnl.hidden=true;document.body.classList.remove('pin');setOn(null);const r=cur!==null&&marks[cur].el[0];cur=null;
 try{history.replaceState(null,'',location.pathname+(EDIT?'?editar':'')+location.hash)}catch(e){};if(r&&r.focus)r.focus({preventScroll:true})}
let bypass=false;
document.addEventListener('click',e=>{
 if(bypass){bypass=false;return}
 const inP=e.target.closest('#pnl');
 if(EDIT&&e.target.closest('[contenteditable],.edbox,.edbar,.edadd'))return;
 if(inP){
  const g=e.target.closest('[data-go]');if(g&&g.dataset.go!==''){e.preventDefault();open(+g.dataset.go);return}
  if(e.target.closest('.x')){close();return}
  const fo=e.target.closest('[data-fig-open]');if(fo){const f=document.getElementById('fig-'+fo.dataset.figOpen);if(f){bypass=true;f.click()}return}
  const a=e.target.closest('a[href^="#"]');if(a){const t=document.getElementById(a.getAttribute('href').slice(1));if(t){e.preventDefault();t.scrollIntoView({behavior:'smooth',block:'center'});t.classList.remove('flashp');void t.offsetWidth;t.classList.add('flashp')}}
  return;
 }
 if(e.target.closest('dialog'))return;
 if(EDIT&&!getSelection().isCollapsed)return;
 const s=e.target.closest('[data-m]');
 if(s){e.preventDefault();e.stopPropagation();hideTip();open(+s.dataset.m,{scroll:false});return}
},true);
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&!pnl.hidden&&!document.querySelector('dialog[open]')){close();return}
 if((e.key==='Enter'||e.key===' ')&&e.target.matches('[data-m][role=button],[data-m][data-fig]')){e.preventDefault();e.stopPropagation();open(+e.target.dataset.m,{scroll:false})}
},true);
// avance al pasar el ratón
function hideTip(){tip.hidden=true;document.querySelectorAll('.hov').forEach(e=>e.classList.remove('hov'))}
const hover=matchMedia('(hover:hover)').matches;
if(hover){
 document.addEventListener('mouseover',e=>{
  if(e.target.closest('#pnl,dialog'))return;
  const s=e.target.closest('[data-m]');if(!s){hideTip();return}
  const i=+s.dataset.m,m=marks[i],c=A.concepts[m.concept];
  document.querySelectorAll('.hov').forEach(x=>x.classList.remove('hov'));m.el.forEach(x=>x.classList.add('hov'));
  tip.innerHTML=`<span class="k k-${m.kind}">${bi(...KIND[m.kind])}</span><b>${biO(c.label)}</b>${biO(m.note)}<span class="h">${bi('Click to open the explanation','Haz clic para abrir la explicación')}</span>`;
  tip.hidden=false;
  const r=s.getBoundingClientRect(),tw=tip.offsetWidth,th=tip.offsetHeight;
  let x=Math.min(Math.max(8,r.left),document.documentElement.clientWidth-tw-8),y=r.bottom+8;
  if(y+th>innerHeight-8)y=r.top-th-8;
  tip.style.left=(x+scrollX)+'px';tip.style.top=(y+scrollY)+'px';
 });
 document.addEventListener('scroll',hideTip,{passive:true});
}
// arrastre de la hoja inferior (móvil): bajar para cerrar
{let y0=null;const g=pnl.querySelector('.pg');
 pnl.addEventListener('touchstart',e=>{if(e.target===g||pin.scrollTop<=0)y0=e.touches[0].clientY},{passive:true});
 pnl.addEventListener('touchend',e=>{if(y0!==null&&e.changedTouches[0].clientY-y0>90&&innerWidth<1000)close();y0=null},{passive:true});}
// enlace profundo ?c=concepto&s=n
{const q=new URLSearchParams(location.search),c=q.get('c');if(c&&stops[c]){const n=Math.max(1,Math.min(stops[c].length,+q.get('s')||1));setTimeout(()=>open(stops[c][n-1]),60)}}
if(EDIT){
%%EDITOR%%
}
}
