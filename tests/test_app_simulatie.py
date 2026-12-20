"""Simuleert de iPhone-app in de browser (nep-Capacitor en nep-Apple-winkel) en test kopen, herstellen, trillen en delen.
Draai vanuit de projectmap: python3 tests/test_app_simulatie.py"""
import threading,http.server,functools,socketserver,sys
from playwright.sync_api import sync_playwright
sys.path.insert(0,'tests')
srv=socketserver.TCPServer(("127.0.0.1",0),functools.partial(type('Q',(http.server.SimpleHTTPRequestHandler,),{'log_message':lambda *a:None}),directory='www'))
threading.Thread(target=srv.serve_forever,daemon=True).start()
URL=f"http://127.0.0.1:{srv.server_address[1]}/index.html"
FAKE_NATIVE=r"""
window.__log=[];
window.Capacitor={isNativePlatform:()=>true,Plugins:{
 Haptics:{notification:o=>__log.push('haptic-ok'),impact:o=>__log.push('haptic')},
 Share:{share:async o=>{__log.push('share:'+(o.text||'')+(o.files?'files':''))}},
 Filesystem:{writeFile:async o=>{__log.push('write:'+o.directory);return {uri:'file:///tmp/'+o.path}}},
 KeepAwake:{keepAwake:async()=>__log.push('awake')}}};
(function(){const owned=new Set(),prods={},cbs={};
 const store={register(a){a.forEach(p=>prods[p.id]={id:p.id,pricing:{price:p.id.endsWith('pittig')?'€ 1,99':'€ 2,99'},getOffer(){return {id:p.id}}})},
  when(){const o={};['approved','verified','finished','productUpdated','receiptUpdated'].forEach(k=>o[k]=f=>{cbs[k]=f;return o});return o},
  error(f){},async initialize(){cbs.productUpdated&&cbs.productUpdated()},owned:id=>owned.has(id),get:id=>prods[id],
  async order(o){owned.add(o.id);__log.push('order:'+o.id);const t={verify(){cbs.verified({finish(){cbs.finished&&cbs.finished()}})}};cbs.approved(t)},
  async restorePurchases(){__log.push('restore')}};
 window.CdvPurchase={store,ProductType:{NON_CONSUMABLE:'nc'},Platform:{APPLE_APPSTORE:'ios'}};})();
"""
FAKE_PEER=r"""
(function(){
const rnd=()=>Math.random().toString(36).slice(2,10);
class Conn{constructor(p,peerId,cid){this.p=p;this.peer=peerId;this.cid=cid;this.open=false;this.h={}}
  on(e,f){(this.h[e]=this.h[e]||[]).push(f);if(e==='open'&&this.open)setTimeout(f,0)}
  _e(e,...a){(this.h[e]||[]).forEach(f=>f(...a))}
  _open(){this.open=true;this._e('open')}
  close(){if(!this.open)return;this.open=false;this.p.ch.postMessage({type:'close',to:this.peer,from:this.p.id,cid:this.cid});this._e('close')}
  send(x){if(this.open)this.p.ch.postMessage({type:'data',to:this.peer,from:this.p.id,cid:this.cid,payload:JSON.parse(JSON.stringify(x))})}}
class Peer{constructor(id){this.id=id||'anon-'+rnd();this.h={};this.conns={};this.ch=new BroadcastChannel('fakepeer');
  this.ch.onmessage=e=>this._m(e.data);setTimeout(()=>this._e('open',this.id),5)}
  on(e,f){(this.h[e]=this.h[e]||[]).push(f)}
  _e(e,...a){(this.h[e]||[]).forEach(f=>f(...a))}
  reconnect(){}
  connect(to){const c=new Conn(this,to,'c-'+rnd());this.conns[c.cid]=c;this.ch.postMessage({type:'open',to,from:this.id,cid:c.cid});return c}
  _m(d){if(d.to!==this.id)return;const c=this.conns[d.cid];
    if(d.type==='open'){const n=new Conn(this,d.from,d.cid);this.conns[d.cid]=n;this._e('connection',n);
      this.ch.postMessage({type:'ack',to:d.from,from:this.id,cid:d.cid});setTimeout(()=>n._open(),0)}
    else if(d.type==='ack'){c&&c._open()}
    else if(d.type==='close'){if(c&&c.open){c.open=false;c._e('close')}}
    else if(d.type==='data'){c&&c.open&&c._e('data',d.payload)}}}
window.Peer=Peer;})();
"""

err=[]
def ok(c,m):print(('OK   ' if c else 'FAIL ')+m);(None if c else err.append(m))
with sync_playwright() as pw:
  import os;b=pw.chromium.launch(**({'executable_path':'/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}),args=['--no-sandbox'])
  ctx=b.new_context(viewport={'width':400,'height':860},service_workers='block')
  ctx.add_init_script(FAKE_NATIVE)
  ctx.route('**/peerjs.min.js',lambda r:r.fulfill(body=FAKE_PEER,content_type='application/javascript'))
  ps=[ctx.new_page() for _ in range(2)]
  for p in ps:p.on('pageerror',lambda e:err.append(str(e)));p.goto(URL)
  h,g=ps
  ok('Aankopen herstellen' in h.inner_text('body'),'herstelknop op startscherm in de app')
  h.fill("input[placeholder='Je naam']",'Host');h.click('text=Nieuw spel starten');h.wait_for_selector('.code');code=h.inner_text('.code')
  g.fill("input[placeholder='Je naam']",'Gast');g.fill("input[placeholder='Kamercode (4 letters)']",code);g.click('text=Meedoen')
  h.wait_for_function("document.body.innerText.includes('Spelers (2)')")
  t=h.inner_text('body')
  ok('Ontgrendel voor € 1,99' in t and 'Ontgrendel voor € 2,99' in t,'betaalde pakketten op slot met prijs uit de winkel')
  ok('awake' in h.evaluate('__log'),'scherm blijft aan')
  h.click('text=Deel de code');ok(any(x.startswith('share:Doe mee') for x in h.evaluate('__log')),'code delen via deelmenu')
  h.click('text=Pittig · 326 woorden');h.wait_for_function("!document.body.innerText.includes('Ontgrendel voor € 1,99')",timeout=3000)
  ok('order:nl.krabbel.app.pakket.pittig' in h.evaluate('__log'),'pakket Pittig gekocht en ontgrendeld')
  h.click('text=Pittig · 326 woorden')
  ok(h.locator('button.opt.sel',has_text='Pittig').count()==1,'gekocht pakket selecteerbaar')
  h.locator('text=Aankopen herstellen').first.click();ok('restore' in h.evaluate('__log'),'herstellen roept de winkel aan')
  h.click('text=Start het spel')
  for p in ps:p.wait_for_function("document.body.innerText.includes('Beurt 1 van 2')")
  d=next(p for p in ps if 'Jij tekent' in p.inner_text('body'));q=next(p for p in ps if p is not d)
  w=d.inner_text('.quote').strip()
  ok('haptic' in d.evaluate('__log'),'tekenaar voelt een tik als hij aan de beurt is')
  q.fill("input[placeholder='Typ je gok…']",w);q.keyboard.press('Enter')
  q.wait_for_function("document.body.innerText.includes('Het woord was')")
  ok('haptic-ok' in q.evaluate('__log'),'trillen bij goed raden')
  q.click('text=Bewaar of deel tekening');q.wait_for_timeout(300)
  ok(any(x=='write:CACHE' for x in q.evaluate('__log')) and any(x.endswith('files') for x in q.evaluate('__log')),'tekening bewaren via bestand en deelmenu')
  b.close()
print('RESULTAAT:','ALLES GOED' if not err else err)
