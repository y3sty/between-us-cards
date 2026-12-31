/** Visual-only motion. The game state always updates synchronously. */
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
const $=id=>document.getElementById(id);
let exit=null,cleanup=0,frame=0;
function replay(node,cls){
 if(!node||reduced.matches)return;
 node.classList.remove(cls);void node.offsetWidth;node.classList.add(cls);
}
function clearExit(){
 clearTimeout(cleanup);if(exit){exit.remove();exit=null;}
}
function clearCardMotion(){
 const card=$('card');
 card.classList.remove('card-deal','card-next','card-skip','card-shuffle');
}
export function dealCard(){
 clearExit();clearCardMotion();
 if(!$('game').hidden)replay($('card'),'card-deal');
}
export function moveCard(action,mutate){
 clearExit();clearCardMotion();
 const card=$('card'),stage=$('card-stage');
 if(!reduced.matches&&!$('game').hidden){
   exit=card.cloneNode(true);exit.removeAttribute('id');
   exit.querySelectorAll('[id]').forEach(n=>n.removeAttribute('id'));
   exit.removeAttribute('aria-live');exit.setAttribute('aria-hidden','true');
   exit.inert=true;exit.querySelectorAll('[tabindex]').forEach(n=>n.setAttribute('tabindex','-1'));
   exit.classList.add('card-exit',action==='skipped'?'exit-skip':'exit-next');
   stage.append(exit);
 }
 mutate();
 if($('game').hidden){clearExit();return;}
 if(!reduced.matches)replay(card,action==='skipped'?'card-skip':'card-next');
 if(exit){const clone=exit;clone.addEventListener('animationend',()=>{if(exit===clone)clearExit()},{once:true});cleanup=setTimeout(()=>{if(exit===clone)clearExit()},600)}
}
export function shuffleMotion(){
 clearExit();clearCardMotion();replay($('card'),'card-shuffle');replay($('shuffle'),'shuffle-hit');
}
export function languageMotion(){
 replay(document.querySelector('.language-switch'),'language-hit');
 const visible=document.querySelector('.view:not([hidden])');
 if(visible)replay(visible,'language-reveal');
}
export function showMotion(name,previous){
 if(name!==previous&&name!=='game')clearExit();
 if(name==='finished'&&name!==previous)replay($('finished'),'finish-pop');
}
export function initializeMotion(){
 const cover=document.querySelector('.cover'),fine=matchMedia('(hover: hover) and (pointer: fine)');
 if(cover){
   let x=0,y=0;
   const update=()=>{frame=0;cover.style.setProperty('--tilt-x',y+'deg');cover.style.setProperty('--tilt-y',x+'deg');};
   const reset=()=>{x=0;y=0;if(!frame)frame=requestAnimationFrame(update)};
   cover.addEventListener('pointermove',ev=>{
    if(!fine.matches||reduced.matches||ev.pointerType!=='mouse')return;
    const rect=cover.getBoundingClientRect();
    x=Math.max(-7,Math.min(7,(ev.clientX-rect.left-rect.width/2)/rect.width*14));
    y=Math.max(-6,Math.min(6,-(ev.clientY-rect.top-rect.height/2)/rect.height*12));
    if(!frame)frame=requestAnimationFrame(update);
   },{passive:true});
   cover.addEventListener('pointerleave',reset);
   for(const mq of [fine,reduced]){
    if(mq.addEventListener)mq.addEventListener('change',reset);
    else mq.addListener(reset);
   }
 }
 const stop=()=>{if(reduced.matches){clearExit();clearCardMotion();}};
 if(reduced.addEventListener)reduced.addEventListener('change',stop);else reduced.addListener(stop);
 // Fixed-count decorative particles only. No random layout or ongoing timers.
 const sparks=$('finish-sparks');
 for(let i=0;i<10;i++){
   const spark=document.createElement('i');spark.style.setProperty('--angle',i*36+'deg');
   spark.style.setProperty('--reach',String(58+(i%3)*16)+'px');
   spark.style.setProperty('--delay',String(i%3*35)+'ms');sparks.append(spark);
 }
}
