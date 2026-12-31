"""Offline browser QA against the actual static project; no service or account required."""
import os,pathlib,mimetypes,urllib.parse,json
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
BROWSER=os.environ.get('CHROMIUM_PATH')
ORIGIN='http://127.0.0.1:51860'
raw=(ROOT/'questions.js').read_text();deck=json.loads(raw.split('Object.freeze(',1)[1].split('.map(q=>',1)[0])
ids=[q['id'] for q in deck];by={q['id']:q for q in deck};assert len(deck)==500
requests=[];errors=[]
def intercept(route):
 u=urllib.parse.urlparse(route.request.url);requests.append(u.geturl())
 if u.netloc!='127.0.0.1:51860':route.abort();return
 rel=u.path.lstrip('/') or 'index.html';p=ROOT/rel
 if p.is_file():route.fulfill(status=200,content_type=mimetypes.guess_type(str(p))[0] or 'application/octet-stream',body=p.read_bytes())
 else:route.fulfill(status=404,body='not found')
def page(b,w,h,dpr=1,mobile=False,init=None):
 c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,has_touch=mobile,is_mobile=mobile)
 if init:c.add_init_script(init)
 p=c.new_page();p.route('**/*',intercept);p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(ORIGIN+'/',wait_until='domcontentloaded');p.wait_for_function("document.querySelector('#deck-size').textContent==='500'")
 return c,p
def check_width(p,w):
 result=p.evaluate("({inner:innerWidth,scroll:document.documentElement.scrollWidth})")
 assert result['scroll']<=result['inner']+1,(w,result)
def curr(p):return p.locator('#card').get_attribute('data-question-id')
def saved(p):return p.evaluate("JSON.parse(localStorage.getItem('between-us-cards.v2'))")
with sync_playwright() as pw:
 opts={'args':['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'],'timeout':30000}
 if BROWSER:opts['executable_path']=BROWSER
 b=pw.chromium.launch(**opts)
 for w,h,mob in [(320,568,True),(390,844,True),(760,900,False),(810,1080,False),(1024,768,False),(1440,900,False)]:
  c,p=page(b,w,h,2 if mob else 1,mob);check_width(p,w)
  assert p.locator('#start').is_visible() and p.locator('#deck-size').inner_text()=='500'
  p.locator('#lang-cs').click();check_width(p,w);assert p.locator('#start').inner_text().startswith('Začít hrát')
  p.locator('#start').click();p.locator('#card[data-question-id]').wait_for();check_width(p,w)
  q=curr(p);s=saved(p);assert len(s['order'])==500 and s['index']==0 and p.locator('#game-title').inner_text()==by[q]['cs'];assert p.locator('#counter').inner_text()=='1 z 500'
  p.locator('#lang-ru').click();assert curr(p)==q and saved(p)==s and p.locator('#game-title').inner_text()==by[q]['ru'];check_width(p,w)
  p.locator('#skip').click();p.wait_for_function("document.querySelector('#counter').textContent==='2 из 500'");s1=saved(p);second=curr(p);assert second!=q and s1['skipped']==1 and s1['answered']==0
  p.locator('#shuffle').click();s2=saved(p);assert curr(p)==second and s1['order'][:2]==s2['order'][:2] and set(s1['order'])==set(s2['order']) and 'перемешаны' in p.locator('#game-feedback').inner_text()
  p.wait_for_timeout(240);p.locator('#next').click();p.wait_for_function("document.querySelector('#counter').textContent==='3 из 500'");s3=saved(p);assert s3['answered']==1 and s3['skipped']==1 and len({q,second,curr(p)})==3
  p.locator('#lang-cs').click();third=curr(p);p.reload(wait_until='domcontentloaded');p.locator('#resume').wait_for();assert p.locator('html').get_attribute('lang')=='cs';p.locator('#resume').click();assert curr(p)==third and saved(p)==s3 and p.locator('#counter').inner_text()=='3 z 500'
  p.locator('#settings').click();p.locator('#start').click();d=p.locator('#reset-dialog');assert d.is_visible();d.get_by_text('Zrušit',exact=True).click();assert saved(p)==s3 and p.locator('#resume').is_visible();p.locator('#start').click();p.locator('#confirm-reset').click();assert saved(p)['index']==0 and saved(p)['answered']==0
  p.locator('#how').click();rules=p.locator('#rules-dialog');assert rules.is_visible() and 'přeskočit' in rules.inner_text();rules.get_by_text('Rozumím',exact=True).click()
  print(f'{w}x{h}: layout both languages, actual same ID, no repeats, skip/shuffle/save/resume, cancel and confirm reset, localized rules PASS',flush=True)
  c.close()
 # Long questions at narrow widths, plus finished and restart.
 for lang in ['ru','cs']:
  q=max(deck,key=lambda q:len(q[lang]));order=[q['id']]+[id for id in ids if id!=q['id']]
  session={'version':2,'order':order,'index':0,'answered':0,'skipped':0}
  init="localStorage.setItem('between-us-cards.v2',"+json.dumps(json.dumps(session))+");localStorage.setItem('between-us-cards.language.v1',"+json.dumps(lang)+");"
  c,p=page(b,320,568,2,True,init);p.locator('#resume').click();check_width(p,320)
  assert p.locator('#game-title').inner_text()==q[lang] and p.locator('#game-title').evaluate("e=>e.scrollWidth<=e.clientWidth+1")
  assert p.locator('#next').is_enabled();print('longest '+lang+' question fits320 width, accessible actions PASS',flush=True);c.close()
 s={'version':2,'order':ids,'index':499,'answered':498,'skipped':1}
 init="localStorage.setItem('between-us-cards.v2',"+json.dumps(json.dumps(s))+");"
 c,p=page(b,390,844,2,True,init);p.locator('#resume').click();p.locator('#next').click();p.locator('#finished').wait_for();assert saved(p)['index']==500 and saved(p)['answered']==499 and 'Обсудили: 499' in p.locator('#finished-count').inner_text();p.locator('#again').click();assert saved(p)['index']==0
 print('end of 500-card deck and explicit fresh round PASS',flush=True);c.close()
 c,p=page(b,390,844,2,True,"Object.defineProperty(window,'localStorage',{configurable:true,get(){throw new DOMException('Denied','SecurityError')}})")
 p.locator('#start').click();p.locator('#card[data-question-id]').wait_for();assert 'не смог сохранить' in p.locator('#game-feedback').inner_text();first=curr(p);p.locator('#lang-cs').click();assert curr(p)==first and p.locator('#game-title').inner_text()==by[first]['cs'];p.locator('#skip').click();assert curr(p)!=first and p.locator('#counter').inner_text()=='2 z 500';print('storage getter denial: app fully playable and language switch no crash PASS',flush=True);c.close()
 assert not errors,errors;assert all(u.startswith(ORIGIN+'/') for u in requests),requests
 print('No browser errors and zero external requests PASS',flush=True)
 b.close()
