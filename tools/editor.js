// ===== Modo edición (?editar): marcar y subrayar el texto, editar las explicaciones, descargar los JSON =====
const KINDS=Object.keys(KIND);
const dirtyC=new Set();let dirtyM=false;
const edbar=document.createElement('div');edbar.className='edbar';document.body.appendChild(edbar);
const edadd=document.createElement('button');edadd.type='button';edadd.className='edadd';edadd.hidden=true;
edadd.innerHTML=bi('+ Mark passage','+ Marcar pasaje');document.body.appendChild(edadd);
if(A.restored){dirtyM=true;A.restored.forEach(id=>dirtyC.add(id))}
let hasDraft=false;try{hasDraft=!!localStorage.getItem(DKEY)}catch(e){}
function bar(msg){
 const n=(dirtyM?1:0)+dirtyC.size;
 edbar.innerHTML=`<b>${bi('Editing','Edición')}</b>
<span class="edst">${n?bi(`${n} file${n>1?'s':''} changed`,`${n} archivo${n>1?'s':''} con cambios`):bi('No changes yet','Sin cambios')}</span>
${hasDraft&&!n?`<button type="button" data-ed="restore">${bi('Restore draft','Recuperar borrador')}</button>`:''}
<button type="button" data-ed="download" ${n?'':'disabled'}>${bi('Download changes','Descargar cambios')}</button>
<button type="button" data-ed="help">?</button>${msg?`<span class="edmsg">${msg}</span>`:''}`;
}
bar();
function save(){
 try{localStorage.setItem(DKEY,JSON.stringify({marks:marks.map(clean),concepts:Object.fromEntries([...dirtyC].map(id=>[id,A.concepts[id]]))}))}catch(e){}
 bar();
}
function clean(m){const o={};for(const k in m)if(k!=='el')o[k]=m[k];return o}
function touchM(){dirtyM=true;save()}
function touchC(id){dirtyC.add(id);save()}

// --- deshacer el envoltorio de una marca (para volver a aplicarla o borrarla)
function unwrap(i){
 const m=marks[i];
 for(const e of m.el||[]){
  if(e.matches('span.mk,span.mt')){const p=e.parentNode;while(e.firstChild)p.insertBefore(e.firstChild,e);p.removeChild(e);p.normalize()}
  else{e.classList.remove('fmk','bmk','on','hov');[...e.classList].filter(c=>c.startsWith('k-')).forEach(c=>e.classList.remove(c));delete e.dataset.m;e.removeAttribute('role')}
 }
 m.el=[];
}
function redo(i){unwrap(i);applyMark(i);recompute()}

// --- caja de edición de la marca y del concepto, dentro del panel
const opt=(v,l,sel)=>`<option value="${esc(v)}"${v===sel?' selected':''}>${esc(l)}</option>`;
function editBox(i){
 const m=marks[i],c=A.concepts[m.concept],L=document.documentElement.dataset.lang==='es'?1:0;
 const ids=Object.keys(A.concepts).sort((x,y)=>A.concepts[x].label.en.localeCompare(A.concepts[y].label.en));
 return `<div class="edbox" data-i="${i}">
<p class="edh">${bi('This mark','Esta marca')}</p>
<label>${bi('Kind','Tipo')}<select data-f="kind">${KINDS.map(k=>opt(k,KIND[k][L],m.kind)).join('')}</select></label>
<label>${bi('Style','Estilo')}<select data-f="style">${opt('info',L?'subrayado':'underline',m.style)}${opt('term',L?'resaltado (concepto)':'highlight (concept)',m.style)}</select></label>
<label class="w">${bi('Concept','Concepto')}<select data-f="concept">${ids.map(id=>opt(id,A.concepts[id].label[L?'es':'en'],m.concept)).join('')}${opt('__new',L?'＋ nuevo concepto…':'＋ new concept…','')}</select></label>
${m.style!=='term'&&!m.block?`<label class="w">${bi('Highlighted word inside the passage','Palabra resaltada dentro del pasaje')}<input data-f="term" value="${esc(m.term||'')}"></label>`:''}
<label class="w">${bi('Note (EN)','Nota (EN)')}<textarea data-f="note.en" rows="2">${esc(m.note.en)}</textarea></label>
<label class="w">${bi('Note (ES)','Nota (ES)')}<textarea data-f="note.es" rows="2">${esc(m.note.es)}</textarea></label>
<p class="edq">«${esc(m.block?'(bloque '+m.para+')':m.quote)}»</p>
<button type="button" data-ed="del" class="eddel">${bi('Delete mark','Borrar marca')}</button>
<p class="edh">${bi('This concept','Este concepto')} <code>${esc(m.concept)}</code></p>
<label>${bi('Name (EN)','Nombre (EN)')}<input data-c="label.en" value="${esc(c.label.en)}"></label>
<label>${bi('Name (ES)','Nombre (ES)')}<input data-c="label.es" value="${esc(c.label.es)}"></label>
<label>${bi('Author’s term','Término del autor')}<input data-c="term" value="${esc(c.term)}"></label>
<label>${bi('Latin','Latín')}<input data-c="latin" value="${esc(c.latin)}"></label>
<p class="edtip">${bi('Edit the explanation directly below; paragraphs with a dashed outline are editable.','Edita la explicación directamente debajo; los párrafos con borde discontinuo son editables.')}</p>
<button type="button" data-ed="addp">${bi('+ Paragraph','+ Párrafo')}</button>
</div>`;
}
function editable(c){
 pin.querySelectorAll('.pb p[data-b]').forEach(p=>{p.contentEditable='true';p.spellcheck=true});
}
// cambios en la caja de edición
pin.addEventListener('change',e=>{
 const box=e.target.closest('.edbox');if(!box)return;
 const i=+box.dataset.i,m=marks[i],f=e.target.dataset.f,cf=e.target.dataset.c,v=e.target.value;
 if(f==='kind'){m.kind=v;redo(i);touchM();render(i,true);setOn(i);return}
 if(f==='style'){m.style=v;if(v==='term')delete m.term;redo(i);touchM();render(i,true);setOn(i);return}
 if(f==='term'){if(v&&!m.quote.includes(v)){bar(bi('That word is not in the passage.','Esa palabra no está en el pasaje.'));e.target.value=m.term||'';return}
  if(v)m.term=v;else delete m.term;redo(i);touchM();setOn(i);return}
 if(f==='concept'){
  if(v==='__new'){const id=newConcept();if(!id){render(i,true);return}m.concept=id}else m.concept=v;
  recompute();touchM();render(i,true);return}
 if(cf){const c=A.concepts[m.concept];if(cf.startsWith('label.'))c.label[cf.slice(6)]=v;else c[cf]=v;touchC(m.concept);render(i,true)}
});
pin.addEventListener('input',e=>{
 const box=e.target.closest('.edbox');
 if(box&&e.target.dataset.f&&e.target.dataset.f.startsWith('note.')){const m=marks[+box.dataset.i];m.note[e.target.dataset.f.slice(5)]=e.target.value;touchM();return}
 const p=e.target.closest('.pb p[data-b]');
 if(p&&cur!==null){const id=marks[cur].concept;A.concepts[id].body[+p.dataset.b][p.dataset.l]=p.innerHTML.trim();touchC(id)}
});
function newConcept(){
 const id=(prompt('Identificador en inglés, en minúsculas y con guiones (p. ej. "harmonic-series"):')||'').trim().toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
 if(!id)return null;
 if(A.concepts[id])return id;
 const en=prompt('Nombre del concepto en inglés:',id.replace(/-/g,' '))||id, es=prompt('Nombre del concepto en español:',en)||en;
 const any=Object.values(A.concepts)[0]||{};
 A.concepts[id]={label:{en,es},author:any.author||'',work:any.work||'',term:'',latin:'',related:[],body:[{en:'',es:''}],refs:[]};
 touchC(id);return id;
}
// selección de texto → botón «Marcar pasaje»
let sel=null;
function offsets(p,node,off){let pos=0;for(const n of texts(p)){if(n===node)return pos+off;pos+=n.data.length}return -1}
document.addEventListener('selectionchange',()=>{
 const s=getSelection();sel=null;edadd.hidden=true;
 if(!s.rangeCount||s.isCollapsed)return;
 const r=s.getRangeAt(0);if(r.startContainer.nodeType!==3||r.endContainer.nodeType!==3)return;
 const p=r.startContainer.parentElement.closest('#texto [id]');if(!p||!p.contains(r.endContainer)||p.closest('#pnl'))return;
 let a=offsets(p,r.startContainer,r.startOffset),b=offsets(p,r.endContainer,r.endOffset);if(a<0||b<0||b<=a)return;
 const full=texts(p).map(n=>n.data).join('');
 while(a<b&&/\s/.test(full[a]))a++;while(b>a&&/\s/.test(full[b-1]))b--;if(b-a<2)return;
 const quote=full.slice(a,b);let occ=0,k=-1;do{k=full.indexOf(quote,k+1);occ++}while(k>=0&&k<a);
 sel={para:p.id,quote,occ};
 const rc=r.getBoundingClientRect();edadd.style.left=(rc.left+scrollX)+'px';edadd.style.top=(rc.bottom+scrollY+8)+'px';edadd.hidden=false;
});
edadd.addEventListener('mousedown',e=>e.preventDefault());
edadd.addEventListener('click',()=>{
 if(!sel)return;
 const near=marks.find(x=>!x.deleted&&x.para===sel.para);
 const concept=cur!==null?marks[cur].concept:(near?near.concept:Object.keys(A.concepts)[0]);
 const m={concept,para:sel.para,quote:sel.quote,kind:'proposition',style:'info',note:{en:'',es:''}};
 if(sel.occ!==1)m.occ=sel.occ;
 const i=marks.push(m)-1;applyMark(i);recompute();touchM();getSelection().removeAllRanges();edadd.hidden=true;open(i,{scroll:false});
});
// botones: borrar, párrafo, descargar, borrador, ayuda
document.addEventListener('click',async e=>{
 const b=e.target.closest('[data-ed]');if(!b)return;
 const a=b.dataset.ed;
 if(a==='del'&&cur!==null){const i=cur;if(!confirm('¿Borrar esta marca?'))return;unwrap(i);marks[i].deleted=true;recompute();touchM();close();return}
 if(a==='addp'&&cur!==null){const id=marks[cur].concept;A.concepts[id].body.push({en:'…',es:'…'});touchC(id);render(cur,true);return}
 if(a==='restore'){sessionStorage.setItem('restaurar',A.book);location.reload();return}
 if(a==='help'){bar(bi('Select text to mark it; click a mark to edit it. “Download changes” saves the JSON files: upload them to GitHub (Add file → Upload files) in the folders shown, and the site rebuilds itself.','Selecciona texto para marcarlo; haz clic en una marca para editarla. «Descargar cambios» guarda los JSON: súbelos a GitHub (Add file → Upload files) en las carpetas indicadas y la web se reconstruye sola.'));return}
 if(a==='download'){
  const files=[],warn=[];
  if(dirtyM)files.push([`${A.book}/anotaciones/anotaciones.json`,{book:A.book,scope:A.scope,marks:marks.filter(m=>!m.deleted).map(clean)}]);
  for(const id of dirtyC){
   let d=null;try{const r=await fetch(`../../conceptos/${id}.json`,{cache:'no-store'});if(r.ok)d=await r.json()}catch(x){}
   const c=A.concepts[id];if(!d){d={id,label:c.label,authors:{}};if(!A.restored||!A.restored.includes(id))warn.push(id)}
   d.label=c.label;d.authors[A.book]={author:c.author,work:c.work,term:c.term,latin:c.latin,related:c.related||[],body:c.body,refs:c.refs||[]};
   files.push([`conceptos/${id}.json`,d]);
  }
  for(const [path,data] of files){
   const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,1)+'\n'],{type:'application/json'}));
   const x=document.createElement('a');x.href=url;x.download=path.split('/').pop();document.body.appendChild(x);x.click();x.remove();
   await new Promise(r=>setTimeout(r,400));URL.revokeObjectURL(url);
  }
  bar(bi('Upload: ','Sube: ')+files.map(f=>`<code>${esc(f[0])}</code>`).join(', ')+(warn.length?bi(` — could not read the current file of ${warn.join(', ')}: if the concept already existed, its other authors’ sections are missing.`,` — no pude leer el archivo actual de ${warn.join(', ')}: si el concepto ya existía, faltan las secciones de otros autores.`):''));
 }
});
document.body.classList.add('editing');
