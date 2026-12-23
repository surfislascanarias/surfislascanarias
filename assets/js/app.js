'use strict';
(() => {
  const data=window.SIC_DATA||{spots:[],islands:[],events:[],forecastLocations:[]};
  const root=new URL(document.body.dataset.root||'./',location.href);
  const local=path=>new URL(path,root).href;
  const byId=id=>document.getElementById(id);
  const params=new URLSearchParams(location.search);
  const normalize=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
  const menu=document.querySelector('.menu-button'), nav=byId('site-menu'), header=menu?.closest('.site-header');
  if(menu&&nav&&header){
    const setMenu=open=>{
      nav.hidden=!open;
      menu.setAttribute('aria-expanded',String(open));
      menu.setAttribute('aria-label',open?'Cerrar menú':'Abrir menú');
      menu.querySelector('.menu-label').textContent=open?'Cerrar':'Menú';
      menu.querySelector('.menu-symbol').textContent=open?'×':'☰';
    };
    setMenu(false);
    header.classList.add('is-menu-ready');
    menu.addEventListener('click',()=>setMenu(nav.hidden));
    document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!nav.hidden){setMenu(false);menu.focus();}});
    document.addEventListener('click',e=>{if(!nav.hidden&&!header.contains(e.target))setMenu(false);});
    nav.addEventListener('click',e=>{if(e.target.closest('a'))setMenu(false);});
    header.addEventListener('focusout',e=>{if(e.relatedTarget&&!header.contains(e.relatedTarget)&&!nav.hidden)setMenu(false);});
  }
  document.querySelectorAll('.year').forEach(el=>el.textContent=new Date().getFullYear());
  const dateParts=new Intl.DateTimeFormat('en-GB',{timeZone:'Atlantic/Canary',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());const dateNow=['year','month','day'].map(k=>dateParts.find(p=>p.type===k).value).join('-');
  document.querySelectorAll('.event-state').forEach(el=>{if(['archive','watch','provisional','waiting'].includes(el.dataset.kind))return;if(el.dataset.end&&dateNow>el.dataset.end)el.textContent='Fecha anunciada pasada';else if(el.dataset.start&&dateNow>=el.dataset.start)el.textContent='Dentro de la ventana anunciada';});
  let map,markers,activeSpots=data.spots;
  const popupFor=spot=>{const node=document.createElement('div');const strong=document.createElement('strong');strong.textContent=spot.name;node.append(strong,document.createElement('br'));const island=document.createElement('span');island.textContent=data.islands.find(i=>i.id===spot.island)?.name;node.append(island,document.createElement('br'));const link=document.createElement('a');link.href=local('spots/'+spot.id+'.html');link.textContent='Ver ficha del spot';node.append(link);return node;};
  const refreshMap=spots=>{if(!map)return;markers.clearLayers();spots.forEach(s=>L.circleMarker([s.lat,s.lon],{radius:7,color:'#082d43',weight:2,fillColor:'#f76636',fillOpacity:1}).bindPopup(popupFor(s)).addTo(markers));if(spots.length)map.fitBounds(L.latLngBounds(spots.map(s=>[s.lat,s.lon])),{padding:[35,35],maxZoom:11});};
  const initMap=()=>{if(!byId('spot-map'))return;if(!window.L){byId('map-status').textContent='El mapa no está disponible. Puedes seguir usando las fichas de los spots.';return;}map=L.map('spot-map',{scrollWheelZoom:false}).setView([28.5,-16],7);let tileErrors=0;L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'}).on('tileerror',()=>{if(++tileErrors===3)byId('map-status').textContent='No se pudo cargar la cartografía. Las fichas del directorio siguen disponibles.';}).addTo(map);markers=L.layerGroup().addTo(map);refreshMap(activeSpots);};
  const focusSpot=id=>{const spot=data.spots.find(s=>s.id===id);if(!spot)return;if(!map){location.href=local('spots/'+encodeURIComponent(id)+'.html');return;}refreshMap([spot]);L.popup().setLatLng([spot.lat,spot.lon]).setContent(popupFor(spot)).openOn(map);byId('spot-map').scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'center'});};
  document.querySelectorAll('[data-map-spot]').forEach(button=>button.addEventListener('click',()=>focusSpot(button.dataset.mapSpot)));
  if(byId('news-filters')){
    const form=byId('news-filters'), search=byId('news-search'), island=byId('news-island'), sport=byId('news-sport'), status=byId('news-status');
    const cards=[...document.querySelectorAll('#news-results>[data-news-island]')];
    const filter=()=>{
      const q=normalize(search.value);let count=0;
      cards.forEach(card=>{
        const visible=(!q||normalize(card.textContent).includes(q))&&(!island.value||card.dataset.newsIsland===island.value)&&(!sport.value||card.dataset.newsSports.split(' ').includes(sport.value))&&(!status.value||card.dataset.newsStatus===status.value);
        card.hidden=!visible;if(visible)count++;
      });
      byId('news-count').textContent=count+' '+(count===1?'publicación':'publicaciones')+' · más recientes primero; las que no tienen fecha constan al final.';
      byId('news-empty').hidden=count>0;
    };
    form.hidden=false;
    form.addEventListener('submit',e=>e.preventDefault());
    form.addEventListener('reset',()=>setTimeout(filter,0));
    search.addEventListener('input',filter);
    [island,sport,status].forEach(el=>el.addEventListener('change',filter));
    if(params.has('isla'))island.value=params.get('isla');
    if(params.has('modalidad'))sport.value=params.get('modalidad');
    filter();
  }
  if(byId('spot-filters')){
    const search=byId('spot-search'),island=byId('spot-island'),sport=byId('spot-sport'),level=byId('spot-level');
    if(params.has('isla'))island.value=params.get('isla');if(params.has('modalidad'))sport.value=params.get('modalidad');
    const filter=()=>{const q=normalize(search.value);activeSpots=data.spots.filter(s=>(!q||normalize(s.name+' '+s.text).includes(q))&&(!island.value||s.island===island.value)&&(!sport.value||s.sports.includes(sport.value))&&(!level.value||s.group===level.value));document.querySelectorAll('#spot-results>.spot-card').forEach((card,i)=>card.hidden=!activeSpots.includes(data.spots[i]));byId('spot-count').textContent=activeSpots.length+' '+(activeSpots.length===1?'spot encontrado':'spots encontrados');byId('spot-empty').hidden=!!activeSpots.length;refreshMap(activeSpots);};
    byId('spot-filters').addEventListener('submit',e=>e.preventDefault());
    [search,island,sport,level].forEach(el=>el.addEventListener(el===search?'input':'change',filter));
    byId('spot-filters').addEventListener('reset',()=>setTimeout(filter,0));filter();initMap();
    if(params.has('spot'))focusSpot(params.get('spot'));
  }
  if(byId('event-island')){
    const filter=()=>{let count=0;document.querySelectorAll('.event-list>.event-card').forEach(card=>{const mode=byId('event-status-filter')?.value||'all';const archived=card.dataset.eventKind==='archive'||(card.dataset.eventEnd&&card.dataset.eventEnd<dateNow);const visible=(mode==='all'||(mode==='archive'?archived:!archived))&&(!byId('event-island').value||card.dataset.island===byId('event-island').value)&&(!byId('event-sport').value||card.dataset.sport===byId('event-sport').value);card.hidden=!visible;if(visible)count++;});byId('event-empty').hidden=count>0;};
    byId('event-island').addEventListener('change',filter);byId('event-sport').addEventListener('change',filter);byId('event-status-filter')?.addEventListener('change',filter);if(params.has('isla'))byId('event-island').value=params.get('isla');if(params.has('modalidad'))byId('event-sport').value=params.get('modalidad');filter();
  }
  if(byId('calendar-days')){
    const parts=new Intl.DateTimeFormat('en-GB',{timeZone:'Atlantic/Canary',year:'numeric',month:'numeric'}).formatToParts(new Date());let year=Number(parts.find(p=>p.type==='year').value),month=Number(parts.find(p=>p.type==='month').value)-1;
    const render=()=>{const holder=byId('calendar-days');holder.replaceChildren();byId('calendar-label').textContent=new Intl.DateTimeFormat('es-ES',{month:'long',year:'numeric',timeZone:'UTC'}).format(new Date(Date.UTC(year,month,1)));const start=(new Date(Date.UTC(year,month,1)).getUTCDay()+6)%7;const length=new Date(Date.UTC(year,month+1,0)).getUTCDate();for(let i=0;i<start;i++)holder.append(document.createElement('span'));for(let day=1;day<=length;day++){const date=year+'-'+String(month+1).padStart(2,'0')+'-'+String(day).padStart(2,'0');const events=data.events.filter(e=>e.start&&e.kind!=='archive'&&date>=e.start&&date<=e.end);const cell=document.createElement(events.length?'button':'span');cell.textContent=day;if(date===dateNow)cell.classList.add('today');if(events.length){cell.setAttribute('aria-label',`${day}: ${events.map(e=>e.name).join(', ')}`);cell.addEventListener('click',()=>{byId('calendar-status').textContent=events.map(e=>e.name+' · '+e.dateLabel).join(' / ');});}holder.append(cell);}byId('calendar-status').textContent='Se muestran únicamente fechas anunciadas por la organización.';};
    byId('calendar-prev').addEventListener('click',()=>{if(--month<0){month=11;year--;}render();});byId('calendar-next').addEventListener('click',()=>{if(++month>11){month=0;year++;}render();});render();
  }
  const addDay=iso=>{const date=new Date(iso+'T00:00:00Z');date.setUTCDate(date.getUTCDate()+1);return date.toISOString().slice(0,10).replaceAll('-','');};
  const icsEscape=value=>String(value).replaceAll('\\','\\\\').replaceAll('\n','\\n').replaceAll(',','\\,').replaceAll(';','\\;');
  document.querySelectorAll('[data-event].calendar-download').forEach(button=>button.addEventListener('click',()=>{const e=data.events.find(ev=>ev.id===button.dataset.event);if(!e?.start)return;const lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Surf Islas Canarias//Agenda//ES','CALSCALE:GREGORIAN','BEGIN:VEVENT','UID:'+e.id+'@surfislascanarias.com','DTSTAMP:'+new Date().toISOString().replace(/[-:]/g,'').replace(/\.\d{3}Z/,'Z'),'DTSTART;VALUE=DATE:'+e.start.replaceAll('-',''),'DTEND;VALUE=DATE:'+addDay(e.end),'SUMMARY:'+icsEscape(e.name+' · ventana de competición'),'LOCATION:'+icsEscape(e.place),'DESCRIPTION:'+icsEscape(e.text+'\nConsulta las jornadas oficiales antes de desplazarte.\n'+e.source),'URL:'+e.source,'END:VEVENT','END:VCALENDAR'];const blob=new Blob([lines.join('\r\n')+'\r\n'],{type:'text/calendar;charset=utf-8'});const url=URL.createObjectURL(blob);const link=document.createElement('a');link.href=url;link.download=e.id+'.ics';document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);}));
  const compass=degrees=>{if(!Number.isFinite(degrees))return '—';return ['N','NNE','NE','ENE','E','ESE','SE','SSE','S','SSO','SO','OSO','O','ONO','NO','NNO'][Math.round(degrees/22.5)%16];};
  const display=(value,unit='')=>Number.isFinite(value)?new Intl.NumberFormat('es-ES',{maximumFractionDigits:1}).format(value)+(unit?' '+unit:''):'—';
  if(byId('forecast-form')){
    const select=byId('forecast-spot');
    const locations=[...data.spots,...(data.forecastLocations||[])];
    if(params.has('spot'))select.value=params.get('spot');
    if(!select.value)select.selectedIndex=0;
    let controller, sequence=0;
    const fmt=new Intl.DateTimeFormat('es-ES',{timeZone:'Atlantic/Canary',day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'});
    const setMaps=spot=>{
      for(const [layer,product] of [['wind','ecmwf'],['waves','ecmwfWaves']]){
        const url=new URL('https://embed.windy.com/embed2.html');
        url.search=new URLSearchParams({lat:spot.lat,lon:spot.lon,detailLat:spot.lat,detailLon:spot.lon,zoom:'9',level:'surface',overlay:layer,product,menu:'true',message:'true',marker:'true',calendar:'now',type:'map',location:'coordinates',metricWind:'kt',metricTemp:'°C',metricWaves:'m'});
        const frame=byId('windy-'+layer);
        if(frame.src!==url.href)frame.src=url.href;
        byId('windy-'+layer+'-link').href='https://www.windy.com/?'+layer+','+spot.lat+','+spot.lon+',9';
      }
    };
    const load=async()=>{
      const spot=locations.find(s=>s.id===select.value);if(!spot)return;
      setMaps(spot);
      controller?.abort();controller=new AbortController();const requestController=controller;const current=++sequence;
      const state=byId('forecast-status'), values=document.querySelector('.forecast-values'),rows=byId('forecast-rows');
      values.setAttribute('aria-busy','true');state.textContent='Consultando oleaje y viento para '+spot.name+'…';
      ['wave-height','wave-period','wave-direction','wind-speed'].forEach(id=>byId(id).textContent='—');
      byId('wind-direction').textContent='Nudos · procedencia';rows.innerHTML='<tr><td colspan="7">Consultando datos…</td></tr>';
      const timeout=setTimeout(()=>requestController.abort(),15000);
      const marine=new URL('https://marine-api.open-meteo.com/v1/marine'),weather=new URL('https://api.open-meteo.com/v1/forecast');
      const base={latitude:spot.lat,longitude:spot.lon,timezone:'Atlantic/Canary',timeformat:'unixtime',forecast_days:4};
      marine.search=new URLSearchParams({...base,current:'wave_height,wave_period,wave_direction',hourly:'wave_height,wave_period,wave_direction',cell_selection:'sea'});
      weather.search=new URLSearchParams({...base,current:'wind_speed_10m,wind_direction_10m,wind_gusts_10m',hourly:'wind_speed_10m,wind_direction_10m,wind_gusts_10m',wind_speed_unit:'kn'});
      const request=async url=>{const response=await fetch(url,{signal:requestController.signal});if(!response.ok)throw new Error('HTTP '+response.status);const value=await response.json();if(value.error)throw new Error(value.reason);return value;};
      const results=await Promise.allSettled([request(marine),request(weather)]);clearTimeout(timeout);if(current!==sequence)return;
      const m=results[0].status==='fulfilled'?results[0].value:null,w=results[1].status==='fulfilled'?results[1].value:null;
      values.setAttribute('aria-busy','false');
      if(!m&&!w){state.textContent='No se pudo consultar Open-Meteo. Los mapas externos siguen disponibles. Pulsa Actualizar para reintentar.';rows.innerHTML='<tr><td colspan="7">Datos no disponibles.</td></tr>';return;}
      byId('wave-height').textContent=display(m?.current?.wave_height,'m');byId('wave-period').textContent=display(m?.current?.wave_period,'s');byId('wave-direction').textContent=compass(m?.current?.wave_direction);byId('wind-speed').textContent=display(w?.current?.wind_speed_10m,'kn');
      byId('wind-direction').textContent=w?'Desde '+compass(w.current?.wind_direction_10m)+' · racha '+display(w.current?.wind_gusts_10m,'kn'):'Viento no disponible';
      const stamp=m?.current?.time||w?.current?.time;state.textContent=spot.name+' · '+(stamp?fmt.format(new Date(stamp*1000)):'Previsión actual')+' · '+(!m?'Oleaje no disponible':!w?'Viento no disponible':'Datos de modelo');
      const mh=m?.hourly,wh=w?.hourly,mi=new Map((mh?.time||[]).map((t,i)=>[t,i])),wi=new Map((wh?.time||[]).map((t,i)=>[t,i]));
      const times=[...new Set([...mi.keys(),...wi.keys()])].sort((a,b)=>a-b);
      const now=Math.floor(Date.now()/1000);
      const upcoming=times.filter(t=>t>=now&&t<now+72*3600);
      rows.replaceChildren();
      for(let k=0;k<upcoming.length;k+=3){const t=upcoming[k],i=mi.get(t),j=wi.get(t);const tr=document.createElement('tr');const labels=[fmt.format(new Date(t*1000)),display(mh?.wave_height?.[i]),display(mh?.wave_period?.[i]),compass(mh?.wave_direction?.[i]),display(wh?.wind_speed_10m?.[j]),compass(wh?.wind_direction_10m?.[j]),display(wh?.wind_gusts_10m?.[j])];labels.forEach(value=>{const td=document.createElement('td');td.textContent=value;tr.append(td);});rows.append(tr);}
      if(!rows.children.length)rows.innerHTML='<tr><td colspan="7">No hay datos horarios disponibles.</td></tr>';
    };
    byId('forecast-form').addEventListener('submit',e=>{e.preventDefault();load();});select.addEventListener('change',load);load();
  }
  if(byId('contact-builder')){
    const form=byId('contact-builder');if(params.has('tema')){const option=[...form.elements.topic.options].find(o=>o.value===params.get('tema'));if(option)form.elements.topic.value=option.value;}
    form.addEventListener('submit',async e=>{e.preventDefault();if(!form.reportValidity())return;const message='Hola, Surf Islas Canarias. Soy '+form.elements.name.value.trim()+'.\n\nMe interesa: '+form.elements.topic.value+'.\n\n'+form.elements.message.value.trim();byId('contact-result').value=message;byId('message-result').hidden=false;try{if(!navigator.clipboard)throw new Error('Clipboard unavailable');await navigator.clipboard.writeText(message);byId('contact-status').textContent='Mensaje copiado. Ábrelo en Instagram y envíalo cuando quieras.';}catch{byId('contact-result').focus();byId('contact-result').select();byId('contact-status').textContent='Mensaje preparado. Selecciona el texto y cópialo para enviarlo por Instagram.';}});
    byId('contact-fields').disabled=false;
  }
  if(byId('lightbox')){
    const dialog=byId('lightbox');document.querySelectorAll('[data-lightbox]').forEach(button=>button.addEventListener('click',()=>{byId('lightbox-image').src=local(button.dataset.lightbox);byId('lightbox-image').alt=button.dataset.caption;byId('lightbox-caption').textContent=button.dataset.caption;dialog.showModal();document.body.style.overflow='hidden';}));dialog.querySelector('.dialog-close').addEventListener('click',()=>dialog.close());dialog.addEventListener('close',()=>{document.body.style.overflow='';});dialog.addEventListener('click',e=>{if(e.target===dialog){const r=dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();}});
  }
})();

/* Fotografías rotativas dentro de las tarjetas, no un carrusel de islas. */
(() => {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  document.querySelectorAll('[data-island-slideshow-group]').forEach(group => {
    const controls = group.querySelector('.island-slideshow-controls');
    const toggle = group.querySelector('.island-slideshow-toggle');
    const cards = [...group.querySelectorAll('[data-island-slideshow]')].map((frame,i) => ({
      frame, slides:[...frame.querySelectorAll('.island-slide')], current:0,
      due:performance.now()+5000+i*550, visible:false
    }));
    let paused = reduced.matches;
    const update = () => {
      toggle.textContent=paused?'Reproducir fotos':'Pausar fotos';
      toggle.setAttribute('aria-pressed',String(paused));
    };
    const reset = () => cards.forEach((card,i)=>{card.due=performance.now()+5000+i*550;});
    if ('IntersectionObserver' in window) {
      const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{
        const card=cards.find(c=>c.frame===entry.target);
        if(card){card.visible=entry.isIntersecting;card.due=performance.now()+5000+cards.indexOf(card)*550;}
      }),{threshold:.15});
      cards.forEach(card=>observer.observe(card.frame));
    } else cards.forEach(card=>{card.visible=true;});
    const loadSlide=image=>{if(!image.dataset.src)return false;for(const key of ['sizes','srcset','src']){if(image.dataset[key]){image.setAttribute(key,image.dataset[key]);delete image.dataset[key]}}image.loading='eager';return true;};
    const tick = () => {
      if(paused||document.hidden)return;
      const now=performance.now();
      cards.forEach(card=>{
        if(!card.visible||now<card.due)return;
        card.due=now+5000;
        const link=card.frame.closest('a');
        if(link.matches(':focus-within')||(matchMedia('(hover: hover)').matches&&link.matches(':hover')))return;
        let next=(card.current+1)%card.slides.length;
        // Una imagen dañada no debe detener el resto del slideshow.
        while(next!==card.current&&!card.slides[next].dataset.src&&card.slides[next].complete&&!card.slides[next].naturalWidth)next=(next+1)%card.slides.length;
        const image=card.slides[next];
        if(loadSlide(image)){card.due=now+350;return;}
        if(next===card.current||!image.complete||!image.naturalWidth)return;
        card.slides[card.current].classList.remove('is-active');
        image.classList.add('is-active');
        card.current=next;
      });
    };
    controls.hidden=false;
    toggle.addEventListener('click',()=>{paused=!paused;reset();update();});
    reduced.addEventListener('change',()=>{if(reduced.matches)paused=true;reset();update();});
    document.addEventListener('visibilitychange',reset);
    update();
    setInterval(tick,250);
  });
})();

// The public publisher image can fail or change; replace it with a local, original guide.
document.querySelectorAll('img[data-cover-fallback]').forEach(img=>{
  const fallback=()=>{const src=img.dataset.coverFallback;if(!src)return;delete img.dataset.coverFallback;img.width=960;img.height=720;img.alt=img.alt.replace('portada de la publicación enlazada','guía editorial de Surf Islas Canarias');img.src=src;img.closest('figure')?.classList.add('editorial-guide');};
  img.addEventListener('error',fallback,{once:true});if(img.complete&&!img.naturalWidth)fallback();
});

/* Accessible, optional filters. All coastal cards remain in the static HTML for indexing. */
(()=>{
  const form=document.getElementById('coast-filters');
  if(!form)return;
  const search=document.getElementById('coast-search'),island=document.getElementById('coast-island'),kind=document.getElementById('coast-kind');
  const cards=[...document.querySelectorAll('#coast-results [data-coast-island]')];
  const count=document.getElementById('coast-count'),empty=document.getElementById('coast-empty');
  const norm=s=>(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
  const url=new URLSearchParams(location.search);
  if([...island.options].some(o=>o.value===url.get('isla')))island.value=url.get('isla');
  function filter(){
    let shown=0;const q=norm(search.value);
    for(const c of cards){
      const visible=(!island.value||c.dataset.coastIsland===island.value)&&(!kind.value||c.dataset.coastKind===kind.value)&&(!q||norm(c.textContent).includes(q));
      c.hidden=!visible;if(visible)shown++;
    }
    count.textContent=shown+' lugar'+(shown===1?'':'es')+' costero'+(shown===1?'':'s')+' documentado'+(shown===1?'':'s');
    empty.hidden=shown!==0;
  }
  form.hidden=false;form.addEventListener('input',filter);form.addEventListener('change',filter);
  form.addEventListener('submit',e=>{e.preventDefault();filter();});
  form.addEventListener('reset',()=>setTimeout(filter,0));
  filter();
})();

// Never replace a failed location or news photograph with an unrelated illustration.
document.querySelectorAll('img[data-exact-photo]').forEach(img=>{
  const unavailable=()=>{
    const figure=img.closest('figure');if(!figure)return;
    const message=figure.nextElementSibling;
    if(message?.hasAttribute('data-photo-error'))message.hidden=false;
    figure.hidden=true;
  };
  img.addEventListener('error',unavailable,{once:true});
  if(img.complete&&!img.naturalWidth)unavailable();
});
