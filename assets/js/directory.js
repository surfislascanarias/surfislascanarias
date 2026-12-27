'use strict';
(() => {
  const panel=document.querySelector('[data-directory]');
  if(!panel)return;
  const form=panel.querySelector('[data-directory-form]'), query=panel.querySelector('[data-directory-query]'),
   fields=[...form.querySelectorAll('[data-directory-field]')], cards=[...panel.querySelectorAll('[data-directory-item]')],
   buttons=[...panel.querySelectorAll('[data-directory-mode]')], groups=[...panel.querySelectorAll('[data-directory-results]')],
   count=panel.querySelector('[data-directory-count]'), empty=panel.querySelector('[data-directory-empty]'), more=panel.querySelector('[data-directory-more]');
  const by=k=>fields.find(f=>f.dataset.directoryField===k);
  const label=k=>({coast:'lugares costeros',sport:'spots deportivos'}[k]);
  const norm=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim().toLowerCase();
  const values=(c,k)=>(c.getAttribute('data-portal-'+k)||'').split('|');
  const items=cards.map(c=>({c,hay:norm(c.textContent+' '+Object.values(c.dataset).join(' '))}));
  const params=new URLSearchParams(location.search);
  let mode=params.get('tipo')==='deporte'||params.has('modalidad')||params.has('spot')?'sport':'coast',limit=18;
  function setValue(k,v){const f=by(k);if(f&&[...f.options].some(o=>o.value===v))f.value=v;}
  setValue('island',params.get('isla'));setValue('sports',params.get('modalidad'));setValue('level',params.get('nivel'));setValue('kind',params.get('tipo')==='deporte'?'':params.get('tipo'));setValue('surface',params.get('superficie'));setValue('town',params.get('municipio'));
  if(params.get('q'))query.value=params.get('q');
  let target=null;
  if(params.has('spot'))target=cards.find(c=>c.dataset.spotId===params.get('spot'));
  if(location.hash){
    try{const hashTarget=document.getElementById(decodeURIComponent(location.hash.slice(1)));target=hashTarget?.closest('[data-directory-item]')||target;}catch{}
  }
  if(target){mode=target.dataset.directoryItem;setValue('island',target.dataset.portalIsland);query.value=target.querySelector('h3')?.textContent.trim()||'';}
  function syncChoices(){
    const active=cards.filter(c=>c.dataset.directoryItem===mode&&(!by('island')?.value||c.dataset.portalIsland===by('island').value));
    for(const k of ['town','kind','sports','level']){
      const f=by(k);if(!f)continue;
      const available=new Set(active.flatMap(c=>values(c,k)));
      [...f.options].forEach(o=>{if(o.value)o.hidden=!available.has(o.value);});
      if(f.selectedOptions[0]?.hidden)f.value='';
    }
  }
  function update(){
    syncChoices();
    const terms=norm(query.value).split(/\s+/).filter(Boolean);
    let matches=0,shown=0;
    for(const {c,hay} of items){
      const ok=c.dataset.directoryItem===mode&&terms.every(w=>hay.includes(w))&&fields.every(f=>{
        if(f.closest('[data-directory-for]')?.dataset.directoryFor&&f.closest('[data-directory-for]').dataset.directoryFor!==mode)return true;
        if(!f.value)return true;
        const k=f.dataset.directoryField,v=values(c,k);
        return v.includes(f.value)||(k==='surface'&&f.value==='Arena'&&v.some(x=>x.startsWith('Arena')))||(k==='surface'&&f.value==='Piedras'&&v.some(x=>/piedras|roca/i.test(x)));
      });
      if(ok)matches++;
      c.hidden=!ok||matches>limit;
      if(!c.hidden)shown++;
    }
    groups.forEach(g=>g.hidden=g.dataset.directoryResults!==mode);
    count.textContent=matches+' '+label(mode)+(matches>shown?' · '+shown+' mostrados':'');
    empty.hidden=matches!==0;more.hidden=matches<=shown;
    more.textContent='Mostrar más ('+shown+' de '+matches+')';
    buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.directoryMode===mode)));
    form.querySelectorAll('[data-directory-for]').forEach(l=>{l.hidden=l.dataset.directoryFor!==mode;});
  }
  function clear(){form.reset();}
  buttons.forEach(b=>b.addEventListener('click',()=>{mode=b.dataset.directoryMode;limit=18;update();}));
  form.addEventListener('input',()=>{limit=18;update();});form.addEventListener('change',()=>{limit=18;update();});
  form.addEventListener('submit',e=>e.preventDefault());form.addEventListener('reset',()=>setTimeout(()=>{limit=18;update();},0));
  panel.querySelector('[data-directory-clear]').addEventListener('click',clear);
  more.addEventListener('click',()=>{limit+=18;update();});
  panel.classList.add('directory-ready');update();
  if(target&&!target.hidden)requestAnimationFrame(()=>target.scrollIntoView({block:'start'}));
})();