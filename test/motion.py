"""Isolated browser motion QA. No user state or external requests."""
import json, mimetypes, os, pathlib, urllib.parse
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
ORIGIN='http://127.0.0.1:51860'
DECK=json.loads((ROOT/'questions.js').read_text().split('Object.freeze(',1)[1].split('.map(q=>',1)[0])
IDS=[q['id'] for q in DECK]
requests=[]; errors=[]
def intercept(route):
 u=urllib.parse.urlparse(route.request.url);requests.append(u.geturl())
 if u.netloc!='127.0.0.1:51860':route.abort();return
 p=ROOT/(u.path.lstrip('/') or 'index.html')
 if p.is_file():route.fulfill(status=200,content_type=mimetypes.guess_type(str(p))[0] or 'application/octet-stream',body=p.read_bytes())
 else:route.fulfill(status=404,body='not found')
def page(browser,w,h,reduced=False,init=None):
 c=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1,has_touch=w<=430,is_mobile=w<=430,reduced_motion='reduce' if reduced else 'no-preference')
 if init:c.add_init_script(init)
 p=c.new_page();p.route('**/*',intercept);p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(ORIGIN+'/',wait_until='domcontentloaded');p.wait_for_function("document.querySelector('#deck-size').textContent==='500'")
 return c,p
def save(p):return p.evaluate("JSON.parse(localStorage.getItem('between-us-cards.v2'))")
def width(p):assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
def click(p,id):p.evaluate('(id)=>document.getElementById(id).click()',id)
def anim(p,selector):return p.locator(selector).evaluate("e=>getComputedStyle(e).animationName")
def clean(p):
 p.wait_for_function("!document.querySelector('.card-exit')",timeout=2000)
 assert p.locator('#card').count()==1
with sync_playwright() as pw:
 opts={'args':['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']}
 if os.environ.get('CHROMIUM_PATH'):opts['executable_path']=os.environ['CHROMIUM_PATH']
 browser=pw.chromium.launch(**opts)
 for w,h in [(320,568),(390,844),(760,900),(810,1080),(1024,768),(1440,900)]:
  c,p=page(browser,w,h);width(p);assert anim(p,'.cover')=='deck-enter'
  click(p,'start');assert anim(p,'#card')=='deal-in';original=save(p)
  snapshot=p.evaluate("()=>{for(let i=0;i<20;i++)document.querySelector('#next').click();const exit=document.querySelector('.card-exit');return [document.querySelectorAll('.card-exit').length,getComputedStyle(exit).animationName,getComputedStyle(document.querySelector('#card')).animationName,exit.getAttribute('aria-hidden'),document.querySelectorAll('[id=game-title]').length]}")
  s=save(p);assert s['index']==1 and s['answered']==1 and s['skipped']==0
  assert snapshot==[1,'flip-out','flip-in','true',1]
  width(p);click(p,'lang-cs');assert save(p)==s and p.locator('#counter').inner_text()=='2 z 500'
  # Interrupt prior visual transition and ensure only a single additional advance.
  p.wait_for_timeout(225)
  snapshot=p.evaluate("()=>{for(let i=0;i<20;i++)document.querySelector('#skip').click();return [getComputedStyle(document.querySelector('.card-exit')).animationName,getComputedStyle(document.querySelector('#card')).animationName]}")
  s=save(p);assert s['index']==2 and s['answered']==1 and s['skipped']==1
  assert snapshot==['skip-out','skip-in'];width(p)
  click(p,'shuffle');t=save(p);assert t['index']==2 and s['order'][:3]==t['order'][:3] and set(s['order'])==set(t['order']);assert anim(p,'#card')=='shuffle-card'
  clean(p);click(p,'settings');click(p,'start');assert p.locator('#reset-dialog').is_visible();assert anim(p,'#reset-dialog')=='dialog-in'
  p.locator('#reset-dialog [data-close]').first.click();assert save(p)==t
  click(p,'resume');assert save(p)==t and anim(p,'#card')=='deal-in';width(p)
  # View changes and immediate repeat cannot leak leftover clones or mutate hidden card.
  click(p,'settings');clean(p);assert p.locator('#setup').is_visible();assert save(p)==t
  c.close();print(f'{w}x{h}: distinct flip/skip/deal/shuffle, rapid 20 taps exactly one, language/state, cleanup and modal PASS',flush=True)
 for red in [False,True]:
  s={'version':2,'order':IDS,'index':499,'answered':498,'skipped':1}
  c,p=page(browser,390,844,red,init="localStorage.setItem('between-us-cards.v2',"+json.dumps(json.dumps(s))+");")
  click(p,'resume');assert anim(p,'#card')==('none' if red else 'deal-in')
  click(p,'next');assert p.locator('#finished').is_visible() and save(p)['index']==500 and p.locator('.card-exit').count()==0
  assert anim(p,'.finish-mark')==('none' if red else 'finish-burst')
  if red:
   assert p.locator('#finish-sparks i').first.evaluate("e=>getComputedStyle(e).display==='none'")
  click(p,'again');assert save(p)['index']==0;click(p,'skip');assert save(p)['index']==1
  assert p.locator('.card-exit').count()==(0 if red else 1);click(p,'lang-cs')
  assert p.locator('#counter').inner_text()=='2 z 500'
  c.close();print(f'finished/restart and reduced-motion={red} PASS',flush=True)
 assert not errors,errors;assert all(u.startswith(ORIGIN+'/') for u in requests),requests
 browser.close();print('Zero page errors / external requests PASS',flush=True)
