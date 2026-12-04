'use strict';
(() => {
  const today=new Intl.DateTimeFormat('sv-SE',{timeZone:'Atlantic/Canary',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
  document.querySelectorAll('[data-island-upcoming]').forEach(list=>{
    const dated=[...list.querySelectorAll('[data-event-until]')];
    dated.forEach(item=>{item.hidden=item.dataset.eventUntil<today;});
    const empty=list.querySelector('[data-island-event-empty]');
    if(empty)empty.hidden=dated.some(item=>!item.hidden);
  });
})();
