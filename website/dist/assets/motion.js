(() => {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const desktop = matchMedia('(min-width: 901px) and (pointer: fine)');
  const header = document.querySelector('.site-header');
  const nav = document.querySelector('#site-nav');
  const menu = document.querySelector('[data-action="menu"]');
  const main = document.querySelector('main');
  const footer = document.querySelector('footer');
  let lenis, context, paused = false, filmUpdate = () => {};
  // Values remain readable before scripts run; observers only animate visible content.
  let revealCleanup = () => {};
  function revealContent(){
    const animations=new Set(), frames=new Set();
    const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{
      if(!entry.isIntersecting)return;
      const el=entry.target;observer.unobserve(el);
      if(el.matches('[data-count]')){
        const end=Number(el.dataset.count),start=performance.now();
        const frame=now=>{const t=Math.min(1,(now-start)/580);el.textContent=Math.round(end*(1-Math.pow(1-t,3))).toLocaleString('en-US');if(t<1){const id=requestAnimationFrame(frame);frames.add(id);}};
        const id=requestAnimationFrame(frame);frames.add(id);
      }else{
        const a=el.animate([{opacity:.45,transform:'translateY(14px)'},{opacity:1,transform:'translateY(0)'}],{duration:420,delay:Number(el.dataset.revealIndex||0)%4*40,easing:'cubic-bezier(.2,.7,.2,1)'});animations.add(a);a.onfinish=()=>animations.delete(a);
      }
    }),{threshold:.08});
    document.querySelectorAll('[data-count],.world-card,.trip-reading-chips,.month-strip,.atlas-destinations').forEach((el,i)=>{el.dataset.revealIndex=i;observer.observe(el);});
    const ambience=new IntersectionObserver(entries=>entries.forEach(e=>e.target.classList.toggle('is-in-view',e.isIntersecting)),{threshold:.05});
    document.querySelectorAll('.outdoor-hero,.atlas-art').forEach(el=>ambience.observe(el));
    return()=>{observer.disconnect();ambience.disconnect();animations.forEach(a=>a.cancel());frames.forEach(cancelAnimationFrame);document.querySelectorAll('[data-count]').forEach(el=>el.textContent=Number(el.dataset.count).toLocaleString('en-US'));document.querySelectorAll('.is-in-view').forEach(el=>el.classList.remove('is-in-view'));};
  }
  // Lists update at once; a short reveal gives the new results a clear visual boundary.
  let listAnimations=[];
  document.addEventListener('castward:list-change',e=>{
    listAnimations.forEach(a=>a.cancel());listAnimations=[];
    if(reduced.matches||paused)return;
    e.detail.querySelectorAll('.world-card:not([hidden])').forEach((el,i)=>{
      if(i>11)return;
      listAnimations.push(el.animate([{opacity:.35,transform:'translateY(10px)'},{opacity:1,transform:'translateY(0)'}],{duration:240,delay:i%4*25,easing:'ease-out'}));
    });
  });
  const sequence=document.querySelector('.water-sequence');
  const tripBand=document.querySelector('.trip-band-track');
  let sequenceTrigger,bandTrigger;
  sequence?.querySelectorAll('[data-water-step]').forEach(button=>button.addEventListener('click',()=>{
    if(!sequenceTrigger){const p=button.closest('.water-sequence')?.querySelectorAll('.water-story')[Number(button.dataset.waterStep)];p?.scrollIntoView({behavior:reduced.matches?'instant':'smooth',block:'start'});return;}
    const i=Number(button.dataset.waterStep),y=sequenceTrigger.start+(i/3)*(sequenceTrigger.end-sequenceTrigger.start);
    if(lenis)lenis.scrollTo(y,{duration:.45});else scrollTo(0,y);
  }));
  document.querySelectorAll('[data-trip-step]').forEach(button=>button.addEventListener('click',()=>{
    const step=Number(button.dataset.tripStep);
    if(bandTrigger){const y=Math.max(bandTrigger.start,Math.min(bandTrigger.end,scrollY+step*360));if(lenis)lenis.scrollTo(y,{duration:.35});else scrollTo(0,y);}
    else tripBand?.scrollBy({left:step*tripBand.clientWidth*.8,behavior:reduced.matches?'instant':'smooth'});
  }));
  function premiumDesktop(){
    const cleanup=[];
    document.querySelectorAll('.month-strip').forEach(el=>gsap.from(el.querySelectorAll('.documented'),{scaleY:.2,transformOrigin:'bottom',duration:.35,stagger:.025,scrollTrigger:{trigger:el,start:'top 94%',once:true}}));
    // Delegation keeps the 798-card library from allocating hundreds of listeners.
    let activeCard,cardFrame=0,lastEvent;
    const reset=()=>{if(activeCard){activeCard.style.removeProperty('transform');activeCard.style.removeProperty('--light-x');activeCard.style.removeProperty('--light-y');activeCard.classList.remove('card-lit');}activeCard=null;};
    const move=e=>{lastEvent=e;if(cardFrame)return;cardFrame=requestAnimationFrame(()=>{cardFrame=0;const card=lastEvent.target.closest('.world-card');if(card!==activeCard)reset();if(!card)return;activeCard=card;const r=card.getBoundingClientRect(),x=lastEvent.clientX-r.left,y=lastEvent.clientY-r.top;card.style.setProperty('--light-x',x+'px');card.style.setProperty('--light-y',y+'px');card.style.transform=`translate(${(x/r.width-.5)*5}px,${(y/r.height-.5)*4}px)`;card.classList.add('card-lit');});};
    document.addEventListener('pointermove',move);document.addEventListener('pointerleave',reset);cleanup.push(()=>{document.removeEventListener('pointermove',move);document.removeEventListener('pointerleave',reset);cancelAnimationFrame(cardFrame);reset();});
    return()=>cleanup.forEach(fn=>fn());
  }

  const motionButton = document.querySelector('.motion-toggle');
  const syncMenu = () => {
    const open = nav.classList.contains('open') && !desktop.matches;
    document.body.classList.toggle('menu-open', open);
    main.inert = open; if (footer) footer.inert = open;
    if (open) lenis?.stop(); else lenis?.start();
  };
  new MutationObserver(syncMenu).observe(nav, {attributes:true,attributeFilter:['class']});
  document.addEventListener('keydown', e => {
    if (e.key !== 'Tab' || !document.body.classList.contains('menu-open')) return;
    const links = [...header.querySelectorAll('a,button')].filter(el => el.getClientRects().length);
    const first = links[0], last = links.at(-1);
    if (e.shiftKey && document.activeElement === first) {e.preventDefault();last.focus();}
    else if (!e.shiftKey && document.activeElement === last) {e.preventDefault();first.focus();}
  });
  addEventListener('scroll', () => header.classList.toggle('is-small', scrollY > 40), {passive:true});
  desktop.addEventListener('change', () => {syncMenu();});
  document.querySelectorAll('img[loading="lazy"]').forEach(img => {
    if (img.complete) return;
    img.classList.add('image-pending');
    img.addEventListener('load', () => {img.classList.remove('image-pending');img.classList.add('image-ready');}, {once:true});
    img.addEventListener('error', () => img.classList.remove('image-pending'), {once:true});
  });
  // Keep scrolling 100% native and avoid loading GSAP/custom cursors/DOM heading mutation.
  const start = () => {
    revealCleanup(); revealCleanup = () => {};
    if (!reduced.matches && !paused && !document.querySelector('.guide-rich')) {
      revealCleanup = revealContent();
    }
  };
  reduced.addEventListener('change', start);
  if (document.readyState === 'complete') start(); else addEventListener('load', start, {once:true});
})();
