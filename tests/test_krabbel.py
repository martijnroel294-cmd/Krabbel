"""Test Krabbel volledig in een headless browser en maak App Store-screenshots.

Gebruik:  python tests/test_krabbel.py www [--screenshots appstore/screenshots] [--chrome /pad/naar/chrome]

PeerJS wordt vervangen door een nep-versie die via BroadcastChannel tussen tabbladen praat,
zodat de test zonder internet en zonder PeerJS-server draait."""
import sys, threading, http.server, functools, socketserver, time, argparse, os
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("root")
ap.add_argument("--screenshots")
ap.add_argument("--chrome")
A = ap.parse_args()

FAKE_PEER = r"""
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
    else if(d.type==='data'){c&&c._e('data',d.payload)}}}
window.Peer=Peer;})();
"""

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=A.root))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_address[1]}/index.html"

errors = []
def check(cond, msg):
    print(("OK   " if cond else "FAIL ") + msg)
    if not cond: errors.append(msg)

INK = """()=>{const c=document.querySelector('canvas');if(!c)return -1;const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
    let n=0;for(let i=0;i<d.length;i+=16)if(d[i]<200||d[i+1]<200||d[i+2]<200)n++;return n}"""

def body(p): return p.inner_text("body")

def stroke(page, pts, colour=None, size=None):
    """Teken een lijn; pts in canvas-coördinaten (800x600)."""
    if colour is not None: page.locator(".sw").nth(colour).click()
    if size: page.click(f"button.tb.wd:has-text('{size}')")
    box = page.locator("canvas").bounding_box()
    sx, sy = box["width"] / 800, box["height"] / 600
    page.mouse.move(box["x"] + pts[0][0] * sx, box["y"] + pts[0][1] * sy); page.mouse.down()
    for x, y in pts[1:]:
        page.mouse.move(box["x"] + x * sx, box["y"] + y * sy, steps=3)
    page.mouse.up()

def circle(cx, cy, r, n=28):
    import math
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]

def draw_word(page, word):
    if word == "huis":
        stroke(page, [(250, 300), (250, 520), (550, 520), (550, 300), (250, 300)], 0, "Dik")
        stroke(page, [(220, 310), (400, 160), (580, 310)], 1)
        stroke(page, [(370, 520), (370, 410), (430, 410), (430, 520)], 7, "Normaal")
        stroke(page, [(290, 350), (340, 350), (340, 395), (290, 395), (290, 350)], 5)
        stroke(page, circle(670, 110, 45), 3, "Dik")
        stroke(page, [(40, 540), (760, 540)], 4)
    elif word == "fiets":
        stroke(page, circle(240, 420, 90), 0, "Dik"); stroke(page, circle(560, 420, 90), 0)
        stroke(page, [(240, 420), (360, 280), (520, 280), (560, 420)], 1)
        stroke(page, [(360, 280), (400, 420), (240, 420)], 1)
        stroke(page, [(520, 280), (510, 230), (560, 220)], 0, "Normaal")
    else:
        stroke(page, [(400, 120), (180, 500), (620, 500), (400, 120)], 2, "Dik")
        for x, y in [(380, 300), (330, 420), (460, 430), (410, 380)]:
            stroke(page, circle(x, y, 18, 12), 1)
    time.sleep(0.4)

def new_ctx(b, w, hgt, dpr, words=None):
    ctx = b.new_context(viewport={"width": w, "height": hgt}, device_scale_factor=dpr, service_workers="block", locale="nl-NL")
    ctx.route("**/peerjs.min.js", lambda r: r.fulfill(body=FAKE_PEER, content_type="application/javascript"))
    if words:
        real = open(os.path.join(A.root, "packs.js"), encoding="utf-8").read()
        patch = real + f"\nwindow.KRABBEL_PACKS.normaal.words={words!r}.concat(Array(441).fill('{words[0]}'));\n"
        ctx.route("**/packs.js", lambda r: r.fulfill(body=patch, content_type="application/javascript"))
    return ctx

def join(pages, names):
    host = pages[0]
    host.fill("input[placeholder='Je naam']", names[0]); host.click("text=Nieuw spel starten")
    host.wait_for_selector(".code"); code = host.inner_text(".code").strip()
    for p, n in zip(pages[1:], names[1:]):
        p.fill("input[placeholder='Je naam']", n)
        p.fill("input[placeholder='Kamercode (4 letters)']", code.lower()); p.click("text=Meedoen")
    host.wait_for_function(f"document.body.innerText.includes('Spelers ({len(pages)})')", timeout=5000)
    return code

with sync_playwright() as pw:
    launch = {"args": ["--no-sandbox"]}
    if A.chrome: launch["executable_path"] = A.chrome
    elif os.path.exists("/usr/bin/google-chrome"): launch["executable_path"] = "/usr/bin/google-chrome"
    b = pw.chromium.launch(**launch)

    # ---------------- Online spel ----------------
    print("== Online spel met 3 spelers ==")
    ctx = new_ctx(b, 400, 860, 1)
    names = ["Anna", "Bram", "Cleo"]
    pages = []
    for n in names:
        p = ctx.new_page(); p.on("pageerror", lambda e, n=n: errors.append(f"{n} JS-fout: {e}")); p.goto(URL); pages.append(p)
    host, bram, cleo = pages
    code = join(pages, names)
    check(len(code) == 4, f"kamercode {code}, 3 spelers in de lobby")
    check("Normaal · 444 woorden" in body(host) and "Pittig · 326 woorden" in body(host) and "18+ · 310 woorden" in body(host), "drie woordpakketten zichtbaar")
    check(host.locator("text=Deel de code").count() == 1, "knop om de code te delen")
    host.click("text=Pittig · 326 woorden")
    bram.fill("#cust", "zwevende frikandel"); bram.click("text=Toevoegen")
    cleo.fill("#cust", "kut"); cleo.click("text=Toevoegen")
    host.wait_for_function("document.body.innerText.includes('1 toegevoegd')", timeout=3000)
    check("Dat woord mag niet" in body(cleo) and "1 toegevoegd" in body(host), "eigen woord werkt, scheldwoord wordt geweigerd")
    # Bram blokkeert Anna
    bram.locator(".row", has_text="Anna").locator("text=Blokkeer").click()
    check("Anna (host) · geblokkeerd" in body(bram), "Bram blokkeert Anna")
    host.click("text=Start het spel")
    turns = 3
    for t in range(turns):
        for p in pages: p.wait_for_function(f"document.body.innerText.includes('Beurt {t+1} van {turns}')", timeout=5000)
        drawer = next(p for p in pages if "Jij tekent" in body(p))
        dn = names[pages.index(drawer)]
        guessers = [p for p in pages if p is not drawer]
        word = drawer.inner_text(".quote").strip()
        check(all(word not in body(g) for g in guessers), f"beurt {t+1} ({dn} tekent '{word}'): woord verborgen voor raders")
        stroke(drawer, [(100, 100), (300, 300), (500, 120), (700, 400)], 0, "Dik"); time.sleep(0.4)
        for g in guessers:
            gn = names[pages.index(g)]
            ink = g.evaluate(INK)
            if dn == "Anna" and gn == "Bram":
                check(ink == 0 and "geblokkeerd" in body(g), f"beurt {t+1}: Bram ziet de tekening van geblokkeerde Anna niet")
            else:
                check(ink > 100, f"beurt {t+1}: {gn} ziet de tekening live ({ink})")
        g0 = guessers[0]; g0n = names[pages.index(g0)]
        g0.fill("input[placeholder='Typ je gok…']", "kut"); g0.keyboard.press("Enter")
        g0.fill("input[placeholder='Typ je gok…']", "xyzzy"); g0.keyboard.press("Enter")
        obs = next(p for p in pages if p is not g0 and not (g0n == "Anna" and p is bram))
        obs.wait_for_function("document.querySelector('.feed').innerText.includes('xyzzy')", timeout=3000)
        feed = obs.inner_text(".feed")
        check("***" in feed and "kut" not in feed, f"beurt {t+1}: scheldwoord in gok wordt verborgen")
        if g0n == "Anna" and bram in guessers:
            time.sleep(0.3); check("xyzzy" not in bram.inner_text(".feed"), f"beurt {t+1}: Bram ziet gokken van geblokkeerde Anna niet")
        for g in guessers:
            g.fill("input[placeholder='Typ je gok…']", word.upper()); g.keyboard.press("Enter")
        host.wait_for_function("document.body.innerText.includes('Het woord was')", timeout=5000)
        check(True, f"beurt {t+1}: iedereen geraden, automatisch naar onthulling")
        host.click("text=" + ("Naar de uitslag" if t == turns - 1 else "Volgende beurt"))
    for p in pages: p.wait_for_function("document.body.innerText.includes('De uitslag')", timeout=5000)
    txt = body(cleo)
    check("Winnaar" in txt and "punten" in txt, "uitslag met winnaar en punten")
    # Verwijderen door de host
    host.click("text=Nog een spel")
    host.wait_for_function("document.body.innerText.includes('Start het spel')", timeout=3000)
    host.locator(".row", has_text="Cleo").locator("text=Verwijder").click()
    cleo.wait_for_function("document.body.innerText.includes('uit het spel gehaald')", timeout=3000)
    host.wait_for_function("document.body.innerText.includes('Spelers (2)')", timeout=3000)
    check(True, "host verwijdert Cleo, Cleo krijgt melding, lobby telt 2 spelers")
    # Een gast kan niet als iemand anders gokken of het spel sturen
    ctx.close()

    # ---------------- Eén telefoon ----------------
    print("== Op één telefoon ==")
    ctx = new_ctx(b, 400, 860, 1)
    p = ctx.new_page(); p.on("pageerror", lambda e: errors.append(f"lokaal JS-fout: {e}")); p.goto(URL)
    p.click("text=Speel op deze telefoon")
    for n in ["Dirk", "Eva", "Fien"]:
        p.fill("#pname", n); p.keyboard.press("Enter")
    p.wait_for_function("document.body.innerText.includes('Spelers (3)')", timeout=3000)
    check(True, "drie spelers toegevoegd op één telefoon")
    p.click("text=Start het spel")
    for t in range(3):
        p.wait_for_function("document.body.innerText.includes('Geef de telefoon aan')", timeout=5000)
        who = p.inner_text(".quote").strip()
        check(p.locator(".blanks").count() == 0 and "teken dit woord" not in body(p), f"beurt {t+1}: woord verborgen tot {who} het opent")
        p.click(f"text=Ik ben {who}, laat het woord zien")
        p.wait_for_function("document.body.innerText.includes('teken dit woord')", timeout=3000)
        stroke(p, [(100, 100), (400, 400), (700, 100)], 1, "Dik")
        check(p.evaluate(INK) > 100, f"beurt {t+1}: tekenen werkt")
        if t == 0:
            p.click("text=Niemand, stop de beurt")
        else:
            opts = p.locator(".card button.opt")
            for i in range(opts.count()): opts.nth(i).click()
        p.wait_for_function("document.body.innerText.includes('Het woord was')", timeout=5000)
        check(True, f"beurt {t+1}: onthulling")
        p.click("text=" + ("Naar de uitslag" if t == 2 else "Volgende beurt"))
    p.wait_for_function("document.body.innerText.includes('De uitslag')", timeout=3000)
    check("Winnaar" in body(p), "uitslag op één telefoon")
    ctx.close()


    # ---------------- Avatars ----------------
    print("== Avatars ==")
    ctx = new_ctx(b, 400, 860, 1)
    a, g = ctx.new_page(), ctx.new_page()
    for n, p in (("A", a), ("G", g)):
        p.on("pageerror", lambda e, n=n: errors.append(f"avatar {n} JS-fout: {e}")); p.goto(URL)
    norm_svg = "el=>el.innerHTML.replace(/kav\\d+/g,'x')"
    san = a.evaluate("JSON.stringify(KrabbelAvatar.sanitize(['<b>',99,-1,'3',2.7,null,7,8,1e9]))")
    check(san == "[0,0,0,3,2,0,7,0,0]", f"onzin-avatar wordt opgeschoond ({san})")
    check(a.evaluate("KrabbelAvatar.svg(['\\\"><script>',0,0,0,0,0,0,0,0]).includes('<script')") is False, "avatar-SVG bevat nooit ingevoerde tekst")
    g.click("text=Maak je avatar")
    check(g.locator(".tabs button").count() == 9 and "Jouw speler" in body(g), "avatarmaker opent met 9 categorieën")
    g.click(".tabs button:has-text('Ogen')"); g.click(".tile:has-text('Sterren')")
    g.click(".tabs button:has-text('Hoofd')"); g.click(".tile:has-text('Kroon')")
    g.click(".tabs button:has-text('Achtergrond')"); g.click(".tile:has-text('Munt')")
    check(g.locator(".tile.sel").inner_text().strip() == "Munt", "gekozen optie is gemarkeerd")
    g.click("text=Klaar")
    av = g.evaluate("JSON.parse(localStorage.getItem('krabbel_av'))")
    check(av[3] == 5 and av[6] == 3 and av[8] == 2, f"avatar wordt onthouden ({av})")
    g.reload()
    check(g.evaluate("JSON.parse(localStorage.getItem('krabbel_av'))") == av, "avatar blijft na herladen")
    mine = g.locator(".me .av").evaluate(norm_svg)
    a.fill("input[placeholder='Je naam']", "Anna"); a.click("text=Nieuw spel starten"); a.wait_for_selector(".code")
    code = a.inner_text(".code").strip()
    g.fill("input[placeholder='Je naam']", "Gijs"); g.fill("input[placeholder='Kamercode (4 letters)']", code); g.click("text=Meedoen")
    a.wait_for_function("document.body.innerText.includes('Spelers (2)')", timeout=5000)
    seen = a.locator(".row", has_text="Gijs").locator(".av").evaluate(norm_svg)
    check(seen == mine, "host ziet precies de avatar die Gijs maakte")
    g.locator(".row", has_text="Gijs").locator("text=Pas aan").click()
    cur = g.evaluate("JSON.parse(localStorage.getItem('krabbel_av'))")[4]
    other = ["Lach", "Tanden", "Oh!", "Tong", "Recht", "Grijns", "Sip", "Gieren"][(cur + 3) % 8]
    g.click(".tabs button:has-text('Mond')"); g.click(f".tile:has-text('{other}')"); g.click("text=Klaar")
    time.sleep(0.5)
    seen2 = a.locator(".row", has_text="Gijs").locator(".av").evaluate(norm_svg)
    check(seen2 != seen and "Spelers (2)" in body(a), "avatar aanpassen in de lobby komt bij de host aan")
    a.click("text=Start het spel")
    for p in (a, g): p.wait_for_function("document.body.innerText.includes('Beurt 1 van 2')", timeout=5000)
    check(a.locator(".drawer .av").count() == 1 and g.locator(".drawer .av").count() == 1, "tekenaar met avatar in beeld")
    ctx.close()
    ctx = new_ctx(b, 400, 860, 1)
    p = ctx.new_page(); p.on("pageerror", lambda e: errors.append(f"lokaal-avatar JS-fout: {e}")); p.goto(URL)
    p.click("text=Speel op deze telefoon")
    for n in ["Ilse", "Joep"]:
        p.fill("#pname", n); p.keyboard.press("Enter")
    p.wait_for_function("document.body.innerText.includes('Spelers (2)')", timeout=3000)
    before = p.locator(".row", has_text="Ilse").locator(".av").evaluate(norm_svg)
    p.locator(".row", has_text="Ilse").locator("text=Avatar").click()
    check("Ilse" in p.inner_text(".editor h2"), "op één telefoon: avatar per speler aanpassen")
    p.click("text=Dobbel!"); p.click("text=Klaar")
    after = p.locator(".row", has_text="Ilse").locator(".av").evaluate(norm_svg)
    check(after != before, "dobbelen geeft een nieuwe avatar")
    ctx.close()

    # ---------------- Screenshots ----------------
    if A.screenshots:
        print("== App Store-screenshots (1320x2868) ==")
        os.makedirs(A.screenshots, exist_ok=True)
        ctx = new_ctx(b, 440, 956, 3, words=["huis", "fiets", "pizza"])
        pages = [ctx.new_page() for _ in range(3)]
        for p, av in zip(pages, ([1,4,0,1,0,1,0,0,0], [4,8,1,2,1,3,0,2,1], [2,2,3,5,3,0,4,3,4])):
            p.goto(URL); p.evaluate(f"localStorage.setItem('krabbel_av','{av}')"); p.reload()
        host = pages[0]
        host.fill("input[placeholder='Je naam']", "Sanne")
        shot = lambda p, n: p.screenshot(path=os.path.join(A.screenshots, n))
        shot(host, "1-start.png")
        join(pages, ["Sanne", "Mo", "Jesse"])
        for w in ["nijlpaard op ski's", "de buurman"]:
            pages[1].fill("#cust", w); pages[1].click("text=Toevoegen")
        host.wait_for_function("document.body.innerText.includes('2 toegevoegd')", timeout=3000)
        host.click("text=Pittig · 326 woorden")
        host.locator("h2", has_text="Woordpakketten").scroll_into_view_if_needed()
        host.evaluate("window.scrollBy(0,-260)")
        shot(host, "2-lobby.png")
        host.evaluate("window.scrollTo(0,0)")
        host.click("text=Pittig · 326 woorden")  # terug naar alleen Normaal voor voorspelbare woorden
        host.click("text=Start het spel")
        for t in range(3):
            for p in pages: p.wait_for_function(f"document.body.innerText.includes('Beurt {t+1} van 3')", timeout=5000)
            drawer = next(p for p in pages if "Jij tekent" in body(p))
            gs = [p for p in pages if p is not drawer]
            word = drawer.inner_text(".quote").strip()
            draw_word(drawer, word)
            if word == "huis":
                for g, w in [(gs[1], "schuur"), (gs[0], "kasteel")]:
                    g.fill("input[placeholder='Typ je gok…']", w); g.keyboard.press("Enter"); time.sleep(0.25)
                shot(drawer, "3-tekenen.png")
                gs[1].fill("input[placeholder='Typ je gok…']", "huis"); gs[1].keyboard.press("Enter"); time.sleep(0.4)
                shot(gs[0], "4-raden.png")
                gs[0].fill("input[placeholder='Typ je gok…']", "huis"); gs[0].keyboard.press("Enter")
                gs[0].wait_for_function("document.body.innerText.includes('Het woord was')", timeout=5000)
                gs[0].evaluate("window.scrollTo(0,0)")
            else:
                time.sleep(1.2 * (t + 1))
                for g in gs: g.fill("input[placeholder='Typ je gok…']", word); g.keyboard.press("Enter"); time.sleep(0.8)
            host.wait_for_function("document.body.innerText.includes('Het woord was')", timeout=5000)
            host.click("text=" + ("Naar de uitslag" if t == 2 else "Volgende beurt"))
        pages[1].wait_for_function("document.body.innerText.includes('De uitslag')", timeout=5000)
        time.sleep(2.5)
        shot(pages[1], "5-uitslag.png")
        ctx.close()
    b.close()
srv.shutdown()
print("\nRESULTAAT:", "ALLES GOED" if not errors else f"{len(errors)} problemen")
for e in errors: print(" -", e)
sys.exit(1 if errors else 0)
