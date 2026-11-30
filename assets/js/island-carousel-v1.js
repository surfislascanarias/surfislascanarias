'use strict';
(() => {
  const carousel = document.querySelector('[data-island-carousel]');
  if (!carousel) return;
  const track = carousel.querySelector('.island-carousel-track');
  const cards = [...track.querySelectorAll('.island-card')];
  const controls = carousel.querySelector('.island-carousel-controls');
  const prev = carousel.querySelector('[data-island-prev]');
  const next = carousel.querySelector('[data-island-next]');
  const toggle = carousel.querySelector('[data-island-toggle]');
  const count = carousel.querySelector('.island-carousel-count');
  if (cards.length < 2) return;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const interval = Number(carousel.dataset.interval) || 5000;
  let playing = !reduced.matches, hovered = false, focused = false, visible = false, timer;
  const maxScroll = () => Math.max(0, track.scrollWidth - track.clientWidth);
  const position = card => card.getBoundingClientRect().left - track.getBoundingClientRect().left + track.scrollLeft;
  const stops = () => [...new Set(cards.map(card => Math.round(Math.max(0, Math.min(maxScroll(), position(card))))))];
  const index = points => points.reduce((best,p,i) => Math.abs(p-track.scrollLeft)<Math.abs(points[best]-track.scrollLeft)?i:best,0);
  const updateCount = () => {
    const rect = track.getBoundingClientRect();
    const shown = cards.map((card,i) => ({i, r:card.getBoundingClientRect()})).filter(({r}) => r.left >= rect.left-2 && r.right <= rect.right+2);
    if (shown.length) count.textContent = (shown[0].i+1)+(shown.length>1?'–'+(shown[shown.length-1].i+1):'')+' / '+cards.length;
  };
  const move = direction => {
    const points = stops();
    if (points.length < 2) return;
    const current = index(points);
    const target = (current+direction+points.length)%points.length;
    track.scrollTo({left:points[target],behavior:reduced.matches || Math.abs(target-current)>1?'instant':'smooth'});
  };
  const schedule = () => {
    clearInterval(timer);
    if (playing && !hovered && !focused && visible && !document.hidden) timer = setInterval(() => move(1), interval);
    toggle.textContent = playing?'Pausar':'Reproducir';
    toggle.setAttribute('aria-label', playing?'Pausar carrusel automático':'Reproducir carrusel automático');
  };
  carousel.classList.add('is-carousel-ready');
  controls.hidden = false;
  prev.addEventListener('click', () => {move(-1);schedule();});
  next.addEventListener('click', () => {move(1);schedule();});
  toggle.addEventListener('click', () => {playing=!playing;schedule();});
  track.addEventListener('pointerenter', event => {if(event.pointerType==='mouse'){hovered=true;schedule();}});
  track.addEventListener('pointerleave', () => {hovered=false;schedule();});
  track.addEventListener('focusin', () => {focused=true;schedule();});
  track.addEventListener('focusout', event => {if(!track.contains(event.relatedTarget)){focused=false;schedule();}});
  track.addEventListener('pointerdown', () => {playing=false;schedule();}, {passive:true});
  track.addEventListener('scroll', updateCount, {passive:true});
  document.addEventListener('visibilitychange', schedule);
  reduced.addEventListener('change', () => {if(reduced.matches)playing=false;schedule();});
  window.addEventListener('resize', updateCount);
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => {visible=entry.isIntersecting;schedule();},{threshold:.2}).observe(track);
  } else {visible=true;}
  updateCount();
  schedule();
})();
