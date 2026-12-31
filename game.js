import {QUESTIONS} from './questions.js';
import {COPY} from './i18n.js';
import {dealCard,moveCard,shuffleMotion,languageMotion,showMotion,initializeMotion} from './motion.js?v=2-motion';
import {createSession,currentQuestion,advance,reshuffleRemaining,loadSession,saveSession,loadLanguage,saveLanguage} from './engine.js';
const $=id=>document.getElementById(id);
let session=loadSession(),language=loadLanguage(),view='setup',lastAdvance=-Infinity,feedbackCode=null;
const views={setup:$('setup'),game:$('game'),finished:$('finished')};
const t=()=>COPY[language];
function show(name,scroll=true){const previous=view;view=name;for(const [id,v] of Object.entries(views))v.hidden=id!==name;if(scroll)window.scrollTo(0,0);showMotion(name,previous)}
function updateSetup(){
 const resumable=!!currentQuestion(session);$('resume').hidden=!resumable;$('resume-notice').hidden=!resumable;
 $('resume-notice').textContent=resumable?t().resumeNotice(session.index+1):'';
 $('start').querySelector('[data-i18n]').textContent=resumable?t().newGame:t().start;$('start').classList.toggle('secondary',resumable);$('start').classList.toggle('primary',!resumable);
 $('deck-size').textContent=String(QUESTIONS.length);
}
function feedback(code){feedbackCode=code;$('game-feedback').textContent=code?t()[code]:''}
function store(){if(!saveSession(session))feedback('storedFail')}
function start(){feedback(null);lastAdvance=-Infinity;session=createSession();store();renderGame(true);dealCard()}
function confirmNew(){if(session&&currentQuestion(session))$('reset-dialog').showModal();else start()}
function setup(){updateSetup();show('setup')}
function finish(focus=true){show('finished',focus);$('finished-count').textContent=t().finishedCount(session.answered,session.skipped);if(focus){$('finished-title').tabIndex=-1;$('finished-title').focus({preventScroll:true})}}
function renderGame(focus=false){
 const q=currentQuestion(session);if(!q){finish(focus);return}
 show('game',focus);
 const tone=['warm','leaf','rose'][(q.id.charCodeAt(0)+Number(q.id.slice(1)))%3];$('card').dataset.tone=tone;$('card').dataset.questionId=q.id;
 $('game-title').textContent=q[language];
 $('card-index').textContent=String(session.index+1).padStart(3,'0')+' / '+String(session.order.length).padStart(3,'0');
 $('counter').textContent=t().counter(session.index+1,session.order.length);
 $('counts').textContent=t().counts(session.answered,session.skipped);
 const pct=session.index/session.order.length*100;$('progress-bar').style.width=pct+'%';$('progress-track').setAttribute('aria-valuenow',String(Math.round(pct)));
 $('shuffle').disabled=session.order.length-session.index<3;
 if(focus)$('game-title').focus({preventScroll:true});
}
function move(action){if(view!=='game'||!currentQuestion(session)||performance.now()-lastAdvance<220)return;lastAdvance=performance.now();feedback(null);moveCard(action,()=>{session=advance(session,action);store();renderGame(true)})}
function localize(){
 document.documentElement.lang=language;document.title=t().title;
 for(const n of document.querySelectorAll('[data-i18n]'))n.textContent=t()[n.dataset.i18n];
 const brand=$('brand-name'),strong=document.createElement('strong');strong.textContent=t().brand2;brand.replaceChildren(document.createTextNode(t().brand1),strong);
 $('home-brand').setAttribute('aria-label',t().brandLabel);$('shuffle').setAttribute('aria-label',t().shuffleLabel);$('progress-track').setAttribute('aria-label',t().progressLabel);
 for(const n of document.querySelectorAll('button.close'))n.setAttribute('aria-label',t().close);
 $('lang-ru').setAttribute('aria-pressed',String(language==='ru'));$('lang-cs').setAttribute('aria-pressed',String(language==='cs'));
 if(feedbackCode)feedback(feedbackCode);
 if(view==='game')renderGame(false);else if(view==='finished')finish(false);else updateSetup();
}
function changeLanguage(lang){if(lang===language)return;language=lang;saveLanguage(lang);localize();languageMotion()}
$('lang-ru').addEventListener('click',()=>changeLanguage('ru'));
$('lang-cs').addEventListener('click',()=>changeLanguage('cs'));
$('home-brand').addEventListener('click',setup);
$('start').addEventListener('click',confirmNew);
$('resume').addEventListener('click',()=>{renderGame(true);dealCard()});
$('next').addEventListener('click',()=>move('answered'));
$('skip').addEventListener('click',()=>move('skipped'));
$('shuffle').addEventListener('click',()=>{if(!currentQuestion(session))return;session=reshuffleRemaining(session);store();feedback('shuffled');shuffleMotion()});
$('settings').addEventListener('click',setup);
$('again').addEventListener('click',start);
$('choose').addEventListener('click',setup);
$('how').addEventListener('click',()=>$('rules-dialog').showModal());
$('confirm-reset').addEventListener('click',()=>{$('reset-dialog').close();start()});
for(const button of document.querySelectorAll('[data-close]'))button.addEventListener('click',()=>button.closest('dialog').close());
initializeMotion();localize();show('setup',false);
