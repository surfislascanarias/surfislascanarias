'use strict';
(() => {
  const hero=document.querySelector('.island-hero-editorial');
  if(!hero)return;
  const slides=[...hero.querySelectorAll('.island-hero-slide')];
  const controls=hero.querySelector('.island-hero-controls');
  if(slides.length<2||!controls)return;
  const pause=controls.querySelector('[data-hero-pause]');
  const count=controls.querySelector('.island-hero-count');
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  let current=0,playing=!reduced.matches,visible=true,timer;
  const update=()=>{
    count.textContent=(current+1)+' / '+slides.length;
    pause.textContent=playing?'Pausar':'Reproducir';
    pause.setAttribute('aria-label',playing?'Pausar fotografías':'Reproducir fotografías');
  };
  const loadSlide=image=>{if(!image.dataset.src)return false;for(const key of ['sizes','srcset','src']){if(image.dataset[key]){image.setAttribute(key,image.dataset[key]);delete image.dataset[key]}}image.loading='eager';return true;};
  const move=direction=>{
    for(let offset=1;offset<slides.length;offset++){
      const index=(current+direction*offset+slides.length)%slides.length;
      const image=slides[index];
      if(loadSlide(image)){image.addEventListener('load',()=>move(direction),{once:true});return;}
      if(!image.complete){image.loading='eager';return;}
      if(!image.naturalWidth)continue;
      slides[current].classList.remove('is-active');
      image.classList.add('is-active');
      current=index;update();return;
    }
  };
  const schedule=()=>{
    clearInterval(timer);
    if(playing&&visible&&!document.hidden)timer=setInterval(()=>move(1),5000);
    update();
  };
  controls.hidden=false;
  controls.querySelector('[data-hero-prev]').addEventListener('click',()=>{move(-1);schedule();});
  controls.querySelector('[data-hero-next]').addEventListener('click',()=>{move(1);schedule();});
  pause.addEventListener('click',()=>{playing=!playing;schedule();});
  document.addEventListener('visibilitychange',schedule);
  reduced.addEventListener('change',()=>{if(reduced.matches)playing=false;schedule();});
  if('IntersectionObserver' in window)new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;schedule();},{threshold:.1}).observe(hero);
  schedule();
})();
